"""explore the data — search, filter, download"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from utils import *

apply_brand()
st.markdown("# Explore the Data")
st.markdown(f'<p style="color:{NS_TEXT_DIM};">Search any film, filter by decade/ethnicity/genre, or build your own chart.</p>', unsafe_allow_html=True)

leads = load_leads()
reliable = load_reliable()

tab1, tab2, tab3 = st.tabs(["Lead Roles", "Archetypes", "Build a Chart"])

with tab1:
    col1, col2, col3 = st.columns(3)
    with col1:
        search = st.text_input("Search film or actor", "", key="s1")
    with col2:
        eth_filter = st.multiselect("Ethnicity", ETH_ORDER, default=ETH_ORDER, key="e1")
    with col3:
        decade_filter = st.multiselect("Decade", DECADES, default=DECADES, key="d1")

    filtered = leads[(leads['ethnicity'].isin(eth_filter)) & (leads['decade'].isin(decade_filter))]
    if search:
        filtered = filtered[
            filtered['title'].str.contains(search, case=False, na=False) |
            filtered['actor_name'].str.contains(search, case=False, na=False)
        ]
    display_df = filtered[['title', 'year', 'actor_name', 'ethnicity', 'genres', 'budget', 'budget_adj', 'revenue', 'revenue_adj', 'vote_average']].sort_values('year', ascending=False).copy()
    display_df = display_df.rename(columns={'budget_adj': 'budget (2024$)', 'revenue_adj': 'revenue (2024$)'})
    st.dataframe(display_df, use_container_width=True, height=500)
    st.download_button("Download CSV", filtered.to_csv(index=False), "leads.csv", "text/csv")

with tab2:
    col1, col2 = st.columns(2)
    with col1:
        search2 = st.text_input("Search", "", key="s2")
        arch_filter = st.multiselect("Archetype", ['Lead', 'Villain', 'Love Interest', 'Sidekick', 'Supporting'],
                                     default=['Lead', 'Villain', 'Love Interest', 'Sidekick'], key="a2")
    with col2:
        eth_filter2 = st.multiselect("Ethnicity", ETH_ORDER, default=ETH_ORDER, key="e2")

    filtered2 = reliable[(reliable['archetype'].isin(arch_filter)) & (reliable['ethnicity'].isin(eth_filter2))]
    if search2:
        filtered2 = filtered2[
            filtered2['title'].str.contains(search2, case=False, na=False) |
            filtered2['actor_name'].str.contains(search2, case=False, na=False)
        ]
    st.dataframe(
        filtered2[['title', 'year', 'actor_name', 'ethnicity', 'archetype', 'character_name', 'billing_order']].sort_values(['year', 'title', 'billing_order'], ascending=[False, True, True]),
        use_container_width=True, height=500,
    )
    st.download_button("Download CSV", filtered2.to_csv(index=False), "archetypes.csv", "text/csv", key="dl2")

with tab3:
    st.markdown("#### Custom Chart Builder")
    col1, col2, col3 = st.columns(3)
    with col1:
        x_axis = st.selectbox("X Axis", ['year', 'budget', 'revenue', 'vote_average', 'vote_count', 'decade'])
    with col2:
        y_axis = st.selectbox("Y Axis", ['revenue', 'budget', 'vote_average', 'vote_count'], index=0)
    with col3:
        color_by = st.selectbox("Color By", ['ethnicity', 'decade', 'gender'])

    chart_data = leads.dropna(subset=[x_axis, y_axis])

    fig = ns_fig()
    if color_by == 'ethnicity':
        for eth in chart_data[color_by].unique():
            sub = chart_data[chart_data[color_by] == eth]
            fig.add_trace(go.Scatter(
                x=sub[x_axis], y=sub[y_axis], mode='markers',
                marker=dict(size=4, color=ETH_COLORS.get(eth, NS_GRAYS[0]), opacity=0.4),
                name=eth,
                text=sub['title'], hovertemplate='%{text}<br>%{x}<br>%{y}<extra></extra>',
            ))
    else:
        palette = px.colors.qualitative.Set2
        for i, val in enumerate(sorted(chart_data[color_by].dropna().unique(), key=str)):
            sub = chart_data[chart_data[color_by] == val]
            fig.add_trace(go.Scatter(
                x=sub[x_axis], y=sub[y_axis], mode='markers',
                marker=dict(size=4, opacity=0.4, color=palette[i % len(palette)]), name=str(val),
                text=sub['title'], hovertemplate='%{text}<br>%{x}<br>%{y}<extra></extra>',
            ))

    if x_axis in ['budget', 'revenue']:
        fig.update_xaxes(type='log')
    if y_axis in ['budget', 'revenue']:
        fig.update_yaxes(type='log')
    fig.update_layout(height=500, margin=dict(l=40, r=20, t=30, b=30))
    st.plotly_chart(fig, use_container_width=True)

watermark()
