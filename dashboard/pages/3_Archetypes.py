"""archetypes — role distribution by ethnicity"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from utils import *

apply_brand()
st.markdown("# Archetypes")
st.markdown(f'<p style="color:{NS_TEXT_DIM};">Archetype distribution by ethnicity across top 100 films per decade (manually verified).</p>', unsafe_allow_html=True)

df = load_reliable()

# ── Sidekick ceiling ──
st.markdown("### Lead vs Sidekick Distribution")

ceiling_data = []
for eth in ['Black', 'Hispanic/Latino', 'Asian']:
    lt = len(df[df['archetype'] == 'Lead'])
    st_total = len(df[df['archetype'] == 'Sidekick'])
    lp = 100 * len(df[(df['archetype'] == 'Lead') & (df['ethnicity'] == eth)]) / lt if lt > 0 else 0
    sp = 100 * len(df[(df['archetype'] == 'Sidekick') & (df['ethnicity'] == eth)]) / st_total if st_total > 0 else 0
    ceiling_data.append({'ethnicity': eth, 'lead': lp, 'sidekick': sp, 'ratio': sp / lp if lp > 0 else 0})
ceiling_df = pd.DataFrame(ceiling_data)

fig = ns_fig()
fig.add_trace(go.Bar(name='% of leads', x=ceiling_df['ethnicity'], y=ceiling_df['lead'], marker_color=NS_GRAYS[0]))
fig.add_trace(go.Bar(name='% of sidekicks', x=ceiling_df['ethnicity'], y=ceiling_df['sidekick'], marker_color=NS_ACCENT))
for i, row in ceiling_df.iterrows():
    fig.add_annotation(x=row['ethnicity'], y=max(row['lead'], row['sidekick']) + 0.8,
                        text=f"{row['ratio']:.1f}x", showarrow=False,
                        font=dict(size=16, color=NS_ACCENT, family="JetBrains Mono"))
fig.update_layout(
    barmode='group',
    title="Share of lead roles vs sidekick roles by ethnicity",
    yaxis_title="% of archetype", height=420,
    margin=dict(l=40, r=20, t=40, b=80),

)
st.plotly_chart(fig, use_container_width=True)

# ── Diversity by archetype ──
st.markdown("### Non-White Representation by Archetype")

div_data = []
for arch in ['Sidekick', 'Supporting', 'Villain', 'Lead', 'Love Interest']:
    a = df[df['archetype'] == arch]
    total = len(a)
    nw = len(a[a['ethnicity'] != 'White'])
    div_data.append({'archetype': arch, 'pct_nonwhite': 100 * nw / total if total > 0 else 0, 'n': total})
div_df = pd.DataFrame(div_data)

fig2 = ns_fig()
colors = [NS_ACCENT if row['archetype'] == 'Love Interest' else NS_GRAYS[0] for _, row in div_df.iterrows()]
fig2.add_trace(go.Bar(
    x=div_df['archetype'], y=div_df['pct_nonwhite'],
    marker_color=colors,
    text=div_df['pct_nonwhite'].apply(lambda x: f"{x:.1f}%"),
    textposition='outside', textfont=dict(color=NS_TEXT_SEC, family="JetBrains Mono"),
))
li_row = div_df[div_df['archetype'] == 'Love Interest']
li_pct_white = 100 - li_row['pct_nonwhite'].values[0] if len(li_row) > 0 else 0
fig2.update_layout(
    title=f"Love Interest is {li_pct_white:.1f}% White — the highest of any archetype",
    yaxis_title="% non-white", height=380,
    margin=dict(l=40, r=20, t=40, b=80),
)
st.plotly_chart(fig2, use_container_width=True)

# ── Archetype diversity over time ──
st.markdown("### How Archetype Diversity has changed")

li_by_decade = []
for decade in DECADES:
    dec = df[df['decade'] == decade]
    for arch in ['Lead', 'Villain', 'Love Interest', 'Sidekick']:
        a = dec[dec['archetype'] == arch]
        total = len(a)
        nw = len(a[a['ethnicity'] != 'White'])
        li_by_decade.append({'decade': decade, 'archetype': arch, 'pct': 100 * nw / total if total > 0 else 0})
li_df = pd.DataFrame(li_by_decade)

arch_colors = {'Lead': NS_GRAYS[1], 'Villain': NS_BASELINE, 'Love Interest': NS_ACCENT, 'Sidekick': NS_SECONDARY}

fig3 = ns_fig()
for arch in ['Lead', 'Villain', 'Love Interest', 'Sidekick']:
    sub = li_df[li_df['archetype'] == arch]
    fig3.add_trace(go.Scatter(
        x=sub['decade'], y=sub['pct'], name=arch,
        line=dict(color=arch_colors[arch], width=2 if arch != 'Love Interest' else 3),
        mode='lines+markers', marker=dict(size=6),
    ))
fig3.update_layout(
    title="% non-White by archetype over time",
    yaxis_title="% non-white", height=420,
    margin=dict(l=40, r=20, t=40, b=80),
)
st.plotly_chart(fig3, use_container_width=True)

# ── Rate of change by archetype ──
st.markdown("### Rate of Diversification by Archetype")
st.caption("Change in White % from the 1970s to the 2020s. 'Power' roles (Lead, Villain) are diversifying slowest.")

change_data = []
for arch in ['Lead', 'Villain', 'Love Interest', 'Sidekick', 'Supporting']:
    early = df[(df['decade'] == '1970s') & (df['archetype'] == arch)]
    late = df[(df['decade'] == '2020s') & (df['archetype'] == arch)]
    e_pct = 100 * len(early[early['ethnicity'] == 'White']) / len(early) if len(early) > 0 else 0
    l_pct = 100 * len(late[late['ethnicity'] == 'White']) / len(late) if len(late) > 0 else 0
    change_data.append({
        'archetype': arch,
        'white_1970s': e_pct,
        'white_2020s': l_pct,
        'change_pp': l_pct - e_pct,
    })
change_df = pd.DataFrame(change_data).sort_values('change_pp', ascending=False)

fig4 = ns_fig()
bar_colors = [NS_ACCENT if row['archetype'] in ['Lead', 'Villain'] else NS_GRAYS[0] for _, row in change_df.iterrows()]
fig4.add_trace(go.Bar(
    x=change_df['archetype'], y=change_df['change_pp'],
    marker_color=bar_colors,
    text=change_df['change_pp'].apply(lambda x: f"{x:+.1f}pp"),
    textposition='outside', textfont=dict(color=NS_TEXT_SEC, family="JetBrains Mono"),
    customdata=np.column_stack([change_df['white_1970s'], change_df['white_2020s']]),
    hovertemplate='%{x}<br>1970s: %{customdata[0]:.1f}% White<br>2020s: %{customdata[1]:.1f}% White<br>Change: %{y:+.1f}pp<extra></extra>',
))
fig4.update_layout(
    title="Lead and Villain roles are diversifying slowest",
    yaxis_title="change in White % (pp)", height=400,
    margin=dict(l=40, r=20, t=40, b=80),
)
st.plotly_chart(fig4, use_container_width=True)

st.markdown(f"""
<div style="background:{NS_SURFACE}; border-left: 3px solid {NS_ACCENT}; padding: 12px 16px; border-radius: 4px;">
    <span style="color:{NS_TEXT_SEC};">Lead and Villain — the two roles with the most narrative power — have shed
    ~20–23pp of White share since the 1970s. Sidekick and Supporting have shed ~35–36pp over the same period.
    Love Interest falls in between at -33pp.</span>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# ── Ensemble effect ──
