import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from kafka import KafkaConsumer
import json
import pandas as pd
import os
import threading
import queue
import time
import socket
import uuid
from streamlit.runtime.scriptrunner import add_script_run_ctx

# ---------------------------------------------------------
# 1. PAGE CONFIGURATION
# ---------------------------------------------------------
st.set_page_config(page_title="Fraud Detection Dashboard", layout="wide")

# Load Premium CSS
if os.path.exists('style.css'):
    with open('style.css') as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)
else:
    st.markdown("""
    <style>
    .stApp { background: #0e1117; color: white; }
    .metric-container { 
        background: rgba(17, 25, 40, 0.75); 
        padding: 25px; 
        border-radius: 12px; 
        border: 1px solid rgba(255, 255, 255, 0.125);
        backdrop-filter: blur(16px) saturate(180%);
        margin-bottom: 20px;
    }
    .chart-container {
        background: rgba(17, 25, 40, 0.5);
        border-radius: 12px;
        padding: 20px;
        border: 1px solid rgba(255, 255, 255, 0.1);
        margin-top: 10px;
        margin-bottom: 10px;
    }
    [data-testid="stMetricValue"] {
        font-size: 2rem !important;
    }
    /* Critical Alert Pulse */
    @keyframes alert-pulse {
        0% { transform: scale(1); box-shadow: 0 0 0 0 rgba(255, 75, 75, 0.7); }
        50% { transform: scale(1.02); box-shadow: 0 0 0 20px rgba(255, 75, 75, 0); }
        100% { transform: scale(1); box-shadow: 0 0 0 0 rgba(255, 75, 75, 0); }
    }
    </style>
    """, unsafe_allow_html=True)

# ---------------------------------------------------------
# 2. STATE & KAFKA SETUP (FIXED FOR ENVIRONMENT)
# ---------------------------------------------------------
IS_DOCKER = os.path.exists('/.dockerenv') or os.environ.get('KAFKA_BROKER') is not None
if IS_DOCKER:
    KAFKA_BROKER = os.environ.get('KAFKA_BROKER', 'kafka:29092')
    HDFS_HOST = "namenode"
    SPARK_HOST = "spark-master"
else:
    KAFKA_BROKER = "localhost:9093"
    HDFS_HOST = "localhost"
    SPARK_HOST = "localhost"

TOPIC = 'fraud-alerts'

if 'fraud_count' not in st.session_state: st.session_state['fraud_count'] = 0
if 'fraud_amount' not in st.session_state: st.session_state['fraud_amount'] = 0.0
if 'total_txns' not in st.session_state: st.session_state['total_txns'] = 0
if 'total_processed' not in st.session_state: st.session_state['total_processed'] = 0
if 'alerts' not in st.session_state: st.session_state['alerts'] = []
if 'kafka_queue' not in st.session_state: st.session_state['kafka_queue'] = queue.Queue()
if 'consumer_running' not in st.session_state: st.session_state['consumer_running'] = False
if 'active_critical_alert' not in st.session_state: st.session_state['active_critical_alert'] = False
if 'last_toasted_id' not in st.session_state: st.session_state['last_toasted_id'] = None
if 'audio_enabled' not in st.session_state: st.session_state['audio_enabled'] = False
if 'last_played_audio_id' not in st.session_state: st.session_state['last_played_audio_id'] = None
if 'latest_sig_alert' not in st.session_state: st.session_state['latest_sig_alert'] = None

def start_kafka_consumer():
    def kafka_consumer_thread():
        consumer = None
        while st.session_state.get('consumer_running', True):
            try:
                if consumer is None:
                    consumer = KafkaConsumer(
                        TOPIC,
                        bootstrap_servers=[KAFKA_BROKER],
                        value_deserializer=lambda m: json.loads(m.decode('utf-8')),
                        auto_offset_reset='earliest',
                        consumer_timeout_ms=10000,
                        enable_auto_commit=True,
                        group_id=f'fraud-dashboard-{uuid.uuid4().hex[:8]}'
                    )
                for message in consumer:
                    try:
                        st.session_state['kafka_queue'].put(message.value, timeout=0.1)
                    except queue.Full: pass
                    except Exception: break
            except Exception:
                time.sleep(2)

    thread = threading.Thread(target=kafka_consumer_thread, daemon=True)
    add_script_run_ctx(thread)
    thread.start()
    return thread

