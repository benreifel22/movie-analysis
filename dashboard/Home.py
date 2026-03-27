"""
night shift — Hollywood Representation Analysis
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from utils import *

st.set_page_config(
    page_title="night shift — Hollywood Representation",
    page_icon="🎬",
    layout="centered",
    initial_sidebar_state="expanded",
)
apply_brand()

# ── Load data ──
leads = load_leads()
reliable = load_reliable()

# ── Sidebar ──
with st.sidebar:
    st.markdown(f"### night shift")
    st.caption("Hollywood Representation Analysis")
    st.markdown("---")
    st.caption(f"{leads['movie_id'].nunique():,} films · {len(leads):,} lead roles · {len(reliable):,} classified roles")

GENDER_MAP = {1: 'Female', 2: 'Male'}

# ═══════════════════════════════════════
# HERO
# ═══════════════════════════════════════
st.markdown("# The Dataset")
st.markdown(f"""
<p style="color:{NS_TEXT_SEC}; font-size: 16px; line-height: 1.6;">
I pulled the <strong style="color:{NS_TEXT_PRI};">top ~100 films by vote count</strong> from each year on TMDb, 1970–2024.
That gave me <strong style="color:{NS_TEXT_PRI};">5,503 English-language films</strong> — filtered by the most-rated on TMDb.
For each film, I classified the top 5 billed actors by <strong style="color:{NS_TEXT_PRI};">ethnicity</strong> and
<strong style="color:{NS_TEXT_PRI};">character archetype</strong> (Lead, Villain, Love Interest, Sidekick, Supporting).
</p>
""", unsafe_allow_html=True)

st.markdown("---")

# ═══════════════════════════════════════
# KEY METRICS
# ═══════════════════════════════════════
col1, col2, col3, col4, col5 = st.columns(5)
with col1:
    st.metric("Films", f"{leads['movie_id'].nunique():,}")
with col2:
    st.metric("Years", "1970–2024")
with col3:
    st.metric("Lead Roles", f"{len(leads):,}")
with col4:
    st.metric("Archetypes Classified", f"{len(reliable):,}")
with col5:
    st.metric("Unique Actors", f"{leads['actor_id'].nunique():,}")

st.markdown("---")

# ═══════════════════════════════════════
# FILMS BY DECADE
# ═══════════════════════════════════════
st.markdown("### Films by Decade")
st.caption("~100 most-voted films per year from TMDb, filtered to English language.")

decade_counts = leads.groupby('decade')['movie_id'].nunique().reset_index()
decade_counts.columns = ['decade', 'films']

# Also get archetype coverage
arch_counts = reliable.groupby('decade')['movie_id'].nunique().reset_index()
arch_counts.columns = ['decade', 'arch_films']
decade_counts = decade_counts.merge(arch_counts, on='decade', how='left').fillna(0)

fig = ns_fig()
fig.add_trace(go.Bar(
    x=decade_counts['decade'], y=decade_counts['films'],
    name='Total films',
    marker_color=NS_GRAYS[0],
    text=decade_counts['films'],
    textposition='outside', textfont=dict(color=NS_TEXT_DIM, family="JetBrains Mono"),
))
fig.add_trace(go.Bar(
    x=decade_counts['decade'], y=decade_counts['arch_films'],
    name='With verified archetypes',
    marker_color=NS_ACCENT,
    text=decade_counts['arch_films'].astype(int),
    textposition='outside', textfont=dict(color=NS_TEXT_DIM, family="JetBrains Mono"),
))
fig.update_layout(
    barmode='group',
    yaxis=dict(title="Number of films", range=[0, 1150]),
    height=380,
    margin=dict(l=40, r=20, t=40, b=80),
)
st.plotly_chart(fig, use_container_width=True)

st.markdown(f"""
<div style="background:{NS_SURFACE}; border-left: 3px solid {NS_ACCENT}; padding: 12px 16px; border-radius: 4px;">
    <span style="color:{NS_TEXT_SEC};">The <span style="color:{NS_ACCENT}; font-weight:600;">red bars</span> represent the ~100 most popular films per decade
    where I manually verified every archetype classification. The gray bars are the full dataset where lead ethnicity is classified but archetypes use the full dataset.</span>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# ═══════════════════════════════════════
# ARCHETYPE DEFINITIONS
# ═══════════════════════════════════════
st.markdown("### The Five Archetypes")
st.caption("Every top-5-billed actor in the verified subset is classified into one of these roles.")

arch_defs = {
    'Lead': ('The protagonist. The character the story is about.', NS_TEXT_PRI),
    'Villain': ('The antagonist. Opposes or threatens the lead.', NS_ACCENT),
    'Love Interest': ('Exists primarily in romantic relation to the lead.', NS_SECONDARY),
    'Sidekick': ('The lead\'s ally. Important but subordinate to the lead.', NS_BASELINE),
    'Supporting': ('Named characters who serve the plot but aren\'t central.', NS_GRAYS[0]),
}