st.markdown("### Lead Ethnicity and Supporting Cast Composition")

lead_eth = df[df['archetype'] == 'Lead'][['movie_id', 'ethnicity']].rename(columns={'ethnicity': 'lead_ethnicity'})
supporting = df[df['archetype'] != 'Lead'].merge(lead_eth, on='movie_id', how='inner')
wl = supporting[supporting['lead_ethnicity'] == 'White']
nwl = supporting[supporting['lead_ethnicity'] != 'White']
wl_div = 100 * len(wl[wl['ethnicity'] != 'White']) / len(wl) if len(wl) > 0 else 0
nwl_div = 100 * len(nwl[nwl['ethnicity'] != 'White']) / len(nwl) if len(nwl) > 0 else 0

fig5 = ns_fig()
fig5.add_trace(go.Bar(
    x=['White lead', 'Non-White lead'],
    y=[wl_div, nwl_div],
    marker_color=[NS_GRAYS[0], NS_ACCENT],
    text=[f"{wl_div:.1f}%", f"{nwl_div:.1f}%"],
    textposition='outside', textfont=dict(color=NS_TEXT_SEC, family="JetBrains Mono"),
))
ratio_text = f"{nwl_div/wl_div:.1f}x" if wl_div > 0 else "significantly"
fig5.update_layout(
    title=f"Non-White lead correlates with {ratio_text} higher non-White supporting cast rate",
    yaxis_title="% non-White in supporting cast", height=350,
    margin=dict(l=40, r=20, t=40, b=80),
)
st.plotly_chart(fig5, use_container_width=True)

watermark()
