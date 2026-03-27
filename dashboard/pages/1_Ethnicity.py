"""ethnicity — representation, census comparison, and financial correlation"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from utils import *

apply_brand()
st.markdown("# Ethnicity")
st.markdown(f'<p style="color:{NS_TEXT_DIM};">Lead actor representation over time, compared to U.S. census demographics and financial performance.</p>', unsafe_allow_html=True)

leads = load_leads()

# ═══════════════════════════════════════
# CONTROLS
# ═══════════════════════════════════════
col1, col2, col3 = st.columns(3)
with col1:
    selected_eth = st.multiselect(
        "Ethnicities",
        ['White', 'Black', 'Hispanic/Latino', 'Asian'],
        default=['White', 'Black', 'Hispanic/Latino', 'Asian'],
    )
with col2:
    smoothing = st.slider("Smoothing (years)", 1, 7, 3)
with col3:
    show_census = st.checkbox("Show census comparison", value=True)

# ═══════════════════════════════════════
# REPRESENTATION OVER TIME
# ═══════════════════════════════════════
st.markdown("### Lead Representation vs Census Demographics")

annual_data = []
for year in sorted(leads['year'].unique()):
    yr_df = leads[leads['year'] == year]
    total = len(yr_df)
    for eth in ETH_ORDER:
        cnt = len(yr_df[yr_df['ethnicity'] == eth])
        annual_data.append({'year': year, 'ethnicity': eth, 'pct': 100 * cnt / total if total > 0 else 0})
annual = pd.DataFrame(annual_data)

line_colors = {'White': NS_GRAYS[0], 'Black': NS_ACCENT, 'Hispanic/Latino': NS_SECONDARY, 'Asian': NS_BASELINE}

fig = ns_fig()
for eth in selected_eth:
    eth_data = annual[annual['ethnicity'] == eth].sort_values('year')
    eth_data['smooth'] = eth_data['pct'].rolling(smoothing, center=True).mean()
    fig.add_trace(go.Scatter(
        x=eth_data['year'], y=eth_data['smooth'],
        name=f'{eth} (film)', line=dict(color=line_colors.get(eth, NS_GRAYS[0]), width=3),
        mode='lines',
    ))
    if show_census:
        cx, cy = [], []
        for decade in DECADES:
            ds = int(decade[:4])
            if eth in CENSUS[decade]:
                cx.extend([ds, ds + 9])
                cy.extend([CENSUS[decade][eth], CENSUS[decade][eth]])
        fig.add_trace(go.Scatter(
            x=cx, y=cy, name=f'{eth} (census)',
            line=dict(color=line_colors.get(eth, NS_GRAYS[0]), width=2, dash='dot'),
            mode='lines', opacity=0.7,
        ))
fig.update_layout(
    title="Lead ethnicity % vs U.S. census % over time",
    xaxis_title="", yaxis_title="% of lead roles",
    height=500, margin=dict(l=40, r=20, t=40, b=80),
    hovermode='x unified',
)
st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# ═══════════════════════════════════════
# REPRESENTATION RATIO HEATMAP
# ═══════════════════════════════════════
st.markdown("### Representation Ratio by Decade")
st.caption("Film % ÷ census %. A value of 1.0 = parity. Red = overrepresented. Blue = underrepresented.")

ratio_data = []
for decade in DECADES:
    dec = leads[leads['decade'] == decade]
    total = len(dec)
    for eth in ['White', 'Black', 'Hispanic/Latino', 'Asian']:
        fp = 100 * len(dec[dec['ethnicity'] == eth]) / total if total > 0 else 0
        cp = CENSUS[decade].get(eth, 0)
        ratio_data.append({
            'decade': decade, 'ethnicity': eth,
            'ratio': round(fp / cp, 2) if cp > 0 else 0,
            'film_pct': round(fp, 1), 'census_pct': round(cp, 1),
        })

ratio_df = pd.DataFrame(ratio_data)
ratio_pivot = ratio_df.pivot(index='ethnicity', columns='decade', values='ratio')
ratio_pivot = ratio_pivot.reindex(['White', 'Black', 'Hispanic/Latino', 'Asian'])

fig2 = px.imshow(
    ratio_pivot.values,
    x=ratio_pivot.columns.tolist(), y=ratio_pivot.index.tolist(),
    color_continuous_scale=[[0, NS_BASELINE], [0.5, NS_BASE], [1, NS_ACCENT]],
    zmin=0, zmax=2, text_auto='.2f',
    labels=dict(color="ratio"),
)
fig2.update_layout(
    template=NS_PLOTLY_TEMPLATE,
    height=280, margin=dict(l=20, r=20, t=20, b=20),
    font=dict(family="JetBrains Mono, monospace"),
)
st.plotly_chart(fig2, use_container_width=True)

st.markdown(f"""
<div style="background:{NS_SURFACE}; border-left: 3px solid {NS_ACCENT}; padding: 16px; border-radius: 4px;">
    <span class="ns-accent">Key numbers:</span>
    <span style="color:{NS_TEXT_SEC};">White representation ratio rose from 1.10x in the 1970s to 1.29x in the 2020s, as population
    demographics shifted faster than casting patterns. Black leads reached 1.01x (census parity) in the 2020s.
    Hispanic/Latino representation sits at 0.36x.</span>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# ═══════════════════════════════════════
# TRANSITION: SO DOES IT MATTER FINANCIALLY?
# ═══════════════════════════════════════
st.markdown("### Lead Ethnicity and Financial Performance")
st.markdown(f'<p style="color:{NS_TEXT_SEC};">How does lead actor ethnicity correlate with budget, revenue, and ROI?</p>', unsafe_allow_html=True)