cols = st.columns(5)
for i, (arch, (desc, color)) in enumerate(arch_defs.items()):
    arch_count = len(reliable[reliable['archetype'] == arch])
    with cols[i]:
        st.markdown(f"""
        <div style="background:{NS_SURFACE}; border-top: 3px solid {color}; padding: 14px; border-radius: 4px; min-height: 140px;">
            <span style="color:{NS_TEXT_PRI}; font-weight:700; font-size: 15px;">{arch}</span><br>
            <span style="color:{NS_TEXT_DIM}; font-size: 13px;">{desc}</span><br><br>
            <span style="color:{color}; font-family: 'JetBrains Mono'; font-size: 20px; font-weight: 700;">{arch_count:,}</span>
            <span style="color:{NS_TEXT_DIM}; font-size: 12px;"> roles</span>
        </div>
        """, unsafe_allow_html=True)

st.markdown("---")

# ═══════════════════════════════════════
# GENRE BREAKDOWN
# ═══════════════════════════════════════
st.markdown("### Genre Distribution")
st.caption("Films can belong to multiple genres. Percentages show how often each genre appears across all lead roles in the dataset.")

genres_flat = leads['genres'].str.split('|', expand=True).stack().reset_index(drop=True)
genre_counts = genres_flat.value_counts().head(12).reset_index()
genre_counts.columns = ['genre', 'count']
total_roles = genre_counts['count'].sum()
genre_counts['pct'] = 100 * genre_counts['count'] / total_roles

fig2 = ns_fig()
fig2.add_trace(go.Bar(
    x=genre_counts['pct'], y=genre_counts['genre'], orientation='h',
    marker_color=[NS_ACCENT if i == 0 else NS_GRAYS[0] for i in range(len(genre_counts))],
    text=genre_counts['pct'].apply(lambda x: f"{x:.1f}%"),
    textposition='outside', textfont=dict(color=NS_TEXT_DIM, family="JetBrains Mono"),
    customdata=genre_counts['count'],
    hovertemplate='%{y}<br>%{x:.1f}% of roles<br>%{customdata:,} films<extra></extra>',
))
fig2.update_layout(
    yaxis=dict(autorange='reversed'),
    xaxis_title="% of lead roles", height=400,
    margin=dict(l=40, r=60, t=20, b=40),
)
st.plotly_chart(fig2, use_container_width=True)

st.markdown("---")

# ═══════════════════════════════════════
# EXPLORE BY DECADE — movie examples
# ═══════════════════════════════════════
st.markdown("### Browse the Data by Decade")
st.caption("Select a decade to see the most popular films and their full cast breakdown.")

selected_decade = st.selectbox("Select a decade", DECADES, index=len(DECADES)-1)

dec_reliable = reliable[reliable['decade'] == selected_decade]
dec_leads = leads[leads['decade'] == selected_decade]

# Get top movies by vote count for this decade
top_movie_ids = (
    dec_reliable.groupby('movie_id')
    .first()
    .sort_values('vote_count', ascending=False)
    .head(12)
    .index
)

# Summary stats for this decade
dec_total = dec_leads['movie_id'].nunique()
dec_nw = len(dec_leads[dec_leads['ethnicity'] != 'White'])
dec_nw_pct = 100 * dec_nw / len(dec_leads) if len(dec_leads) > 0 else 0
dec_female = len(dec_leads[dec_leads['gender'] == 1])
dec_female_pct = 100 * dec_female / len(dec_leads) if len(dec_leads) > 0 else 0

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric(f"Films ({selected_decade})", f"{dec_total:,}")
with col2:
    st.metric("Lead Roles", f"{len(dec_leads):,}")
with col3:
    st.metric("Non-White Leads", f"{dec_nw_pct:.1f}%")
with col4:
    st.metric("Female Leads", f"{dec_female_pct:.1f}%")

st.markdown("")

# Archetype labels — all dimmed so they don't compete with ethnicity dots
ARCH_COLORS = {
    'Lead': NS_TEXT_SEC,
    'Villain': NS_TEXT_SEC,
    'Love Interest': NS_TEXT_SEC,
    'Sidekick': NS_TEXT_SEC,
    'Supporting': NS_TEXT_DIM,
}

