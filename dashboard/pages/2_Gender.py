"""gender — representation, budget allocation, and financial performance"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from scipy.stats import spearmanr
from utils import *

apply_brand()
st.markdown("# Gender")
st.markdown(f'<p style="color:{NS_TEXT_DIM};">Gender representation over time, budget allocation, and financial performance.</p>', unsafe_allow_html=True)

leads = load_leads()
GENDER_MAP = {1: 'Female', 2: 'Male'}
leads = leads[leads['gender'].isin([1, 2])].copy()
leads['gender_label'] = leads['gender'].map(GENDER_MAP)

# ═══════════════════════════════════════
# FEMALE LEADS OVER TIME
# ═══════════════════════════════════════
st.markdown("### Female Lead Representation over Time")

fl_annual = []
for year in sorted(leads['year'].unique()):
    yr = leads[leads['year'] == year]
    total = len(yr)
    female = len(yr[yr['gender'] == 1])
    fl_annual.append({'year': year, 'pct': 100 * female / total if total > 0 else 0})
fl_df = pd.DataFrame(fl_annual)
fl_df['rolling'] = fl_df['pct'].rolling(3, center=True).mean()

fig = ns_fig()
fig.add_trace(go.Scatter(
    x=fl_df['year'], y=fl_df['pct'],
    mode='markers', marker=dict(size=4, color=NS_GRAYS[0], opacity=0.4),
    name='Annual',
))
fig.add_trace(go.Scatter(
    x=fl_df['year'], y=fl_df['rolling'],
    mode='lines', line=dict(color=NS_ACCENT, width=3),
    name='3-year rolling avg',
))
fig.add_hline(y=50, line_dash="dash", line_color=NS_BORDER,
              annotation_text="parity", annotation_font=dict(color=NS_TEXT_DIM))
fig.update_layout(
    title="Female leads as % of all leads, 1970–2024",
    xaxis_title="", yaxis_title="% female leads",
    yaxis=dict(range=[0, 55]),
    height=420, margin=dict(l=40, r=20, t=40, b=80),
)
st.plotly_chart(fig, use_container_width=True)

# Decade metrics
col1, col2, col3 = st.columns(3)
early = leads[leads['decade'] == '1970s']
latest = leads[leads['decade'] == DECADES[-1]]
early_f = 100 * len(early[early['gender'] == 1]) / len(early) if len(early) > 0 else 0
latest_f = 100 * len(latest[latest['gender'] == 1]) / len(latest) if len(latest) > 0 else 0
with col1:
    st.metric("1970s", f"{early_f:.1f}%")
with col2:
    st.metric(DECADES[-1], f"{latest_f:.1f}%")
with col3:
    st.metric("Change", f"+{latest_f - early_f:.1f}pp")

st.markdown("---")

# ═══════════════════════════════════════
# THE BUDGET GAP
# ═══════════════════════════════════════
st.markdown("### The Budget Gap")
st.markdown(f'<p style="color:{NS_TEXT_SEC};">Median budget comparison for male-led vs female-led films by decade.</p>', unsafe_allow_html=True)

lr = leads[(leads['revenue'] > 0) & (leads['budget'] > 0)].copy()
lr['roi'] = lr['revenue_adj'] / lr['budget_adj']

budget_gap = []
for decade in DECADES:
    dec = lr[lr['decade'] == decade]
    m_budget = dec[dec['gender'] == 2]['budget_adj'].median()
    f_budget = dec[dec['gender'] == 1]['budget_adj'].median()
    budget_gap.append({
        'decade': decade,
        'Male': m_budget / 1e6,
        'Female': f_budget / 1e6,
        'ratio': f_budget / m_budget if m_budget > 0 else 0,
    })
bg_df = pd.DataFrame(budget_gap)

fig2 = ns_fig()
fig2.add_trace(go.Bar(
    name='Male lead', x=bg_df['decade'], y=bg_df['Male'],
    marker_color=NS_GRAYS[0],
    text=bg_df['Male'].apply(lambda x: f"${x:.0f}M"),
    textposition='outside', textfont=dict(color=NS_TEXT_DIM, family="JetBrains Mono", size=10),
))
fig2.add_trace(go.Bar(
    name='Female lead', x=bg_df['decade'], y=bg_df['Female'],
    marker_color=NS_ACCENT,
    text=bg_df['Female'].apply(lambda x: f"${x:.0f}M"),
    textposition='outside', textfont=dict(color=NS_TEXT_DIM, family="JetBrains Mono", size=10),
))
fig2.update_layout(
    barmode='group',
    title="Median budget: male-led vs female-led films (2024 dollars)",
    yaxis_title="median budget ($M, 2024)", height=400,
    margin=dict(l=40, r=20, t=40, b=80),

)
st.plotly_chart(fig2, use_container_width=True)

latest_ratio = bg_df.iloc[-1]['ratio']
early_ratio = bg_df.iloc[0]['ratio']
st.markdown(f"""
<div style="background:{NS_SURFACE}; border-left: 3px solid {NS_ACCENT}; padding: 12px 16px; border-radius: 4px;">
    <span style="color:{NS_TEXT_SEC};">In the 1970s, female-led films received {early_ratio:.0%} of male-led budgets.
    By the {DECADES[-1]}, that ratio was <span class="ns-accent">{latest_ratio:.0%}</span>. Female lead representation
    increased while the relative budget ratio decreased.</span>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# ═══════════════════════════════════════
