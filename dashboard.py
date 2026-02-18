import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

st.set_page_config(page_title="UrbanFlow | AI Command Center", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
    <style>
    .main { background-color: #0e1117; }
    div[data-testid="stMetricValue"] { color: #00ffcc; font-size: 36px; }
    div[data-testid="stMetricLabel"] { color: #9ca3af; }
    .stApp { background: linear-gradient(to bottom, #0f172a, #000000); }
    </style>
    """, unsafe_allow_html=True)

def get_data():
    conn = sqlite3.connect('traffic_management.db')
    # Fetching core traffic data
    df = pd.read_sql_query("SELECT * FROM traffic_logs ORDER BY timestamp DESC", conn)
    conn.close()
    if not df.empty:
        df['timestamp'] = pd.to_datetime(df['timestamp'])
    return df

st.title("🏙️ UrbanFlow  | Traffic Management System")
st.markdown("---")

df = get_data()

if not df.empty:
    # --- ROW 1: REAL-TIME KPIs ---
    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    with kpi1:
        st.metric("TOTAL VEHICLES", len(df), delta=f"+{len(df[df['timestamp'] > (datetime.now() - pd.Timedelta(minutes=5))])} (5m)")
    with kpi2:
        l1_vol = len(df[df['lane_id'] == 'Lane 1'])
        st.metric("LANE 1 VOLUME", l1_vol)
    with kpi3:
        l2_vol = len(df[df['lane_id'] == 'Lane 2'])
        st.metric("LANE 2 VOLUME", l2_vol)
    with kpi4:
        # Most frequent vehicle type
        top_type = df['vehicle_type'].mode()[0].upper()
        st.metric("DOMINANT CLASS", top_type)

    st.markdown("### 📊 Analytics Deep-Dive")
    
    # --- ROW 2: COMPARATIVE ANALYSIS ---
    col1, col2 = st.columns(2)
    
    with col1:
        # Multi-lane Volume Comparison
        fig_bar = px.bar(df.groupby(['lane_id', 'vehicle_type']).size().reset_index(name='count'), 
                         x='lane_id', y='count', color='vehicle_type', barmode='group',
                         title="Lane-wise Vehicle Distribution", template="plotly_dark",
                         color_discrete_sequence=px.colors.qualitative.Pastel)
        st.plotly_chart(fig_bar, use_container_width=True)

    with col2:
        # Time-Series Density
        df_trend = df.set_index('timestamp').resample('1min').count().reset_index()
        fig_area = px.area(df_trend, x='timestamp', y='lane_id', 
                           title="Traffic Flow Density (Per Minute)", template="plotly_dark")
        fig_area.update_traces(line_color='#00ffcc', fillcolor='rgba(0, 255, 204, 0.2)')
        st.plotly_chart(fig_area, use_container_width=True)

    # --- ROW 3: DETAILED LOGS ---
    with st.expander("📂 View RAW System Logs (SQLite Backend)"):
        st.dataframe(df, use_container_width=True)

else:
    st.warning("📡 System Offline: Waiting for data stream from main.py...")

treamlitst.sidebar.image("https://img.icons8.com/fluency/96/000000/traffic-light.png")
st.sidebar.header("System Admin")
st.sidebar.info(f"Last Updated: {datetime.now().strftime('%H:%M:%S')}")

if st.sidebar.button("🔄 Force Data Refresh"):
    st.rerun()

if st.sidebar.button("🗑️ Clear Database Session"):
    conn = sqlite3.connect('traffic_management.db')
    conn.execute("DELETE FROM traffic_logs")
    conn.commit()
    conn.close()
    st.sidebar.success("Database Purged!")
    st.rerun()














