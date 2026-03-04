import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from supabase import create_client
import os
from dotenv import load_dotenv
import time

# --- Page Config & Styling ---
st.set_page_config(page_title="IntelliLog SOC", layout="wide", page_icon="🚨")

# Custom CSS for a dark, professional "Datadog" feel
st.markdown("""
    <style>
    .main { background-color: #0e1117; }
    .stMetric { background-color: #1c2128; border: 1px solid #30363d; padding: 15px; border-radius: 10px; }
    .anomaly-card { 
        background-color: #2d1b1e; border-left: 5px solid #ff4b4b; 
        padding: 20px; border-radius: 5px; margin-bottom: 10px;
    }
    .status-good { color: #00ff41; font-weight: bold; }
    .status-alert { color: #ff4b4b; font-weight: bold; }
    </style>
    """, unsafe_allow_html=True)

# --- Connection ---
load_dotenv()
supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))

def fetch_data():
    # Get latest features and predictions
    features = supabase.table("log_features").select("*").order("window_end_time", desc=True).limit(50).execute()
    return pd.DataFrame(features.data)

# --- UI Components ---
st.title("🛡️ IntelliLog: Intelligent Monitoring")
st.write(f"Last updated: {time.strftime('%H:%M:%S')}")

# Create a placeholder for dynamic updates
placeholder = st.empty()

while True:
    df = fetch_data()
    
    with placeholder.container():
        # 1. Top Row: Key Metrics
        m1, m2, m3, m4 = st.columns(4)
        latest = df.iloc[0]
        prev = df.iloc[1] if len(df) > 1 else latest

        m1.metric("Log Velocity", f"{latest['log_count']} req/10m", f"{latest['log_count'] - prev['log_count']}")
        m2.metric("Error Ratio", f"{latest['error_ratio']*100:.1f}%", f"{(latest['error_ratio'] - prev['error_ratio'])*100:.1f}%", delta_color="inverse")
        
        status = "CRITICAL" if latest['is_anomaly'] else "HEALTHY"
        status_class = "status-alert" if latest['is_anomaly'] else "status-good"
        m3.markdown(f"System Status: <span class='{status_class}'>{status}</span>", unsafe_allow_html=True)
        m4.metric("Anomaly Score", f"{latest['anomaly_score']:.2f}")

        # 2. Middle Row: Visualizations
        c1, c2 = st.columns([2, 1])
        
        with c1:
            st.subheader("Traffic & Error Trends")
            fig = px.line(df, x="window_end_time", y=["log_count", "error_count"], 
                         template="plotly_dark", color_discrete_sequence=["#00d4ff", "#ff4b4b"])
            st.plotly_chart(fig, use_container_width=True)

        with c2:
            st.subheader("Anomaly Distribution")
            pie_fig = px.pie(df, names="is_anomaly", hole=0.4, 
                            color="is_anomaly", color_discrete_map={True: "#ff4b4b", False: "#00ff41"},
                            template="plotly_dark")
            st.plotly_chart(pie_fig, use_container_width=True)

        # 3. Bottom Row: Root Cause Alerts
        st.divider()
        st.subheader("🚨 Recent Anomalies & Root Cause Analysis")
        
        anomalies = df[df['is_anomaly'] == True].head(5)
        
        if not anomalies.empty:
            for _, row in anomalies.iterrows():
                # Note: In a real app, you'd join with the root_causes table
                st.markdown(f"""
                <div class="anomaly-card">
                    <h4>Anomaly Detected @ {row['window_end_time']}</h4>
                    <p><b>Dominant Issue:</b> {row.get('dominant_issue', 'Investigating...')}</p>
                    <p><b>Suggested Fix:</b> {row.get('suggested_fix', 'Check system logs for pattern.')}</p>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.success("No anomalies detected in the last 50 windows.")

    time.sleep(10)  # Refresh every 10 seconds
    st.rerun()