import os
from datetime import datetime, timedelta
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================
st.set_page_config(
    page_title="SafeWatch Defense Framework",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# 2. PROFESSIONAL FRONT-END CSS STYLING
# ==========================================
st.markdown("""
<style>
    /* Global Reset & Theme */
    html, body, [data-testid="stAppViewContainer"] {
        background-color: #0b0e14 !important;
        color: #e2e8f0 !important;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif !important;
    }

    /* Layout Spacing Reset */
    .block-container {
        padding-top: 1.25rem !important;
        padding-bottom: 2rem !important;
        padding-left: 2rem !important;
        padding-right: 2rem !important;
        max-width: 100% !important;
    }

    /* Header Section Alignment */
    .main-header {
        margin-bottom: 1rem;
    }
    .main-header h1 {
        font-size: 1.75rem !important;
        font-weight: 700 !important;
        color: #f8fafc !important;
        margin: 0 0 0.25rem 0 !important;
        letter-spacing: -0.02em !important;
    }
    .main-header p {
        font-size: 0.875rem !important;
        color: #94a3b8 !important;
        margin: 0 !important;
    }

    /* Metric Card Alignment */
    div[data-testid="stMetric"] {
        background-color: #121721 !important;
        border: 1px solid #1e293b !important;
        border-radius: 6px !important;
        padding: 0.875rem 1rem !important;
    }
    div[data-testid="stMetricValue"] {
        font-size: 1.5rem !important;
        font-weight: 600 !important;
        color: #f8fafc !important;
        line-height: 1.2 !important;
        margin-top: 0.25rem !important;
    }
    div[data-testid="stMetricLabel"] {
        font-size: 0.75rem !important;
        font-weight: 500 !important;
        color: #64748b !important;
        text-transform: uppercase !important;
        letter-spacing: 0.05em !important;
    }

    /* Dynamic Status Banners */
    .status-banner {
        padding: 0.75rem 1rem;
        border-radius: 6px;
        font-size: 0.875rem;
        font-weight: 500;
        margin-bottom: 1.25rem;
        border-left: 3px solid;
    }
    .banner-active {
        background-color: rgba(16, 185, 129, 0.08);
        border-color: #10b981;
        color: #34d399;
    }
    .banner-critical {
        background-color: rgba(225, 29, 72, 0.08);
        border-color: #e11d48;
        color: #fda4af;
    }
    .banner-standby {
        background-color: rgba(100, 116, 139, 0.08);
        border-color: #64748b;
        color: #94a3b8;
    }

    /* Sidebar Pixel Precision */
    section[data-testid="stSidebar"] {
        background-color: #0e121a !important;
        border-right: 1px solid #1e293b !important;
    }
    section[data-testid="stSidebar"] > div:first-child {
        padding: 1.5rem 1rem !important;
    }
    .sidebar-label {
        font-size: 0.75rem;
        font-weight: 600;
        color: #64748b;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 0.5rem;
    }
    .sidebar-hr {
        height: 1px;
        background-color: #1e293b;
        border: none;
        margin: 1.25rem 0;
    }

    /* Tab Custom Styling */
    button[data-baseweb="tab"] {
        font-size: 0.875rem !important;
        font-weight: 500 !important;
        color: #94a3b8 !important;
        padding: 0.5rem 1rem !important;
    }
    button[aria-selected="true"] {
        color: #38bdf8 !important;
        border-bottom-color: #38bdf8 !important;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# 3. BACKEND DATA ENGINE
# ==========================================
@st.cache_data
def load_backend_timeseries():
    csv_path = "timeseries_test.csv"
    xlsx_path = "SafeWatch_Results.xlsx"

    if os.path.exists(csv_path):
        raw = pd.read_csv(csv_path)
    elif os.path.exists(xlsx_path):
        raw = pd.read_excel(xlsx_path, sheet_name="TimeSeries")
    else:
        return None

    df = pd.DataFrame({
        "seconds_elapsed": pd.to_numeric(raw["Timestamp (s)"], errors="coerce"),
        "session": raw["Session"].astype(str),
        "app": raw["App"].astype(str),
        "x": pd.to_numeric(raw["mag_x (µT)"], errors="coerce"),
        "y": pd.to_numeric(raw["mag_y (µT)"], errors="coerce"),
        "z": pd.to_numeric(raw["mag_z (µT)"], errors="coerce"),
        "label_off": pd.to_numeric(raw["Label – defense OFF"], errors="coerce").fillna(0).astype(int),
        "label_on": pd.to_numeric(raw["Label – defense ON"], errors="coerce").fillna(0).astype(int),
    }).dropna(subset=["seconds_elapsed", "x", "y", "z"]).reset_index(drop=True)

    base_time = datetime.now() - timedelta(seconds=float(df["seconds_elapsed"].max()))
    df["time"] = [
        (base_time + timedelta(seconds=float(s))).strftime("%H:%M:%S.%f")[:-3]
        for s in df["seconds_elapsed"]
    ]
    return df

full_df = load_backend_timeseries()

if full_df is None or full_df.empty:
    st.error("Backend dataset not found. Add `SafeWatch_Results.xlsx` or `timeseries_test.csv` to the repository.")
    st.stop()

# ==========================================
# 4. SIDEBAR CONTROLS (NO UPLOADER)
# ==========================================
with st.sidebar:
    st.markdown('<div class="sidebar-label">System State</div>', unsafe_allow_html=True)
    monitoring_status = st.toggle("System Monitoring", value=True)

    st.markdown('<div class="sidebar-hr"></div>', unsafe_allow_html=True)

    st.markdown('<div class="sidebar-label">Defense Mode</div>', unsafe_allow_html=True)
    defense_mode = st.radio("Defense State", ["Defense OFF", "Defense ON"], label_visibility="collapsed")

    st.markdown('<div class="sidebar-hr"></div>', unsafe_allow_html=True)

    st.markdown('<div class="sidebar-label">Session Stream</div>', unsafe_allow_html=True)
    selected_app = st.selectbox("App", sorted(full_df["app"].unique()))
    app_sessions = sorted(full_df[full_df["app"] == selected_app]["session"].unique())
    selected_session = st.selectbox("Session", app_sessions)

    st.markdown('<div class="sidebar-hr"></div>', unsafe_allow_html=True)

    st.markdown('<div class="sidebar-label">Threat Sensitivity</div>', unsafe_allow_html=True)
    alert_threshold = st.slider("Anomaly Magnitude Cutoff (uT)", 20.0, 120.0, 55.0, step=1.0)

# ==========================================
# 5. DATA PROCESSING
# ==========================================
df = full_df[full_df["session"] == selected_session].copy().reset_index(drop=True)
df["magnitude"] = np.sqrt(df["x"] ** 2 + df["y"] ** 2 + df["z"] ** 2)
active_label_col = "label_off" if defense_mode == "Defense OFF" else "label_on"
df["alert_flag"] = ((df["magnitude"] > alert_threshold) | (df[active_label_col] == 1)).astype(int)

# ==========================================
# 6. DASHBOARD HEADER & KPI METRICS
# ==========================================
st.markdown("""
<div class="main-header">
    <h1>SafeWatch Defense Framework</h1>
    <p>Real-Time Smartwatch EM Signal Intelligence Suite</p>
</div>
""", unsafe_allow_html=True)

latest_sample = df.iloc[-1]
total_alerts = int(df["alert_flag"].sum()) if monitoring_status else 0
max_mag = float(df["magnitude"].max())

m1, m2, m3, m4 = st.columns(4)
with m1:
    st.metric("Monitoring State", "ACTIVE" if monitoring_status else "STANDBY")
with m2:
    st.metric("Current Magnitude", f"{latest_sample['magnitude']:.2f} uT")
with m3:
    st.metric("Peak Magnitude", f"{max_mag:.2f} uT")
with m4:
    st.metric("Anomaly Count", f"{total_alerts}")

st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

# ==========================================
# 7. DYNAMIC STATUS BANNER
# ==========================================
if not monitoring_status:
    st.markdown(
        '<div class="status-banner banner-standby">SYSTEM MONITORING PAUSED — Automated threat evaluation is disarmed.</div>',
        unsafe_allow_html=True
    )
elif latest_sample["alert_flag"] == 1:
    st.markdown(
        f'<div class="status-banner banner-critical">CRITICAL THREAT ALERT — {selected_session} ({defense_mode}) flagged at {latest_sample["magnitude"]:.2f} uT (cutoff: {alert_threshold:.1f} uT).</div>',
        unsafe_allow_html=True
    )
else:
    st.markdown(
        f'<div class="status-banner banner-active">SYSTEM SECURE — {selected_session} ({defense_mode}) operating within baseline parameters.</div>',
        unsafe_allow_html=True
    )

# ==========================================
# 8. 2D SIGNAL TRAJECTORY VIEW
# ==========================================
col_main, col_panel = st.columns([2.6, 1.0])

with col_main:
    axis_options = ["x", "y", "z", "magnitude", "seconds_elapsed"]
    ax_c1, ax_c2 = st.columns(2)
    with ax_c1:
        x_sel = st.selectbox("X-Axis Component", axis_options, index=0)
    with ax_c2:
        y_sel = st.selectbox("Y-Axis Component", axis_options, index=1)

    fig_2d = go.Figure()
    fig_2d.add_trace(go.Scatter(
        x=df[x_sel],
        y=df[y_sel],
        mode="markers+lines",
        name="Signal Path",
        marker=dict(size=4, color="#8C532B", opacity=0.9),
        line=dict(color="#6E3E1C", width=1)
    ))

    if monitoring_status:
        anomalies = df[df["alert_flag"] == 1]
        if not anomalies.empty:
            fig_2d.add_trace(go.Scatter(
                x=anomalies[x_sel],
                y=anomalies[y_sel],
                mode="markers",
                name="Anomaly Spike",
                marker=dict(size=7, color="#E11D48", symbol="x")
            ))

    fig_2d.update_layout(
        title=dict(text="2D Signal Trajectory Plot", font=dict(size=15, color="#f8fafc", family="Inter, sans-serif")),
        xaxis_title=dict(text=f"{x_sel.upper()} Axis Magnitude", font=dict(size=12, color="#94a3b8")),
        yaxis_title=dict(text=f"{y_sel.upper()} Axis Magnitude", font=dict(size=12, color="#94a3b8")),
        height=440,
        paper_bgcolor="#121721",
        plot_bgcolor="#121721",
        margin=dict(l=40, r=20, t=40, b=40),
        xaxis=dict(showgrid=True, gridcolor="#1e293b", zeroline=False, tickfont=dict(color="#64748b", size=11)),
        yaxis=dict(showgrid=True, gridcolor="#1e293b", zeroline=False, tickfont=dict(color="#64748b", size=11)),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(color="#94a3b8", size=11))
    )
    st.plotly_chart(fig_2d, use_container_width=True)

with col_panel:
    st.markdown("<p style='font-size: 0.875rem; font-weight: 600; color: #f8fafc; margin-bottom: 0.5rem;'>Intensity Gauge</p>", unsafe_allow_html=True)

    gauge_fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=float(latest_sample["magnitude"]),
        domain={"x": [0, 1], "y": [0, 1]},
        number={"font": {"size": 24, "color": "#f8fafc"}},
        gauge={
            "axis": {"range": [0, max(100.0, max_mag)], "tickcolor": "#64748b", "tickfont": {"size": 10}},
            "bar": {"color": "#e11d48" if (latest_sample["alert_flag"] == 1 and monitoring_status) else "#38bdf8"},
            "bgcolor": "#0b0e14",
            "borderwidth": 1,
            "bordercolor": "#1e293b",
            "steps": [
                {"range": [0, alert_threshold], "color": "rgba(16, 185, 129, 0.1)"},
                {"range": [alert_threshold, max(100.0, max_mag)], "color": "rgba(225, 29, 72, 0.1)"}
            ]
        }
    ))
    gauge_fig.update_layout(height=240, paper_bgcolor="#121721", margin=dict(l=15, r=15, t=15, b=15))
    st.plotly_chart(gauge_fig, use_container_width=True)

# ==========================================
# 9. INCIDENT LOGS TABLE
# ==========================================
st.markdown("<hr style='border-color: #1e293b; margin: 1.5rem 0;'>", unsafe_allow_html=True)
st.markdown("<p style='font-size: 1rem; font-weight: 600; color: #f8fafc; margin-bottom: 0.75rem;'>Incident & Anomaly Log</p>", unsafe_allow_html=True)

alert_table = df[df["alert_flag"] == 1] if monitoring_status else pd.DataFrame()

if not alert_table.empty:
    st.dataframe(
        alert_table[["time", "seconds_elapsed", "x", "y", "z", "magnitude"]].style.format({
            "seconds_elapsed": "{:.3f}", "x": "{:.2f}", "y": "{:.2f}", "z": "{:.2f}", "magnitude": "{:.2f}"
        }),
        use_container_width=True,
        height=180
    )

    csv_bytes = alert_table.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Export Incident Log (CSV)",
        data=csv_bytes,
        file_name=f"safewatch_log_{selected_session}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        mime="text/csv"
    )
else:
    st.info("No anomaly events registered under active parameters.")
# sync