# Show movies in a grid
for row_start in range(0, len(top_movie_ids), 3):
    cols = st.columns(3)
    for j, col in enumerate(cols):
        idx = row_start + j
        if idx >= len(top_movie_ids):
            break
        mid = top_movie_ids[idx]
        movie = dec_reliable[dec_reliable['movie_id'] == mid].sort_values('billing_order')
        if len(movie) == 0:
            continue
        info = movie.iloc[0]
        title = info['title']
        year = int(info['year'])
        genres = info['genres']
        vote_ct = int(info['vote_count'])

        with col:
            # Movie header
            st.markdown(f"""
            <div style="background:{NS_SURFACE}; border-radius: 6px; padding: 14px; margin-bottom: 8px;">
                <div style="color:{NS_TEXT_PRI}; font-weight:700; font-size: 14px; margin-bottom: 2px;">{title} <span style="color:{NS_TEXT_DIM}; font-weight:400;">({year})</span></div>
                <div style="color:{NS_TEXT_DIM}; font-size: 11px; margin-bottom: 10px;">{genres} · {vote_ct:,} votes</div>
            """, unsafe_allow_html=True)

            # Cast list
            cast_html = ""
            for _, row in movie.iterrows():
                eth_color = ETH_COLORS.get(row['ethnicity'], NS_GRAYS[0])
                arch_color = ARCH_COLORS.get(row['archetype'], NS_GRAYS[0])
                cast_html += f"""
                <div style="display: flex; justify-content: space-between; align-items: center; padding: 3px 0; border-bottom: 1px solid {NS_BORDER}33;">
                    <div>
                        <span style="color:{NS_TEXT_SEC}; font-size: 12px;">{row['actor_name']}</span>
                        <span style="color:{eth_color}; font-size: 10px; margin-left: 4px;">●</span>
                    </div>
                    <span style="color:{arch_color}; font-size: 11px; font-family: 'JetBrains Mono';">{row['archetype']}</span>
                </div>
                """

            st.markdown(cast_html + "</div>", unsafe_allow_html=True)

st.markdown("")

# Legend for the dots
st.markdown(f"""
<div style="display: flex; gap: 16px; justify-content: center; padding: 8px 0;">
    <span style="color:{NS_TEXT_DIM}; font-size: 11px;">Ethnicity key:</span>
    <span style="color:{ETH_COLORS['White']}; font-size: 11px;">● White</span>
    <span style="color:{ETH_COLORS['Black']}; font-size: 11px;">● Black</span>
    <span style="color:{ETH_COLORS['Hispanic/Latino']}; font-size: 11px;">● Hispanic/Latino</span>
    <span style="color:{ETH_COLORS['Asian']}; font-size: 11px;">● Asian</span>
    <span style="color:{ETH_COLORS['MENA']}; font-size: 11px;">● MENA</span>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# ═══════════════════════════════════════
# NAVIGATION
# ═══════════════════════════════════════
st.markdown("### The Analysis")
st.markdown(f'<p style="color:{NS_TEXT_SEC};">Now that you know the data, explore the findings:</p>', unsafe_allow_html=True)

col1, col2 = st.columns(2)
with col1:
    st.markdown(f"""
    <div style="background:{NS_SURFACE}; border-left: 3px solid {NS_ACCENT}; padding: 14px; border-radius: 4px; margin-bottom: 10px;">
        <span style="color:{NS_TEXT_PRI}; font-weight:700;">Ethnicity</span><br>
        <span style="color:{NS_TEXT_DIM}; font-size: 13px;">Representation over time, census comparison, and financial correlation</span>
    </div>
    """, unsafe_allow_html=True)
    st.markdown(f"""
    <div style="background:{NS_SURFACE}; border-left: 3px solid {NS_ACCENT}; padding: 14px; border-radius: 4px; margin-bottom: 10px;">
        <span style="color:{NS_TEXT_PRI}; font-weight:700;">Archetypes</span><br>
        <span style="color:{NS_TEXT_DIM}; font-size: 13px;">Role distribution by ethnicity across verified films</span>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div style="background:{NS_SURFACE}; border-left: 3px solid {NS_ACCENT}; padding: 14px; border-radius: 4px; margin-bottom: 10px;">
        <span style="color:{NS_TEXT_PRI}; font-weight:700;">Gender</span><br>
        <span style="color:{NS_TEXT_DIM}; font-size: 13px;">Gender representation, budget allocation, and financial performance</span>
    </div>
    """, unsafe_allow_html=True)
    st.markdown(f"""
    <div style="background:{NS_SURFACE}; border-left: 3px solid {NS_ACCENT}; padding: 14px; border-radius: 4px; margin-bottom: 10px;">
        <span style="color:{NS_TEXT_PRI}; font-weight:700;">Explore Data</span><br>
        <span style="color:{NS_TEXT_DIM}; font-size: 13px;">Search, filter, and build custom charts</span>
    </div>
    """, unsafe_allow_html=True)

watermark()