if not st.session_state.get('consumer_running', False):
    st.session_state['consumer_running'] = True
    start_kafka_consumer()

# Kafka Status Logic for Sidebar
kafka_status = False
try:
    host, port = KAFKA_BROKER.split(':')
    socket.create_connection((host, int(port)), timeout=0.5)
    kafka_status = True
except:
    kafka_status = False

# ---------------------------------------------------------
# 3. PROCESS QUEUE (UPDATE STATE)
# ---------------------------------------------------------
alerts_processed = 0
while not st.session_state['kafka_queue'].empty() and alerts_processed < 50:
    try:
        alert = st.session_state['kafka_queue'].get_nowait()
        st.session_state['fraud_count'] += 1
        st.session_state['fraud_amount'] += float(alert.get('amount', 0))
        st.session_state['total_txns'] += 100
        
        prob = alert.get('fraud_probability', alert.get('probability', 'N/A'))
        if isinstance(prob, (int, float)): prob = f"{float(prob):.2%}"
        
        new_alert = {
            'transaction_id': alert.get('transaction_id', 'N/A'),
            'amount': f"${float(alert.get('amount', 0)):,.2f}",
            'probability': prob,
            'timestamp': alert.get('timestamp', 'N/A')
        }
        
        st.session_state['alerts'].insert(0, new_alert)
        if len(st.session_state['alerts']) > 50: st.session_state['alerts'].pop()
        alerts_processed += 1
        st.session_state['total_processed'] += 1
        
        amt_val = float(alert.get('amount', 0))
        if amt_val > 500:
             st.session_state['active_critical_alert'] = True
             st.session_state['latest_sig_alert'] = new_alert
             
    except queue.Empty:
        break

# ---------------------------------------------------------
# 4. CRITICAL ALERT UI (BANNER & AUDIO) - TOP LEVEL
# ---------------------------------------------------------
if st.session_state.get('active_critical_alert'):
    latest = st.session_state.get('latest_sig_alert')
    if latest:
        st.markdown(f"""
        <div style="background-color: #ff4b4b; color: white; padding: 15px; border-radius: 12px; text-align: center; margin-bottom: 25px; animation: alert-pulse 2s infinite; border: 2px solid white;">
            <h2 style="margin:0; font-size: 2.2em; color: white;">🚨 CRITICAL FRAUD DETECTED 🚨</h2>
            <h3 style="margin:10px 0; font-size: 1.6em; color: white;">Amount: {latest['amount']}</h3>
            <p style="margin:0; font-size: 1.2em; color: white;"><b>Transaction ID:</b> {latest['transaction_id']} | <b>Risk Prob:</b> {latest['probability']}</p>
        </div>
        """, unsafe_allow_html=True)
        
        if st.session_state.get('audio_enabled', False):
            st.components.v1.html(
                f"""
                <!-- Refresh ID: {time.time()} -->
                <audio id="alert-sound" autoplay>
                    <source src="https://assets.mixkit.co/active_storage/sfx/2869/2869-preview.mp3" type="audio/mpeg">
                </audio>
                <script>
                    var audio = document.getElementById('alert-sound');
                    audio.volume = 0.5;
                    audio.play().catch(function(e) {{ console.log("Sound error:", e); }});
                </script>
                """,
                height=0
            )
        
        if st.button("ACKNOWLEDGE & DISMISS ALERT", type="primary", width="stretch"):
            st.session_state['active_critical_alert'] = False
            st.session_state['latest_sig_alert'] = None
            st.rerun()

