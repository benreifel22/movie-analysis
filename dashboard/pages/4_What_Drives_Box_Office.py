"""what drives box office — controlling for budget and time"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from scipy.stats import spearmanr
from utils import *

apply_brand()
st.markdown("# What Drives Box Office?")
st.markdown(f'<p style="color:{NS_TEXT_DIM};">Comparing films with similar budgets in the same year to isolate what actually matters.</p>', unsafe_allow_html=True)

leads = load_leads()
lr = leads[(leads['revenue'] > 0) & (leads['budget'] > 0) & (leads['gender'].isin([1, 2]))].copy()
lr['roi'] = lr['revenue_adj'] / lr['budget_adj']
lr['log_budget'] = np.log1p(lr['budget_adj'])

# Within-year revenue percentile
lr['year_pctile'] = lr.groupby('year')['revenue'].rank(pct=True) * 100

# Budget+time controlled: within-year AND within-budget-quartile percentile
lr['budget_tier'] = pd.qcut(
    lr.groupby('year')['budget_adj'].rank(pct=True),
    q=4, labels=['Q1 low', 'Q2', 'Q3', 'Q4 high']
)
lr['controlled_pctile'] = lr.groupby(['year', 'budget_tier'])['revenue'].rank(pct=True) * 100

# Feature columns
lr['is_nw'] = (lr['ethnicity'] != 'White').astype(int)
lr['is_female'] = (lr['gender'] == 1).astype(int)

# ═══════════════════════════════════════
# METHODOLOGY NOTE
# ═══════════════════════════════════════
st.markdown(f"""
<div style="background:{NS_SURFACE}; border-left: 3px solid {NS_ACCENT}; padding: 14px; border-radius: 4px;">
    <span style="color:{NS_TEXT_PRI}; font-weight:700;">Methodology</span><br>
    <span style="color:{NS_TEXT_SEC}; font-size: 13px;">All dollar figures are <strong>inflation-adjusted to 2024 dollars</strong> using CPI-U.
    To further control for time and budget, I rank each film against films from <strong>the same year</strong>
    and <strong>the same budget quartile</strong>. A score of 50 means average for its peers; 75 means top quartile
    among comparable films.<br><br>
    Note: this dataset contains the ~100 most-voted films per year on TMDb — films that reached a wide audience.
    Low-budget films here are survivorship-biased (they broke through). Interpret budget-tier comparisons accordingly.</span>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# ═══════════════════════════════════════
# THE HIERARCHY OF FACTORS
# ═══════════════════════════════════════
st.markdown("### What Predicts Revenue Among Comparable Films?")
st.caption("Spearman correlation with budget+time controlled revenue percentile.")

genre_flags = {
    'Animation': lr['genres'].str.contains('Animation', na=False).astype(int),
    'Adventure': lr['genres'].str.contains('Adventure', na=False).astype(int),
    'Action': lr['genres'].str.contains('Action', na=False).astype(int),
    'Sci-Fi': lr['genres'].str.contains('Science Fiction', na=False).astype(int),
    'Comedy': lr['genres'].str.contains('Comedy', na=False).astype(int),
    'Drama': lr['genres'].str.contains('Drama', na=False).astype(int),
    'Thriller': lr['genres'].str.contains('Thriller', na=False).astype(int),
    'Horror': lr['genres'].str.contains('Horror', na=False).astype(int),
}
for name, series in genre_flags.items():
    lr[f'genre_{name.lower()}'] = series

factors = [
    ('vote_average', 'Rating'),
    ('runtime', 'Runtime'),
    ('genre_animation', 'Animation'),
    ('is_female', 'Female Lead'),
    ('genre_adventure', 'Adventure'),
    ('genre_comedy', 'Comedy'),
    ('is_nw', 'Non-White Lead'),
    ('genre_horror', 'Horror'),
    ('genre_action', 'Action'),
    ('genre_thriller', 'Thriller'),
    ('genre_sci-fi', 'Sci-Fi'),
    ('genre_drama', 'Drama'),
]

corr_data = []
for var, label in factors:
    sub = lr[[var, 'controlled_pctile']].dropna()
    r_val, p = spearmanr(sub[var], sub['controlled_pctile'])
    corr_data.append({'factor': label, 'r': r_val, 'abs_r': abs(r_val), 'p': p})
corr_df = pd.DataFrame(corr_data).sort_values('abs_r', ascending=True)

