"""additional findings — patterns in the data worth noting"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from utils import *

apply_brand()
st.markdown("# Additional Findings")
st.markdown(f'<p style="color:{NS_TEXT_DIM};">Patterns that emerged from the data that don\'t fit neatly into the other tabs.</p>', unsafe_allow_html=True)

leads = load_leads()

# ═══════════════════════════════════════
# 1. STAR CONCENTRATION
# ═══════════════════════════════════════
st.markdown("### A Small Number of Actors Carry the Representation Numbers")

actor_counts = leads.groupby(['actor_id', 'actor_name', 'ethnicity']).size().reset_index(name='lead_count')

# Top 10 non-White by lead count
nw_actors = actor_counts[actor_counts['ethnicity'] != 'White'].sort_values('lead_count', ascending=False)
top_10_nw = nw_actors.head(10)
top_10_ids = top_10_nw['actor_id'].values
total_nw_roles = len(leads[leads['ethnicity'] != 'White'])
top_10_roles = leads[leads['actor_id'].isin(top_10_ids)]
top_10_pct = 100 * len(top_10_roles) / total_nw_roles

col1, col2 = st.columns(2)
with col1:
    st.metric("Non-White lead roles (total)", f"{total_nw_roles:,}")
with col2:
    st.metric("Held by top 10 actors", f"{len(top_10_roles):,} ({top_10_pct:.0f}%)")

fig = ns_fig()
fig.add_trace(go.Bar(
    x=top_10_nw['lead_count'], y=top_10_nw['actor_name'], orientation='h',
    marker_color=[ETH_COLORS.get(e, NS_GRAYS[0]) for e in top_10_nw['ethnicity']],
    text=top_10_nw['lead_count'].apply(lambda x: f"{x}"),
    textposition='outside', textfont=dict(color=NS_TEXT_SEC, family="JetBrains Mono", size=12),
    customdata=top_10_nw['ethnicity'],
    hovertemplate='%{y}<br>%{x} lead roles<br>%{customdata}<extra></extra>',
))
fig.update_layout(
    title="Top 10 non-White actors by number of lead roles",
    xaxis=dict(title="number of lead roles", range=[0, 42]),
    yaxis=dict(autorange='reversed'),
    height=420, margin=dict(l=40, r=40, t=40, b=80),
)
st.plotly_chart(fig, use_container_width=True)

# Compare to White actors
w_actors = actor_counts[actor_counts['ethnicity'] == 'White'].sort_values('lead_count', ascending=False)
top_10_w = w_actors.head(10)
total_w_roles = len(leads[leads['ethnicity'] == 'White'])
top_10_w_roles = leads[leads['actor_id'].isin(top_10_w['actor_id'].values)]
top_10_w_pct = 100 * len(top_10_w_roles) / total_w_roles

st.markdown(f"""
<div style="background:{NS_SURFACE}; border-left: 3px solid {NS_ACCENT}; padding: 12px 16px; border-radius: 4px;">
    <span style="color:{NS_TEXT_SEC};">The top 10 non-White lead actors account for <strong style="color:{NS_TEXT_PRI};">{top_10_pct:.0f}%</strong>
    of all non-White lead roles. For comparison, the top 10 White actors account for {top_10_w_pct:.0f}% of White lead roles.
    Non-White representation is concentrated in a much smaller group of actors.</span>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# ═══════════════════════════════════════
# 2. ONE AND DONE
# ═══════════════════════════════════════
st.markdown("### The \"One and Done\" Rate")
st.caption("What percentage of lead actors in each group only appear once as a lead in the dataset?")

one_done = []
for eth in ['White', 'Black', 'Hispanic/Latino', 'Asian']:
    actors = leads[leads['ethnicity'] == eth].groupby('actor_id').size()
    one = (actors == 1).sum()
    total = len(actors)
    one_done.append({'ethnicity': eth, 'one_role_pct': 100 * one / total, 'one_role': one, 'total_actors': total})
od_df = pd.DataFrame(one_done).sort_values('one_role_pct', ascending=True)

fig2 = ns_fig()
fig2.add_trace(go.Bar(
    x=od_df['one_role_pct'], y=od_df['ethnicity'], orientation='h',
    marker_color=[NS_ACCENT if row['ethnicity'] == 'Asian' else NS_GRAYS[0] for _, row in od_df.iterrows()],
    text=od_df.apply(lambda r: f"{r['one_role_pct']:.1f}% ({int(r['one_role'])}/{int(r['total_actors'])})", axis=1),
    textposition='outside', textfont=dict(color=NS_TEXT_SEC, family="JetBrains Mono"),
))
fig2.update_layout(
    title="% of lead actors who only got one lead role in the dataset",
    xaxis=dict(title="% one-and-done", range=[0, 100]),
    height=300, margin=dict(l=40, r=40, t=40, b=80),
)
st.plotly_chart(fig2, use_container_width=True)