# ROI: DESPITE LOWER BUDGETS
# ═══════════════════════════════════════
st.markdown("### ROI by Gender")

col1, col2 = st.columns(2)
m_roi = lr[lr['gender'] == 2]['roi'].median()
f_roi = lr[lr['gender'] == 1]['roi'].median()
with col1:
    st.metric("Male Lead Median ROI", f"{m_roi:.2f}x", delta=f"n={len(lr[lr['gender'] == 2])}")
with col2:
    st.metric("Female Lead Median ROI", f"{f_roi:.2f}x", delta=f"n={len(lr[lr['gender'] == 1])}")

# ROI over time
roi_gender = []
for decade in DECADES:
    dec = lr[lr['decade'] == decade]
    for g in [2, 1]:
        sub = dec[dec['gender'] == g]
        if len(sub) >= 10:
            roi_gender.append({'decade': decade, 'gender': GENDER_MAP[g], 'roi': sub['roi'].median(), 'n': len(sub)})
roi_g_df = pd.DataFrame(roi_gender)

fig3 = ns_fig()
gender_colors = {'Male': NS_GRAYS[0], 'Female': NS_ACCENT}
for g in ['Male', 'Female']:
    sub = roi_g_df[roi_g_df['gender'] == g]
    fig3.add_trace(go.Scatter(
        x=sub['decade'], y=sub['roi'], name=g,
        line=dict(color=gender_colors[g], width=3),
        mode='lines+markers', marker=dict(size=7),
        customdata=sub['n'],
        hovertemplate='%{x}<br>%{y:.2f}x ROI<br>n=%{customdata}<extra></extra>',
    ))
fig3.add_hline(y=1, line_dash="dash", line_color=NS_BORDER,
               annotation_text="break even", annotation_font=dict(color=NS_TEXT_DIM))
fig3.update_layout(
    title="Median ROI by lead gender per decade",
    yaxis_title="median ROI (revenue ÷ budget)", height=400,
    margin=dict(l=40, r=20, t=40, b=80),

)
st.plotly_chart(fig3, use_container_width=True)

