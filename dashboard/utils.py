"""Shared utilities for the night shift dashboard."""
import os
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')

# ── night shift brand colors ──
NS_BASE = '#1C1917'
NS_SURFACE = '#292524'
NS_BORDER = '#44403C'
NS_TEXT_DIM = '#78716C'
NS_TEXT_SEC = '#A8A29E'
NS_TEXT_PRI = '#E7E5E4'
NS_ACCENT = '#DC2626'
NS_SECONDARY = '#D97706'
NS_BASELINE = '#2563EB'
NS_POSITIVE = '#059669'

# Gray ramp for non-highlighted categories
NS_GRAYS = ['#78716C', '#57534E', '#44403C', '#3A3633']

# Ethnicity colors — accent for the finding, grays for the rest
# Default: all gray. Individual charts highlight with accent.
ETH_COLORS = {
    'White': '#57534E',
    'Black': '#DC2626',           # accent — most common "finding"
    'Hispanic/Latino': '#D97706', # secondary emphasis
    'Asian': '#2563EB',           # comparison
    'MENA': '#059669',
    'Indigenous': '#78716C',
    'Pacific Islander': '#44403C',
    'Unknown': '#3A3633',
}

# Alternate: all gray (for charts where we highlight one thing)
ETH_GRAY = {k: '#57534E' for k in ETH_COLORS}

ETH_ORDER = ['White', 'Black', 'Hispanic/Latino', 'Asian', 'MENA', 'Indigenous', 'Pacific Islander']

CENSUS = {
    '1970s': {'White': 83.5, 'Black': 11.1, 'Hispanic/Latino': 4.5, 'Asian': 0.7},
    '1980s': {'White': 79.6, 'Black': 11.7, 'Hispanic/Latino': 6.4, 'Asian': 1.5},
    '1990s': {'White': 75.1, 'Black': 12.1, 'Hispanic/Latino': 9.0, 'Asian': 2.8},
    '2000s': {'White': 69.1, 'Black': 12.3, 'Hispanic/Latino': 12.5, 'Asian': 3.6},
    '2010s': {'White': 63.7, 'Black': 12.2, 'Hispanic/Latino': 16.3, 'Asian': 4.8},
    '2020s': {'White': 57.8, 'Black': 12.1, 'Hispanic/Latino': 18.7, 'Asian': 5.9},
}

DECADES = ['1970s', '1980s', '1990s', '2000s', '2010s', '2020s']

# ── Plotly template matching night shift brand ──
NS_PLOTLY_TEMPLATE = go.layout.Template(
    layout=go.Layout(
        paper_bgcolor=NS_BASE,
        plot_bgcolor=NS_BASE,
        font=dict(family="DM Sans, Helvetica Neue, sans-serif", color=NS_TEXT_PRI, size=13),
        title=dict(font=dict(size=14, color=NS_TEXT_PRI)),
        legend=dict(
            orientation='h', yanchor='top', y=-0.15, xanchor='left', x=0,
            font=dict(color=NS_TEXT_SEC, size=11),
        ),
        xaxis=dict(
            gridcolor=NS_BORDER, zerolinecolor=NS_BORDER,
            tickfont=dict(color=NS_TEXT_DIM), title=dict(font=dict(color=NS_TEXT_SEC)),
        ),
        yaxis=dict(
            gridcolor=NS_BORDER, zerolinecolor=NS_BORDER,
            tickfont=dict(color=NS_TEXT_DIM), title=dict(font=dict(color=NS_TEXT_SEC)),
        ),
        hoverlabel=dict(bgcolor=NS_SURFACE, font=dict(color=NS_TEXT_PRI)),
    )
)


def ns_fig(**kwargs):
    """Create a plotly figure with night shift template applied."""
    fig = go.Figure(**kwargs)
    fig.update_layout(template=NS_PLOTLY_TEMPLATE)
    return fig


