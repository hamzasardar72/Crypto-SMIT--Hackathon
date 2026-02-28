import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import time
import os
import sys
import json
from datetime import datetime, timezone

# Custom imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analysis.analysis import (
    get_all_latest_data,
    get_top_gainers,
    get_average_coin_price,
    get_total_market_cap,
    get_most_volatile_coins,
    get_historical_data,
    get_multi_historical_data
)
from config.config import Config

# --------------------------------------------------------------------------------
# PAGE CONFIGURATION & THEME
# --------------------------------------------------------------------------------
st.set_page_config(
    page_title="CryptoPulse | Advanced Analytics",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Extract Theme Colors from Config
FONT = Config.GOOGLE_FONT

# --------------------------------------------------------------------------------
# THEME STATE MANAGEMENT
# --------------------------------------------------------------------------------
if 'theme_mode' not in st.session_state:
    st.session_state.theme_mode = "Dark Mode"

# Sidebar toggle for theme
with st.sidebar:
    st.markdown(f"<h2 style='color:#FCD535'>⚡ Control Center</h2>", unsafe_allow_html=True)
    with st.popover("⚙️ Dashboard Settings", use_container_width=True):
        st.write("Live UI Parameters")
        refresh_rate = st.select_slider("Telemetry Refresh (s)", options=[15, 30, 60, 120, 300], value=Config.DASHBOARD_DEFAULT_REFRESH_SEC)
        top_n = st.slider("Leaderboard Depth", 5, 20, Config.TOP_N_DEFAULT)
        st.markdown("---")
        theme_choice = st.radio("UI Environment", ["Dark Mode", "Light Mode"], index=0 if st.session_state.theme_mode == "Dark Mode" else 1)
        st.session_state.theme_mode = theme_choice
        
        auto_refresh = st.toggle("Real-Time Stream", value=True)
        fiat_toggle = st.toggle("Global USD Metrics", value=True)

    st.markdown("---")
    if st.button("🚀 Force Re-Sync", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

# Determine active theme colors
if st.session_state.theme_mode == "Dark Mode":
    THEME = Config.THEME_COLORS
    TEXT_COLOR = "#ffffff"
    SUBTEXT_COLOR = "rgba(255, 255, 255, 0.5)"
    NAV_BORDER = "rgba(255, 255, 255, 0.05)"
    CHART_TEMPLATE = "plotly_dark"
else:
    THEME = Config.LIGHT_THEME_COLORS
    TEXT_COLOR = THEME['text']
    SUBTEXT_COLOR = THEME['text_secondary']
    NAV_BORDER = "rgba(0,0,0,0.1)"
    CHART_TEMPLATE = "plotly_white"

# --------------------------------------------------------------------------------
# HACKATHON GRADE CSS (BINANCE/CAPCUT INSPIRED)
# --------------------------------------------------------------------------------
st.markdown(f"""
<link href="https://fonts.googleapis.com/css2?family={FONT}:wght@300;400;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
<style>
    /* Base Theme */
    .stApp {{
        background-color: {THEME['background']};
        color: {TEXT_COLOR};
        font-family: '{FONT}', sans-serif;
    }}
    
    /* Global Font Override */
    html, body, [class*="css"] {{
        font-family: '{FONT}', sans-serif;
    }}

    .block-container {{
        padding-top: 1.5rem;
        padding-bottom: 0rem;
        max-width: 100%;
    }}

    /* Custom Header Styling (Simple Binance) */
    .main-header {{
        border-bottom: 1px solid {NAV_BORDER};
        padding: 20px 0;
        margin-bottom: 30px;
    }}
    
    .header-title {{
        font-size: 1.8rem;
        font-weight: 700;
        margin: 0;
        color: {TEXT_COLOR};
        letter-spacing: -0.02em;
    }}

    /* Simplified KPI Card */
    .kpi-card {{
        background: {THEME['card_bg']};
        border: 1px solid rgba(255, 255, 255, 0.03);
        border-radius: 12px;
        padding: 24px;
        transition: border-color 0.2s;
        min-height: 120px;
        display: flex;
        flex-direction: column;
        justify-content: center;
    }}
    
    .kpi-card:hover {{
        border-color: {THEME['primary']};
    }}
    
    .kpi-label {{
        color: {SUBTEXT_COLOR};
        font-size: 0.85rem;
        font-weight: 500;
        letter-spacing: 0.02em;
        margin-bottom: 8px;
    }}
    
    .kpi-value {{
        font-size: 1.8rem;
        font-weight: 600;
        margin: 0;
        color: {TEXT_COLOR};
    }}
    
    .kpi-delta {{
        font-size: 0.9rem;
        font-weight: 600;
    }}

    /* Tab Styling */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 24px;
        background-color: transparent;
    }}

    .stTabs [data-baseweb="tab"] {{
        height: 50px;
        white-space: pre-wrap;
        background-color: transparent;
        border-radius: 10px 10px 0 0;
        color: rgba(255, 255, 255, 0.4);
        font-weight: 600;
        border: none;
        transition: all 0.2s;
    }}

    .stTabs [aria-selected="true"] {{
        color: {THEME['primary']} !important;
        border-bottom: 3px solid {THEME['primary']} !important;
    }}

    /* Binance Style Buttons */
    .stButton > button {{
        background: linear-gradient(135deg, {THEME['primary']} 0%, #eab308 100%) !important;
        color: #000000 !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 10px 24px !important;
        font-weight: 700 !important;
        text-transform: uppercase !important;
        letter-spacing: 0.5px !important;
        transition: all 0.3s ease !important;
        width: 100% !important;
        box-shadow: 0 4px 15px rgba(252, 213, 53, 0.2) !important;
    }}

    .stButton > button:hover {{
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(252, 213, 53, 0.4) !important;
        filter: brightness(1.1) !important;
    }}

    .stButton > button:active {{
        transform: translateY(0px) !important;
    }}

    /* Heading Refinement */
    h1, h2, h3, h4 {{
        color: {TEXT_COLOR} !important;
        font-weight: 700 !important;
        letter-spacing: -0.5px !important;
    }}

    h1 {{
        text-shadow: none;
    }}

    /* Search Bar Professionalism */
    .stTextInput > div > div > input {{
        background-color: rgba(255, 255, 255, 0.03) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        color: {THEME['primary']} !important;
        border-radius: 12px !important;
        padding: 12px 20px !important;
        font-weight: 500 !important;
    }}
    
    .stTextInput > div > div > input::placeholder {{
        color: {SUBTEXT_COLOR} !important;
    }}

    /* Dataframe Transparency */
    [data-testid="stDataFrame"] {{
        background: transparent !important;
    }}

    /* Scrollbar Styling */
    ::-webkit-scrollbar {{
        width: 6px;
        height: 6px;
    }}
    ::-webkit-scrollbar-track {{
        background: transparent;
    }}
    ::-webkit-scrollbar-thumb {{
        background: rgba(255, 255, 255, 0.1);
        border-radius: 10px;
    }}
    ::-webkit-scrollbar-thumb:hover {{
        background: {THEME['primary']}55;
    }}
</style>
""", unsafe_allow_html=True)

def format_currency(value):
    """Standardizes currency formatting for high-density data views."""
    if pd.isna(value) or value is None: return "$0.00"
    if value >= 1e9: return f"${value/1e9:.2f}B"
    if value >= 1e6: return f"${value/1e6:.2f}M"
    return f"${value:,.2f}"

def hex_to_rgba(hex_val, opacity):
    """Converts hex color codes to RGBA for cross-version Plotly compatibility."""
    hex_val = hex_val.lstrip('#')
    if len(hex_val) == 6:
        r, g, b = tuple(int(hex_val[i:i+2], 16) for i in (0, 2, 4))
        return f"rgba({r}, {g}, {b}, {opacity})"
    return hex_val

@st.dialog("Asset Intelligence Report", width="large")
def show_asset_popup(sym, name):
    """Renders a modal deep-dive report for a specific crypto asset."""
    st.markdown(f"### <i class='fa-solid fa-microchip'></i> {name} Intelligence ({sym.upper()})", unsafe_allow_html=True)
    
    with st.spinner("Decoding real-time telemetry..."):
        hist = get_historical_data(sym, hours=24)
        if not hist.empty:
            curr, prev = hist['current_price'].iloc[-1], hist['current_price'].iloc[0]
            change = ((curr/prev)-1)*100
            
            # Metrics Row
            c1, c2, c3 = st.columns(3)
            c1.metric("Current Price", format_currency(curr))
            c2.metric("24h Vector", f"{change:+.2f}%", delta_color="normal")
            c3.metric("Signal Class", "VOLATILE" if abs(change) > 5 else "STABLE")
            
            # Interactive Trend
            fig = px.area(hist, x='timestamp', y='current_price', template=CHART_TEMPLATE, color_discrete_sequence=[THEME['primary']])
            fig.update_traces(fillcolor=hex_to_rgba(THEME['primary'], 0.1), line_width=3)
            fig.update_layout(height=400, margin=dict(l=0,r=0,t=20,b=0), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", yaxis_title=None, xaxis_title=None)
            st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})
            
            st.markdown(f"""
            <div style='background:{'rgba(255,255,255,0.03)' if st.session_state.theme_mode == "Dark Mode" else 'rgba(0,0,0,0.03)'}; padding:15px; border-radius:10px; border:1px solid {NAV_BORDER}'>
                <p style='margin:0; font-size:0.85rem; opacity:0.7; color:{TEXT_COLOR}'>
                    <i class="fa-solid fa-circle-info"></i> Intelligent telemetry sourced from {Config.DATABASE_URI.split(':')[0] if ':' in Config.DATABASE_URI else 'local'} node.
                </p>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.warning("Insufficient telemetry data for this asset.")

# --------------------------------------------------------------------------------
# DATA MANAGEMENT
# --------------------------------------------------------------------------------
dashboard_logger = Config.get_logger("dashboard_pro")

@st.cache_data(ttl=Config.DASHBOARD_DEFAULT_REFRESH_SEC, show_spinner=False)
def get_dashboard_data(top_n):
    return (
        get_all_latest_data(),
        get_top_gainers(limit=top_n),
        get_most_volatile_coins(limit=top_n),
        get_total_market_cap(),
        get_average_coin_price()
    )

# --------------------------------------------------------------------------------
# SIDEBAR REMOVED (Handled in Theme Management)
# --------------------------------------------------------------------------------

# --------------------------------------------------------------------------------
# MAIN DASHBOARD LOGIC
# --------------------------------------------------------------------------------
all_latest, top_gainers, most_volatile, total_mcap, avg_price = get_dashboard_data(top_n)

# Header Section (Simplified)
st.markdown(f"""
<div class='main-header'>
    <h1 class='header-title'>Market Overview</h1>
</div>
""", unsafe_allow_html=True)

# --------------------------------------------------------------------------------
# GLOBAL SEARCH BAR (NEW POSITION)
# --------------------------------------------------------------------------------
search_q = st.text_input(
    "Asset Search",
    placeholder="🔎 Search by Name or Ticker (e.g. Bitcoin, ETH, SOL)...",
    label_visibility="collapsed",
    help="Filters all telemetry across the dashboard."
)

# Apply Global Filtering
if search_q:
    all_latest = all_latest[all_latest['symbol'].str.contains(search_q, case=False) | all_latest['name'].str.contains(search_q, case=False)]
    if all_latest.empty:
        st.warning(f"No assets matching '{search_q}' found in the current telemetry stream.")
        st.stop()

if all_latest.empty:
    st.markdown(f"""
    <div class='kpi-card' style='text-align:center; padding: 100px;'>
        <h2 style='color:{THEME['warning']}'>NO LIVE TELEMETRY DETECTED</h2>
        <p>The ETL pipeline is either initializing or offline. Please verify back-end logs.</p>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

# --------------------------------------------------------------------------------
# DYNAMIC KPI ROW WITH SPARKLYNES
# --------------------------------------------------------------------------------
k1, k2, k3, k4 = st.columns(4)

with k1:
    st.markdown(f"""
    <div class='kpi-card'>
        <div class='kpi-label'>Total Market Cap</div>
        <div class='kpi-value'>{format_currency(total_mcap)}</div>
    </div>
    """, unsafe_allow_html=True)

with k2:
    if not top_gainers.empty:
        g = top_gainers.iloc[0]
        st.markdown(f"""
        <div class='kpi-card'>
            <div class='kpi-label'>Top Gainer (24h)</div>
            <div class='kpi-value' style='color:{THEME['success']}'>{g['symbol'].upper()}</div>
            <div class='kpi-delta' style='color:{THEME['success']}'>+{g['price_change_24h']:.2f}%</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("<div class='kpi-card'><div class='kpi-label'>Top Gainer</div><div class='kpi-value'>--</div></div>", unsafe_allow_html=True)

with k3:
    if not most_volatile.empty:
        v = most_volatile.iloc[0]
        st.markdown(f"""
        <div class='kpi-card'>
            <div class='kpi-label'>Highest Volatility</div>
            <div class='kpi-value' style='color:{THEME['warning']}'>{v['symbol'].upper()}</div>
            <div class='kpi-delta' style='color:{THEME['warning']}'>V-Score: {v['volatility_score']:.2f}</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("<div class='kpi-card'><div class='kpi-label'>Volatility</div><div class='kpi-value'>--</div></div>", unsafe_allow_html=True)

with k4:
    st.markdown(f"""
    <div class='kpi-card'>
        <div class='kpi-label'>Average Market Price</div>
        <div class='kpi-value'>{format_currency(avg_price)}</div>
    </div>
    """, unsafe_allow_html=True)

# --------------------------------------------------------------------------------
# DASHBOARD TABS
# --------------------------------------------------------------------------------
st.write("")
tab_market, tab_analysis, tab_config = st.tabs(["📊 Market Explorer", "🔍 Deep Analysis", "⚙️ Internal Nodes"])

with tab_market:
    market_df = all_latest.copy()

    c_table, c_treemap = st.columns([6, 4])
    
    with c_table:
        st.markdown("#### Real-Time Order Book Proxy")
        fmt_market = market_df[['symbol', 'name', 'current_price', 'price_change_24h', 'market_cap', 'total_volume']].copy()
        fmt_market.columns = ['Ticker', 'Asset Name', 'Price', '24h Change', 'Market Cap', 'Volume']
        
        selection = st.dataframe(
            fmt_market,
            use_container_width=True,
            hide_index=True,
            height=450,
            on_select="rerun",
            selection_mode="single-row"
        )
        
        if selection and selection.selection.rows:
            row_idx = selection.selection.rows[0]
            sel_sym = fmt_market.iloc[row_idx]['Ticker'].lower()
            sel_name = fmt_market.iloc[row_idx]['Asset Name']
            
            # Use the new Pop-up (Dialog)
            show_asset_popup(sel_sym, sel_name)

    with c_treemap:
        st.markdown("#### Sector Composition")
        if not market_df.empty:
            custom_colors = [[0, THEME['danger']], [0.4, THEME['card_bg']], [0.6, THEME['card_bg']], [1, THEME['success']]]
            fig_tree = px.treemap(
                market_df, path=[px.Constant("Market"), 'symbol'], values='market_cap',
                color='price_change_24h', color_continuous_scale=custom_colors,
                color_continuous_midpoint=0
            )
            fig_tree.update_layout(margin=dict(t=0, l=0, r=0, b=0), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
            fig_tree.update_traces(textinfo="label+text", texttemplate="<b>%{label}</b><br>%{color:.2f}%")
            st.plotly_chart(fig_tree, use_container_width=True, config={'displayModeBar': False})

with tab_analysis:
    st.markdown("#### Advanced Volatility & Scaling Analysis")
    
    col_l, col_r = st.columns([7, 3])
    
    with col_l:
        # Multi-coin comparison
        compare_coins = st.multiselect("Select Assets for Comparison", options=all_latest['symbol'].unique(), default=all_latest['symbol'].tolist()[:3])
        if compare_coins:
            hist_data = get_multi_historical_data(compare_coins, hours=24)
            if not hist_data.empty:
                # Normalization for comparative view
                hist_data['norm_price'] = hist_data.groupby('symbol')['current_price'].transform(lambda x: (x / x.iloc[0] - 1) * 100)
                
                fig_comp = px.line(
                    hist_data, x='timestamp', y='norm_price', color='symbol',
                    template=CHART_TEMPLATE, color_discrete_sequence=[THEME['primary'], THEME['secondary'], THEME['success'], THEME['warning']]
                )
                fig_comp.update_layout(
                    height=450, margin=dict(l=0, r=0, t=20, b=0),
                    xaxis_title=None, yaxis_title="Relative Change (%)",
                    hovermode="x unified", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                    legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5)
                )
                st.plotly_chart(fig_comp, use_container_width=True, config={'displayModeBar': False})
            else:
                st.info("Accumulating historical telemetry for multi-asset view...")

    with col_r:
        st.markdown("#### Volatility Ranking")
        if not most_volatile.empty:
            fig_vol = px.bar(
                most_volatile, x='volatility_score', y='symbol', orientation='h',
                color='volatility_score', color_continuous_scale=[[0, THEME['card_bg']], [1, THEME['warning']]]
            )
            fig_vol.update_layout(
                height=450, margin=dict(l=0, r=0, t=10, b=0),
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                showlegend=False, coloraxis_showscale=False,
                xaxis_title="Score", yaxis_title=None
            )
            st.plotly_chart(fig_vol, use_container_width=True, config={'displayModeBar': False})

with tab_config:
    st.markdown("#### ETL Pipeline Status")
    c1, c2 = st.columns(2)
    with c1:
        st.info(f"📍 Database Node: {Config.DATABASE_URI.split('/')[-1]}")
        st.success(f"🟢 Extraction Frequency: {Config.ETL_INTERVAL_MINUTES} minutes")
    with c2:
        st.warning(f"🕒 Last Sync: {datetime.now().strftime('%H:%M:%S')}")
        st.markdown(f"API Endpoint: `{Config.API_URL}`")

# --------------------------------------------------------------------------------
# REFRESH LOGIC
# --------------------------------------------------------------------------------
if auto_refresh:
    time.sleep(refresh_rate)
    st.rerun()