st.title("Real-Time Fraud Detection Dashboard")

# ---------------------------------------------------------
# 5. SIDEBAR
# ---------------------------------------------------------
st.sidebar.title("System Monitor")

if kafka_status: st.sidebar.success("🟢 Kafka: Active")
else: st.sidebar.error("🔴 Kafka: Offline")

services = {"Hadoop NameNode": 9000, "Spark Master": 7077, "HDFS UI": 9870}
for name, port in services.items():
    target_host = HDFS_HOST if ("HDFS" in name or "Hadoop" in name) else SPARK_HOST
    try:
        socket.create_connection((target_host, port), timeout=0.1)
        st.sidebar.markdown(f"🟢 {name}")
    except:
        st.sidebar.markdown(f"🔴 {name}")

st.sidebar.markdown("---")
# Active Model Stats
st.sidebar.subheader("Active Model")
results = None
results_paths = ['training_results.json', '/home/jovyan/work/training_results.json', '../processor/training_results.json', '/app/../processor/training_results.json']
for path in results_paths:
    if os.path.exists(path):
        with open(path, 'r') as f: results = json.load(f)
        break

if results:
    best_m = results['best_model']
    st.sidebar.write(f"**Model**: {best_m['name'].replace('_', ' ').title()}")
    st.sidebar.write(f"**Accuracy**: {results['models'][best_m['name']]['accuracy']:.4%}")
    st.sidebar.write(f"**AUC-ROC**: {best_m['auc_roc']:.4f}")
    st.sidebar.caption(f"Trained: {results['timestamp']}")
else:
    st.sidebar.warning("⚠️ Model stats not found.")

st.sidebar.markdown("---")
if st.sidebar.button("Test Notification"):
    fake = {'transaction_id': f'TEST-{int(time.time())}', 'amount': 850.0, 'fraud_probability': 0.99, 'timestamp': time.strftime("%H:%M:%S")}
    st.session_state['active_critical_alert'] = True
    st.session_state['latest_sig_alert'] = {
        'transaction_id': fake['transaction_id'],
        'amount': f"${fake['amount']:,.2f}",
        'probability': "99.00%",
        'timestamp': fake['timestamp']
    }
    st.session_state['kafka_queue'].put(fake)
    st.rerun()

# --- ALERT CONTROL CENTER ---
st.sidebar.markdown("---")
st.sidebar.markdown("### Alert Control Center")
audio_on = st.sidebar.toggle("Enable Audio Alerts", value=st.session_state.get('audio_enabled', False))
st.session_state['audio_enabled'] = audio_on

# ---------------------------------------------------------
# 6. MAIN CONTENT
# ---------------------------------------------------------
def load_batch_data():
    batch_stats = {0: {'count': 0, 'total': 0.0}, 1: {'count': 0, 'total': 0.0}}
    try:
        if os.path.exists('daily_report_output.txt'):
            with open('daily_report_output.txt', 'r') as f:
                for line in f:
                    parts = line.split(',')
                    if len(parts) >= 3:
                        cls = int(parts[0].split(':')[1].strip())
                        cnt = int(parts[1].split(':')[1].strip())
                        avg = float(parts[2].split(':')[1].strip())
                        batch_stats[cls] = {'avg': avg, 'count': cnt}
            return batch_stats
    except: return None

batch_data = load_batch_data()

# Metrics Row
col1, col2, col3, col4 = st.columns(4)
with col1: st.metric("Total Frauds", st.session_state['fraud_count'], delta_color="inverse")
with col2: st.metric("Fraud Amount", f"${st.session_state['fraud_amount']:,.2f}")
with col3: 
    cnt = st.session_state['fraud_count']
    avg_live = (st.session_state['fraud_amount'] / cnt) if cnt > 0 else 0
    st.metric("Live Avg Amount", f"${avg_live:,.2f}")