# Breakdown: do repeat non-White actors get more chances over time?
st.markdown("**Has this changed over time?**")
oad_time = []
for period, decades in [('1970s–1990s', ['1970s', '1980s', '1990s']), ('2000s–2020s', ['2000s', '2010s', '2020s'])]:
    period_leads = leads[leads['decade'].isin(decades)]
    for eth in ['White', 'Non-White']:
        if eth == 'White':
            sub = period_leads[period_leads['ethnicity'] == 'White']
        else:
            sub = period_leads[period_leads['ethnicity'] != 'White']
        actors = sub.groupby('actor_id').size()
        one = (actors == 1).sum()
        total = len(actors)
        oad_time.append({'period': period, 'group': eth, 'pct': 100 * one / total if total > 0 else 0, 'n': total})
oad_t = pd.DataFrame(oad_time)

fig2b = ns_fig()
for group, color in [('White', NS_GRAYS[0]), ('Non-White', NS_ACCENT)]:
    sub = oad_t[oad_t['group'] == group]
    fig2b.add_trace(go.Bar(
        name=group, x=sub['period'], y=sub['pct'],
        marker_color=color,
        text=sub['pct'].apply(lambda x: f"{x:.1f}%"),
        textposition='outside', textfont=dict(color=NS_TEXT_DIM, family="JetBrains Mono", size=11),
    ))
fig2b.update_layout(
    barmode='group',
    title="One-and-done rate: earlier vs later decades",
    yaxis_title="% of actors with only 1 lead role",
    height=350, margin=dict(l=40, r=20, t=40, b=80),
)
st.plotly_chart(fig2b, use_container_width=True)

st.markdown("---")

# ═══════════════════════════════════════
# 3. BUDGET BY ETHNICITY
# ═══════════════════════════════════════
st.markdown("### The Budget Distribution by Ethnicity")
st.caption("Inflation-adjusted to 2024 dollars.")

lr = leads[(leads['revenue_adj'] > 0) & (leads['budget_adj'] > 0)].copy()

budget_eth = []
for eth in ['White', 'Black', 'Hispanic/Latino', 'Asian']:
    sub = lr[lr['ethnicity'] == eth]
    budget_eth.append({
        'ethnicity': eth,
        'median_budget': sub['budget_adj'].median() / 1e6,
        'median_revenue': sub['revenue_adj'].median() / 1e6,
        'n': len(sub),
    })
be_df = pd.DataFrame(budget_eth)

fig3 = ns_fig()
fig3.add_trace(go.Bar(
    name='Median budget', x=be_df['ethnicity'], y=be_df['median_budget'],
    marker_color=NS_GRAYS[0],
    text=be_df['median_budget'].apply(lambda x: f"${x:.0f}M"),
    textposition='outside', textfont=dict(color=NS_TEXT_DIM, family="JetBrains Mono", size=11),
))
fig3.add_trace(go.Bar(
    name='Median revenue', x=be_df['ethnicity'], y=be_df['median_revenue'],
    marker_color=NS_ACCENT,
    text=be_df['median_revenue'].apply(lambda x: f"${x:.0f}M"),
    textposition='outside', textfont=dict(color=NS_TEXT_DIM, family="JetBrains Mono", size=11),
))
fig3.update_layout(
    barmode='group',
    title="Median budget and revenue by lead ethnicity (2024 dollars)",
    yaxis_title="$M (2024)", height=420,
    margin=dict(l=40, r=20, t=40, b=80),
)
st.plotly_chart(fig3, use_container_width=True)

st.markdown(f"""
<div style="background:{NS_SURFACE}; border-left: 3px solid {NS_ACCENT}; padding: 12px 16px; border-radius: 4px;">
    <span style="color:{NS_TEXT_SEC};">Black leads receive the highest median budgets (${be_df[be_df['ethnicity']=='Black']['median_budget'].values[0]:.0f}M)
    and the highest median revenue (${be_df[be_df['ethnicity']=='Black']['median_revenue'].values[0]:.0f}M). This likely reflects selection bias —
    the Black actors who break through to lead roles tend to be in large franchise or action films
    (Denzel Washington, Dwayne Johnson, Will Smith).</span>
</div>
""", unsafe_allow_html=True)

st.markdown("")

# Budget by ethnicity over time
st.markdown("**Budget by ethnicity over time (inflation-adjusted)**")

budget_time = []
for decade in DECADES:
    dec = lr[lr['decade'] == decade]
    for eth in ['White', 'Black']:
        sub = dec[dec['ethnicity'] == eth]
        if len(sub) >= 10:
            budget_time.append({'decade': decade, 'ethnicity': eth, 'median_budget': sub['budget_adj'].median() / 1e6})
bt_df = pd.DataFrame(budget_time)

fig4 = ns_fig()
for eth, color in [('White', NS_GRAYS[0]), ('Black', NS_ACCENT)]:
    sub = bt_df[bt_df['ethnicity'] == eth]
    fig4.add_trace(go.Scatter(
        x=sub['decade'], y=sub['median_budget'], name=eth,
        line=dict(color=color, width=3),
        mode='lines+markers', marker=dict(size=7),
    ))
fig4.update_layout(
    title="Median budget for White vs Black leads (2024 dollars)",
    yaxis_title="median budget ($M, 2024)", height=380,
    margin=dict(l=40, r=20, t=40, b=80),
)
st.plotly_chart(fig4, use_container_width=True)

watermark()