st.markdown(f"""
<div style="background:{NS_SURFACE}; border-left: 3px solid {NS_ACCENT}; padding: 12px 16px; border-radius: 4px;">
    <span style="color:{NS_TEXT_SEC};">Female-led films show higher median ROI than male-led films in every decade measured,
    while receiving lower median budgets.</span>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# ═══════════════════════════════════════
# BUDGET VS REVENUE SCATTER BY GENDER
# ═══════════════════════════════════════
st.markdown("### Budget vs Revenue by Gender")

scatter_decade = st.select_slider("Filter by decade", options=['All'] + DECADES, value='All', key="gender_scatter_decade")
scatter_data = lr if scatter_decade == 'All' else lr[lr['decade'] == scatter_decade]

fig4 = ns_fig()
for g in [2, 1]:
    sub = scatter_data[scatter_data['gender'] == g]
    fig4.add_trace(go.Scatter(
        x=sub['budget_adj'], y=sub['revenue_adj'], mode='markers',
        marker=dict(size=5, color=gender_colors[GENDER_MAP[g]], opacity=0.25 if g == 2 else 0.7),
        name=f"{GENDER_MAP[g]} ({len(sub)})",
        text=sub['title'] + ' (' + sub['year'].astype(str) + ')',
        hovertemplate='%{text}<br>budget: $%{x:,.0f}<br>revenue: $%{y:,.0f}<extra></extra>',
    ))
# Break-even line
fig4.add_trace(go.Scatter(
    x=[1e5, 1e10], y=[1e5, 1e10],
    mode='lines', line=dict(color=NS_BORDER, dash='dot', width=1),
    name='Break even (1:1)', showlegend=True,
))

# Trend lines by gender in log space
for g, color, label, dash in [(2, '#E7E5E4', 'Male trend', 'dash'), (1, '#DC2626', 'Female trend', 'solid')]:
    sub = scatter_data[(scatter_data['gender'] == g) & (scatter_data['budget_adj'] > 0) & (scatter_data['revenue_adj'] > 0)]
    if len(sub) < 10:
        continue
    log_b = np.log10(sub['budget_adj'])
    log_r = np.log10(sub['revenue_adj'])
    coeffs = np.polyfit(log_b, log_r, 1)
    x_range = np.linspace(log_b.min(), log_b.max(), 50)
    y_range = np.polyval(coeffs, x_range)
    fig4.add_trace(go.Scatter(
        x=10**x_range, y=10**y_range,
        mode='lines', line=dict(color=color, width=4, dash=dash),
        name=label, showlegend=True,
    ))

title_suffix = f" ({scatter_decade})" if scatter_decade != 'All' else ""
fig4.update_layout(
    title=f"Budget vs revenue by lead gender{title_suffix}",
    xaxis=dict(type='log', title='budget (2024 $)'), yaxis=dict(type='log', title='revenue (2024 $)'),
    height=500, margin=dict(l=40, r=20, t=40, b=80),

)
st.plotly_chart(fig4, use_container_width=True)

st.caption("Dashed diagonal = break even (revenue equals budget). Dotted lines = log-log trend lines by gender. Points above the diagonal earned more than their budget.")

st.markdown("---")

# ═══════════════════════════════════════
# LEAD SHARE BY GROUP OVER TIME
# ═══════════════════════════════════════
st.markdown("### Lead Role Share by Group over Time")
st.caption("All groups are gaining lead role share as White male representation decreases.")

barrier_data = []
for decade in DECADES:
    dec = leads[leads['decade'] == decade]
    total_dec = len(dec)
    if total_dec == 0:
        continue
    groups = {
        'White Male': (dec['ethnicity'] == 'White') & (dec['gender'] == 2),
        'White Female': (dec['ethnicity'] == 'White') & (dec['gender'] == 1),
        'Non-White Male': (dec['ethnicity'] != 'White') & (dec['gender'] == 2),
        'Non-White Female': (dec['ethnicity'] != 'White') & (dec['gender'] == 1),
    }
    for label, mask in groups.items():
        barrier_data.append({'decade': decade, 'group': label, 'pct': 100 * len(dec[mask]) / total_dec})
barrier_df = pd.DataFrame(barrier_data)

group_colors = {
    'White Male': NS_GRAYS[0],
    'White Female': NS_GRAYS[1],
    'Non-White Male': NS_BASELINE,
    'Non-White Female': NS_ACCENT,
}

fig6 = ns_fig()
for group in ['White Male', 'White Female', 'Non-White Male', 'Non-White Female']:
    sub = barrier_df[barrier_df['group'] == group]
    fig6.add_trace(go.Scatter(
        x=sub['decade'], y=sub['pct'], name=group,
        mode='lines+markers',
        line=dict(color=group_colors[group], width=3 if 'Non-White' in group else 2),
        marker=dict(size=7),
    ))
fig6.update_layout(
    title="% of leads by group — all groups rising as White male share decreases",
    yaxis_title="% of all leads", height=450,
    margin=dict(l=40, r=20, t=40, b=80),

)
st.plotly_chart(fig6, use_container_width=True)

# Takeaway
latest_total = len(latest)
nwf_latest = len(latest[(latest['ethnicity'] != 'White') & (latest['gender'] == 1)])
nwf_pct = 100 * nwf_latest / latest_total if latest_total > 0 else 0
wm_latest = len(latest[(latest['ethnicity'] == 'White') & (latest['gender'] == 2)])
wm_pct = 100 * wm_latest / latest_total if latest_total > 0 else 0

st.markdown(f"""
<div style="background:{NS_SURFACE}; border-left: 3px solid {NS_ACCENT}; padding: 16px; border-radius: 4px;">
    <span class="ns-accent">Key numbers:</span>
    <span style="color:{NS_TEXT_SEC};">In the {DECADES[-1]}, White men hold {wm_pct:.1f}% of lead roles (down from ~80% in the 1970s).
    White women, non-White men, and non-White women have all increased their share over the same period.</span>
</div>
""", unsafe_allow_html=True)

watermark()