with col4: st.metric("Processed", f"{st.session_state['total_txns']:,}")

# Comparison Banner
if batch_data and batch_data[1]['count'] > 0:
    st.markdown("<br>", unsafe_allow_html=True)
    m_col1, m_col2, m_col3 = st.columns(3)
    hist_avg = batch_data[1]['avg']
    m_col1.metric("Speed Layer (Live)", f"${avg_live:,.2f}")
    m_col2.metric("Batch Layer (Historical)", f"${hist_avg:,.2f}", delta=f"${avg_live - hist_avg:,.2f}", delta_color="inverse")
    m_col3.info("Historical data processed via Hadoop MapReduce")

st.markdown("---")

# Charts layout
chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.header("Model Performance")
    st.markdown("##### Model Comparison Matrix")
    if results:
        metrics_data = []
        for m_name, m_data in results['models'].items():
            for met in ['accuracy', 'precision', 'recall', 'f1_score']:
                metrics_data.append({'Model': m_name.replace('_', ' ').title(), 'Metric': met.upper(), 'Score': m_data[met]})
        fig_comparison = px.bar(pd.DataFrame(metrics_data), x='Metric', y='Score', color='Model', barmode='group', color_discrete_map={'Random Forest': '#3498db', 'Logistic Regression': '#e74c3c'})
        fig_comparison.update_layout(height=350, template="plotly_dark", yaxis=dict(range=[0.8, 1.0]))
        st.plotly_chart(fig_comparison, use_container_width=True)
        
        best_mod_name = results['best_model']['name']
        st.markdown(f"##### Confusion Matrix ({best_mod_name.replace('_', ' ').title()})")
        cm = results['models'][best_mod_name].get('confusion_matrix')
        if cm:
            z = [[cm['tn'], cm['fp']], [cm['fn'], cm['tp']]]
            fig_cm = go.Figure(data=go.Heatmap(z=z, x=['Normal', 'Fraud'], y=['Normal', 'Fraud'], colorscale='RdBu_r', text=[[f"TN: {z[0][0]}", f"FP: {z[0][1]}"], [f"FN: {z[1][0]}", f"TP: {z[1][1]}"]], texttemplate="%{text}", showscale=False))
            fig_cm.update_layout(height=250, margin=dict(l=0, r=0, t=10, b=0), template="plotly_dark", xaxis_title="Predicted", yaxis_title="Actual")
            st.plotly_chart(fig_cm, use_container_width=True)
    else: st.info("No model stats.")

with chart_col2:
    st.header("Fraud Trend Analysis")
    st.markdown("##### Live Fraud Amount Trend")
    if st.session_state['alerts']:
        df_trend = pd.DataFrame(st.session_state['alerts']).iloc[::-1].reset_index()
        df_trend['numeric_amount'] = df_trend['amount'].str.replace('$','').str.replace(',','').astype(float)
        fig_trend = go.Figure()
        fig_trend.add_trace(go.Scatter(x=df_trend.index, y=df_trend['numeric_amount'], mode='lines+markers', name='Fraud Amount', line=dict(color='#e74c3c', width=2), marker=dict(size=6, color='#ff4b4b')))
        fig_trend.update_layout(height=400, template="plotly_dark", xaxis_title="Alert Sequence", yaxis_title="Amount ($)")
        st.plotly_chart(fig_trend, use_container_width=True)
    else: st.info("Waiting for data...")

st.markdown("---")
st.subheader("Live Alerts Feed")
if st.session_state['alerts']:
    st.dataframe(pd.DataFrame(st.session_state['alerts']), width="stretch", hide_index=True)

# Status Bar
st.markdown("---")
st.markdown("""<div style="display: flex; justify-content: space-between; color: #888; font-size: 0.8em;"><span>🟢 <b>System Status:</b> Online</span><span>⚡ <b>Latency:</b> < 2.0s</span></div>""", unsafe_allow_html=True)

time.sleep(2)
st.rerun()