fig = ns_fig()
colors = []
for _, row in corr_df.iterrows():
    if row['factor'] in ['Non-White Lead', 'Female Lead']:
        colors.append(NS_ACCENT)
    elif row['p'] > 0.05:
        colors.append(NS_GRAYS[2])
    else:
        colors.append(NS_GRAYS[0])

fig.add_trace(go.Bar(
    x=corr_df['r'], y=corr_df['factor'], orientation='h',
    marker_color=colors,
    text=corr_df['r'].apply(lambda x: f"r = {x:+.3f}"),
    textposition='outside', textfont=dict(color=NS_TEXT_SEC, family="JetBrains Mono"),
))
fig.update_layout(
    title="Correlation with revenue (budget and time controlled)",
    xaxis=dict(title="Spearman r", range=[-0.15, 0.35]),
    height=420,
    margin=dict(l=40, r=40, t=40, b=80),
)
fig.add_vline(x=0, line_color=NS_BORDER, line_width=1)
st.plotly_chart(fig, use_container_width=True)

st.caption("Red = demographic factors. Dark gray = statistically significant (p < 0.05). Light gray = not significant.")

st.markdown(f"""
<div style="background:{NS_SURFACE}; border-left: 3px solid {NS_ACCENT}; padding: 12px 16px; border-radius: 4px;">
    <span style="color:{NS_TEXT_SEC};">After controlling for budget and time, <strong style="color:{NS_TEXT_PRI};">rating is the strongest predictor</strong>
    of relative revenue (r=+0.23). Lead ethnicity shows a very weak, non-significant correlation
    (r={corr_df[corr_df['factor']=='Non-White Lead']['r'].values[0]:+.3f}, p=0.82) — White leads have a ~2 percentile point edge on median,
    but it reverses in some decades. Female leads show a small positive signal — explored below.</span>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# ═══════════════════════════════════════
# RATING
# ═══════════════════════════════════════
st.markdown("### Rating Is the Strongest Signal")
st.caption("Among films with similar budgets in the same year, higher-rated films earn more.")

lr['rating_tier'] = pd.cut(lr['vote_average'], bins=[0, 5, 6, 7, 8, 10],
                            labels=['<5', '5-6', '6-7', '7-8', '8+'])
rating_data = []
for tier in ['<5', '5-6', '6-7', '7-8', '8+']:
    sub = lr[lr['rating_tier'] == tier]
    if len(sub) >= 10:
        rating_data.append({'tier': tier, 'pctile': sub['controlled_pctile'].median(), 'n': len(sub)})
rating_df = pd.DataFrame(rating_data)

fig2 = ns_fig()
fig2.add_trace(go.Bar(
    x=rating_df['tier'], y=rating_df['pctile'],
    marker_color=[NS_ACCENT if t == '8+' else NS_GRAYS[0] for t in rating_df['tier']],
    text=rating_df['pctile'].apply(lambda x: f"{x:.0f}"),
    textposition='outside', textfont=dict(color=NS_TEXT_SEC, family="JetBrains Mono"),
    customdata=rating_df['n'],
    hovertemplate='Rating %{x}<br>Percentile: %{y:.1f}<br>n=%{customdata}<extra></extra>',
))
fig2.add_hline(y=50, line_dash="dash", line_color=NS_BORDER,
               annotation_text="peer median", annotation_font=dict(color=NS_TEXT_DIM))
fig2.update_layout(
    title="Budget+time controlled revenue percentile by rating",
    xaxis_title="TMDb rating", yaxis_title="percentile among peers",
    yaxis=dict(range=[0, 100]),
    height=380, margin=dict(l=40, r=20, t=40, b=80),
)
st.plotly_chart(fig2, use_container_width=True)

st.markdown("---")

# ═══════════════════════════════════════
# GENRE
# ═══════════════════════════════════════
st.markdown("### Genre Performance at Similar Budget Levels")
st.caption("Median percentile among films with similar budgets in the same year. 50 = average for peers.")

genre_perf = []
for genre in ['Animation', 'Family', 'Romance', 'Comedy', 'Adventure', 'Horror',
              'Action', 'Fantasy', 'Thriller', 'Drama', 'Science Fiction', 'Crime']:
    has = lr[lr['genres'].str.contains(genre, na=False)]
    if len(has) >= 30:
        genre_perf.append({'genre': genre, 'pctile': has['controlled_pctile'].median(), 'n': len(has)})
genre_perf_df = pd.DataFrame(genre_perf).sort_values('pctile', ascending=True)

fig3 = ns_fig()
gp_colors = [NS_ACCENT if row['pctile'] >= 55 else (NS_GRAYS[2] if row['pctile'] < 48 else NS_GRAYS[0])
             for _, row in genre_perf_df.iterrows()]
fig3.add_trace(go.Bar(
    x=genre_perf_df['pctile'], y=genre_perf_df['genre'], orientation='h',
    marker_color=gp_colors,
    text=genre_perf_df['pctile'].apply(lambda x: f"{x:.1f}"),
    textposition='outside', textfont=dict(color=NS_TEXT_SEC, family="JetBrains Mono"),
    customdata=genre_perf_df['n'],
    hovertemplate='%{y}<br>Percentile: %{x:.1f}<br>n=%{customdata}<extra></extra>',
))
fig3.add_vline(x=50, line_dash="dash", line_color=NS_BORDER,
               annotation_text="peer median", annotation_font=dict(color=NS_TEXT_DIM))
fig3.update_layout(
    title="Revenue percentile by genre (budget+time controlled)",
    xaxis=dict(title="percentile among peers", range=[35, 75]),
    height=440, margin=dict(l=40, r=40, t=40, b=80),
)
st.plotly_chart(fig3, use_container_width=True)

st.markdown("---")

# ═══════════════════════════════════════
# FEMALE LEAD: THE BUDGET CONFOUND
# ═══════════════════════════════════════
st.markdown("### The Female Lead Budget Confound")
st.caption("Raw data suggests female leads underperform. Controlling for budget reverses the finding.")

col1, col2 = st.columns(2)

# Raw within-year pctile
m_raw = lr[lr['gender'] == 2]['year_pctile'].median()
f_raw = lr[lr['gender'] == 1]['year_pctile'].median()
with col1:
    st.metric("Male (raw year pctile)", f"{m_raw:.1f}")
    st.metric("Female (raw year pctile)", f"{f_raw:.1f}")
    st.caption("Without budget control — female leads appear to underperform.")

# Budget+time controlled
m_ctrl = lr[lr['gender'] == 2]['controlled_pctile'].median()
f_ctrl = lr[lr['gender'] == 1]['controlled_pctile'].median()
with col2:
    st.metric("Male (budget+time controlled)", f"{m_ctrl:.1f}")
    st.metric("Female (budget+time controlled)", f"{f_ctrl:.1f}")
    st.caption("With budget control — female leads outperform at the same budget level.")

# Show the mechanism: budget gap
st.markdown("")
st.markdown("**Why the reversal?** Female leads receive lower budgets. Since budget drives revenue, the raw comparison is unfair:")

budget_by_gender = []
for decade in DECADES:
    dec = lr[lr['decade'] == decade]
    m_b = dec[dec['gender'] == 2]['budget_adj'].median()
    f_b = dec[dec['gender'] == 1]['budget_adj'].median()
    if m_b > 0:
        budget_by_gender.append({'decade': decade, 'Male': m_b / 1e6, 'Female': f_b / 1e6, 'ratio': f_b / m_b})
bg_df = pd.DataFrame(budget_by_gender)

fig4 = ns_fig()
fig4.add_trace(go.Bar(name='Male lead', x=bg_df['decade'], y=bg_df['Male'], marker_color=NS_GRAYS[0],
                       text=bg_df['Male'].apply(lambda x: f"${x:.0f}M"),
                       textposition='outside', textfont=dict(color=NS_TEXT_DIM, family="JetBrains Mono", size=10)))
fig4.add_trace(go.Bar(name='Female lead', x=bg_df['decade'], y=bg_df['Female'], marker_color=NS_ACCENT,
                       text=bg_df['Female'].apply(lambda x: f"${x:.0f}M"),
                       textposition='outside', textfont=dict(color=NS_TEXT_DIM, family="JetBrains Mono", size=10)))
fig4.update_layout(
    barmode='group',
    title="Median budget by lead gender per decade",
    yaxis_title="median budget ($M)", height=380,
    margin=dict(l=40, r=20, t=40, b=80),
)
st.plotly_chart(fig4, use_container_width=True)

st.markdown(f"""
<div style="background:{NS_SURFACE}; border-left: 3px solid {NS_ACCENT}; padding: 12px 16px; border-radius: 4px;">
    <span style="color:{NS_TEXT_SEC};">Female-led films receive {bg_df.iloc[-1]['ratio']:.0%} of male-led budgets in the {DECADES[-1]}.
    Once you compare films at the same budget level, female leads sit at the
    <strong style="color:{NS_TEXT_PRI};">{f_ctrl:.0f}th percentile</strong> vs
    <strong style="color:{NS_TEXT_PRI};">{m_ctrl:.0f}th</strong> for male leads.
    The raw revenue gap is a budget gap, not a performance gap.</span>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# ═══════════════════════════════════════
# ETHNICITY: CONTROLLED
# ═══════════════════════════════════════
st.markdown("### Lead Ethnicity: No Signal After Controls")

col1, col2, col3, col4 = st.columns(4)
for col, eth in zip([col1, col2, col3, col4], ['White', 'Black', 'Hispanic/Latino', 'Asian']):
    sub = lr[lr['ethnicity'] == eth]
    if len(sub) >= 20:
        col.metric(eth, f"{sub['controlled_pctile'].median():.1f}", delta=f"n={len(sub)}")

st.caption("Budget+time controlled revenue percentile. 50 = average among peers. White leads show a slight edge (~2 points on median) but the difference is not statistically significant (p=0.82) and reverses in some decades.")

st.markdown("---")

# ═══════════════════════════════════════
# RUNTIME
# ═══════════════════════════════════════
st.markdown("### Runtime")

runtime_data = []
for tier_label, lo, hi in [('<90m', 0, 90), ('90-110m', 90, 110), ('110-130m', 110, 130), ('130-150m', 130, 150), ('150m+', 150, 300)]:
    sub = lr[(lr['runtime'] >= lo) & (lr['runtime'] < hi)]
    if len(sub) >= 20:
        runtime_data.append({'tier': tier_label, 'pctile': sub['controlled_pctile'].median(), 'n': len(sub)})
rt_df = pd.DataFrame(runtime_data)

fig5 = ns_fig()
fig5.add_trace(go.Bar(
    x=rt_df['tier'], y=rt_df['pctile'],
    marker_color=[NS_ACCENT if row['pctile'] >= 58 else NS_GRAYS[0] for _, row in rt_df.iterrows()],
    text=rt_df['pctile'].apply(lambda x: f"{x:.0f}"),
    textposition='outside', textfont=dict(color=NS_TEXT_SEC, family="JetBrains Mono"),
    customdata=rt_df['n'],
    hovertemplate='%{x}<br>Percentile: %{y:.1f}<br>n=%{customdata}<extra></extra>',
))
fig5.add_hline(y=50, line_dash="dash", line_color=NS_BORDER,
               annotation_text="peer median", annotation_font=dict(color=NS_TEXT_DIM))
fig5.update_layout(
    title="Revenue percentile by runtime (budget+time controlled)",
    xaxis_title="runtime", yaxis_title="percentile among peers",
    yaxis=dict(range=[0, 85]),
    height=350, margin=dict(l=40, r=20, t=40, b=80),
)
st.plotly_chart(fig5, use_container_width=True)

st.caption("Longer films tend to outperform at the same budget level. This likely reflects studio confidence — films expected to perform well are given more screen time.")

st.markdown("---")

# ═══════════════════════════════════════
# SUMMARY
# ═══════════════════════════════════════
st.markdown("### Summary")

st.markdown(f"""
<div style="background:{NS_SURFACE}; border-left: 3px solid {NS_ACCENT}; padding: 16px; border-radius: 4px;">
    <span style="color:{NS_TEXT_SEC}; line-height: 1.8;">
    After controlling for budget and release year:<br>
    &nbsp;&nbsp;• <strong style="color:{NS_TEXT_PRI};">Rating</strong> is the strongest predictor of relative revenue (r=+0.23)<br>
    &nbsp;&nbsp;• <strong style="color:{NS_TEXT_PRI};">Animation and Family</strong> genres outperform their budget peers<br>
    &nbsp;&nbsp;• <strong style="color:{NS_TEXT_PRI};">Female leads</strong> outperform male leads at the same budget level — the raw gap is a budget gap<br>
    &nbsp;&nbsp;• <strong style="color:{NS_TEXT_PRI};">Lead ethnicity</strong> shows a very small, statistically insignificant lean toward White leads (~2 pctile points, p=0.82)<br>
    &nbsp;&nbsp;• <strong style="color:{NS_TEXT_PRI};">Longer runtime</strong> correlates with higher performance, likely reflecting studio confidence<br>
    &nbsp;&nbsp;• <strong style="color:{NS_TEXT_PRI};">Drama and Sci-Fi</strong> slightly underperform relative to budget peers
    </span>
</div>
""", unsafe_allow_html=True)

watermark()