lr = leads[(leads['revenue'] > 0) & (leads['budget'] > 0)].copy()
lr['roi'] = lr['revenue_adj'] / lr['budget_adj']
lr['year_pctile'] = lr.groupby('year')['revenue'].rank(pct=True) * 100
lr['eth_group'] = lr['ethnicity'].apply(
    lambda x: x if x in ['Black', 'Hispanic/Latino', 'Asian'] else ('Other' if x != 'White' else 'White')
)

# ── Budget vs Revenue scatter with decade slider ──
scatter_colors = {'White': NS_GRAYS[0], 'Black': NS_ACCENT, 'Hispanic/Latino': NS_SECONDARY, 'Asian': NS_BASELINE, 'Other': NS_POSITIVE}

scatter_decade = st.select_slider("Filter by decade", options=['All'] + DECADES, value='All', key="scatter_decade")
scatter_data = lr if scatter_decade == 'All' else lr[lr['decade'] == scatter_decade]

fig3 = ns_fig()
for eth in ['White', 'Other', 'Asian', 'Hispanic/Latino', 'Black']:
    sub = scatter_data[scatter_data['eth_group'] == eth]
    if len(sub) == 0:
        continue
    fig3.add_trace(go.Scatter(
        x=sub['budget_adj'], y=sub['revenue_adj'], mode='markers',
        marker=dict(size=5, color=scatter_colors[eth], opacity=0.25 if eth == 'White' else 0.7),
        name=f"{eth} ({len(sub)})",
        text=sub['title'] + ' (' + sub['year'].astype(str) + ')',
        hovertemplate='%{text}<br>budget: $%{x:,.0f}<br>revenue: $%{y:,.0f}<extra></extra>',
    ))
# Break-even line
fig3.add_trace(go.Scatter(
    x=[1e5, 1e10], y=[1e5, 1e10],
    mode='lines', line=dict(color=NS_BORDER, dash='dot', width=1),
    name='Break even (1:1)', showlegend=True,
))

# Trend lines: White vs Non-White in log space
for label, mask, color, dash in [
    ('White trend', scatter_data['eth_group'] == 'White', '#E7E5E4', 'dash'),
    ('Non-White trend', scatter_data['eth_group'] != 'White', '#DC2626', 'solid'),
]:
    sub = scatter_data[mask].copy()
    sub = sub[(sub['budget_adj'] > 0) & (sub['revenue_adj'] > 0)]
    if len(sub) < 10:
        continue
    log_b = np.log10(sub['budget_adj'])
    log_r = np.log10(sub['revenue_adj'])
    coeffs = np.polyfit(log_b, log_r, 1)
    x_range = np.linspace(log_b.min(), log_b.max(), 50)
    y_range = np.polyval(coeffs, x_range)
    fig3.add_trace(go.Scatter(
        x=10**x_range, y=10**y_range,
        mode='lines', line=dict(color=color, width=4, dash=dash),
        name=label, showlegend=True,
    ))

title_suffix = f" ({scatter_decade})" if scatter_decade != 'All' else ""
fig3.update_layout(
    title=f"Budget vs revenue by lead ethnicity{title_suffix}",
    xaxis=dict(type='log', title='budget (2024 $)'), yaxis=dict(type='log', title='revenue (2024 $)'),
    height=520, margin=dict(l=40, r=20, t=40, b=80),

)
st.plotly_chart(fig3, use_container_width=True)

st.caption("Dashed diagonal = break even (revenue equals budget). Dotted lines = log-log trend lines for White and non-White leads. Points above the diagonal earned more than their budget.")

# ── ROI metrics ──
st.markdown("### Median ROI by Ethnicity")

col1, col2, col3, col4 = st.columns(4)
for col, eth in zip([col1, col2, col3, col4], ['White', 'Black', 'Hispanic/Latino', 'Asian']):
    sub = lr[lr['ethnicity'] == eth]
    if len(sub) >= 10:
        col.metric(eth, f"{sub['roi'].median():.2f}x", delta=f"n={len(sub)}")

st.markdown(f"""
<div style="background:{NS_SURFACE}; border-left: 3px solid {NS_ACCENT}; padding: 12px 16px; border-radius: 4px;">
    <span style="color:{NS_TEXT_SEC};">White leads show the highest overall median ROI, but the margin is narrow and it shifts
    decade to decade. In the 2010s, Black leads had higher ROI; in the 2000s, Hispanic/Latino leads did.</span>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# ── Within-year percentile ──
st.markdown("### Controlling for Time")
st.caption("Revenue percentile within each year — removes inflation and industry growth as confounds.")

pctile_data = []
for decade in DECADES:
    dec = lr[lr['decade'] == decade]
    w = dec[dec['ethnicity'] == 'White']['year_pctile'].median()
    nw = dec[dec['ethnicity'] != 'White']['year_pctile']
    if len(nw) >= 5:
        pctile_data.append({'decade': decade, 'white': w, 'non-white': nw.median()})
pctile_df = pd.DataFrame(pctile_data)

fig4 = ns_fig()
fig4.add_trace(go.Bar(name='White lead', x=pctile_df['decade'], y=pctile_df['white'], marker_color=NS_GRAYS[0]))
fig4.add_trace(go.Bar(name='Non-White lead', x=pctile_df['decade'], y=pctile_df['non-white'], marker_color=NS_ACCENT))
fig4.add_hline(y=50, line_dash="dash", line_color=NS_BORDER, annotation_text="50th pctile",
               annotation_font=dict(color=NS_TEXT_DIM))
fig4.update_layout(
    barmode='group',
    title="Within-year revenue percentile: White vs non-White leads by decade",
    yaxis_title="revenue percentile (higher = better)", height=400,
    margin=dict(l=40, r=20, t=40, b=80),

)
st.plotly_chart(fig4, use_container_width=True)

watermark()