# ── Streamlit custom CSS for night shift brand ──
NS_CSS = f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=JetBrains+Mono:wght@400;500&display=swap');

    .stApp {{
        background-color: {NS_BASE};
        color: {NS_TEXT_PRI};
        font-family: 'DM Sans', 'Helvetica Neue', -apple-system, sans-serif;
    }}

    .stApp header {{
        background-color: {NS_BASE};
    }}

    h1, h2, h3 {{
        color: {NS_TEXT_PRI} !important;
        font-family: 'DM Sans', sans-serif !important;
    }}

    p, li, span, label {{
        color: {NS_TEXT_SEC};
    }}

    .stMetric label {{
        color: {NS_TEXT_DIM} !important;
    }}

    .stMetric [data-testid="stMetricValue"] {{
        color: {NS_TEXT_PRI} !important;
        font-family: 'JetBrains Mono', monospace !important;
    }}

    .stMetric [data-testid="stMetricDelta"] {{
        font-family: 'JetBrains Mono', monospace !important;
    }}

    [data-testid="stSidebar"] {{
        background-color: {NS_SURFACE};
    }}

    [data-testid="stSidebar"] * {{
        color: {NS_TEXT_SEC};
    }}

    .stDataFrame {{
        font-family: 'JetBrains Mono', monospace;
    }}

    div.stAlert > div {{
        background-color: {NS_SURFACE};
        border-color: {NS_BORDER};
        color: {NS_TEXT_SEC};
    }}

    .ns-watermark {{
        color: {NS_TEXT_DIM};
        font-size: 12px;
        text-align: center;
        padding: 20px 0;
        border-top: 1px solid {NS_BORDER};
        margin-top: 40px;
    }}

    .ns-accent {{
        color: {NS_ACCENT};
        font-weight: 700;
    }}
</style>
"""


def apply_brand():
    """Apply night shift brand CSS to the page."""
    st.markdown(NS_CSS, unsafe_allow_html=True)


def watermark():
    """Add night shift watermark to bottom of page."""
    st.markdown(
        '<div class="ns-watermark">night shift · nightshiftdata.substack.com</div>',
        unsafe_allow_html=True,
    )


# CPI-U annual averages (Bureau of Labor Statistics), base year 2024
CPI = {
    1970: 38.8, 1971: 40.5, 1972: 41.8, 1973: 44.4, 1974: 49.3, 1975: 53.8,
    1976: 56.9, 1977: 60.6, 1978: 65.2, 1979: 72.6, 1980: 82.4, 1981: 90.9,
    1982: 96.5, 1983: 99.6, 1984: 103.9, 1985: 107.6, 1986: 109.6, 1987: 113.6,
    1988: 118.3, 1989: 124.0, 1990: 130.7, 1991: 136.2, 1992: 140.3, 1993: 144.5,
    1994: 148.2, 1995: 152.4, 1996: 156.9, 1997: 160.5, 1998: 163.0, 1999: 166.6,
    2000: 172.2, 2001: 177.1, 2002: 179.9, 2003: 184.0, 2004: 188.9, 2005: 195.3,
    2006: 201.6, 2007: 207.3, 2008: 215.3, 2009: 214.5, 2010: 218.1, 2011: 224.9,
    2012: 229.6, 2013: 233.0, 2014: 236.7, 2015: 237.0, 2016: 240.0, 2017: 245.1,
    2018: 251.1, 2019: 255.7, 2020: 258.8, 2021: 271.0, 2022: 292.7, 2023: 304.7,
    2024: 313.0, 2025: 319.0,
}
CPI_BASE = CPI[2024]


def _adjust_inflation(df):
    """Add inflation-adjusted budget and revenue columns (2024 dollars)."""
    df['cpi'] = df['year'].map(CPI)
    df['budget_adj'] = df['budget'] * (CPI_BASE / df['cpi'])
    df['revenue_adj'] = df['revenue'] * (CPI_BASE / df['cpi'])
    df['roi'] = df.apply(lambda r: r['revenue'] / r['budget'] if r['budget'] > 0 else np.nan, axis=1)
    return df


@st.cache_data
def load_leads():
    df = pd.read_csv(f'{DATA_DIR}/leads.csv')
    df = df[df['ethnicity'] != 'Unknown']
    return _adjust_inflation(df)


@st.cache_data
def load_analysis():
    df = pd.read_csv(f'{DATA_DIR}/analysis.csv')
    df = df[df['ethnicity'] != 'Unknown']
    return _adjust_inflation(df)


@st.cache_data
def load_reliable():
    df = pd.read_csv(f'{DATA_DIR}/analysis_reliable.csv')
    df = df[df['ethnicity'] != 'Unknown']
    return _adjust_inflation(df)


@st.cache_data
def load_movies():
    return pd.read_csv(f'{DATA_DIR}/movies.csv')
