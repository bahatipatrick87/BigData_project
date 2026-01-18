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
        0% { border-color: #ff4b4b; box-shadow: 0 0 0 0 rgba(255, 75, 75, 0.4); }
        70% { border-color: #ff4b4b; box-shadow: 0 0 0 10px rgba(255, 75, 75, 0); }
        100% { border-color: #ff4b4b; box-shadow: 0 0 0 0 rgba(255, 75, 75, 0); }
    }
    .critical-banner {
        animation: alert-pulse 2s infinite;
        border: 2px solid #ff4b4b;
    }
    </style>
    """, unsafe_allow_html=True)

st.title("Real-Time Fraud Detection Dashboard")

# ---------------------------------------------------------
# 2. STATE & KAFKA SETUP
# ---------------------------------------------------------
KAFKA_BROKER = os.environ.get('KAFKA_BROKER', 'localhost:9092')
TOPIC = 'fraud-alerts'

if 'fraud_count' not in st.session_state: st.session_state['fraud_count'] = 0
if 'fraud_amount' not in st.session_state: st.session_state['fraud_amount'] = 0.0
if 'total_txns' not in st.session_state: st.session_state['total_txns'] = 0
if 'total_processed' not in st.session_state: st.session_state['total_processed'] = 0
if 'alerts' not in st.session_state: st.session_state['alerts'] = []
if 'kafka_queue' not in st.session_state: st.session_state['kafka_queue'] = queue.Queue()
if 'consumer_running' not in st.session_state: st.session_state['consumer_running'] = False
if 'active_critical_alert' not in st.session_state: st.session_state['active_critical_alert'] = None
if 'last_toasted_id' not in st.session_state: st.session_state['last_toasted_id'] = None
if 'audio_enabled' not in st.session_state: st.session_state['audio_enabled'] = False
if 'last_played_audio_id' not in st.session_state: st.session_state['last_played_audio_id'] = None

def start_kafka_consumer():
    def kafka_consumer_thread():
        consumer = None
        while st.session_state.get('consumer_running', True):
            try:
                if consumer is None:
                    import uuid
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

# Start Consumer
try:
    if not st.session_state.get('consumer_running', False):
        st.session_state['consumer_running'] = True
        start_kafka_consumer()
    kafka_status = True
except:
    kafka_status = False

# ---------------------------------------------------------
# 3. PROCESS QUEUE (UPDATE STATE)
# ---------------------------------------------------------
# We process alerts at the TOP so the UI reflects the latest state immediately
alerts_processed = 0
while alerts_processed < 50:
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
        st.session_state['total_processed'] += 1  # Track all processed transactions
        
        # Check for Critical Alert Trigger (> 500)
        amt_val = float(alert.get('amount', 0))
        if amt_val > 500:
             st.session_state['active_critical_alert'] = alert.get('transaction_id')
             # Store this as the latest "significant" alert to toast later (prevents spam)
             st.session_state['latest_sig_alert'] = new_alert
             
    except queue.Empty:
        break

# ---------------------------------------------------------
# 4. CRITICAL ALERT BANNER (STICKY)
# ---------------------------------------------------------
if st.session_state['active_critical_alert']:
    active_alert = next((a for a in st.session_state['alerts'] if a['transaction_id'] == st.session_state['active_critical_alert']), None)
    
    if active_alert:
        st.markdown(f"""
        <div style="
            background-color: #ff4b4b; color: white; padding: 10px; border-radius: 8px; 
            text-align: center; margin-bottom: 10px; animation: pulse 2s infinite; border: 2px solid white;
        ">
            <h2 style="margin:0; font-size: 1.8em;">🚨 CRITICAL FRAUD DETECTED 🚨</h2>
            <h3 style="margin:5px 0; font-size: 1.4em;">Amount: {active_alert['amount']}</h3>
            <p style="margin:0; font-size: 1em;">Transaction ID: {active_alert['transaction_id']}</p>
        </div>
        <style>
            @keyframes pulse {{
                0% {{ transform: scale(1); box-shadow: 0 0 0 0 rgba(255, 75, 75, 0.7); }}
                50% {{ transform: scale(1.02); box-shadow: 0 0 0 20px rgba(255, 75, 75, 0); }}
                100% {{ transform: scale(1); box-shadow: 0 0 0 0 rgba(255, 75, 75, 0); }}
            }}
        </style>
        """, unsafe_allow_html=True)
        
        # LOGIC: Play sound on every refresh if an alert is active and sound is enabled
        should_play = st.session_state.get('audio_enabled', False)

        if should_play:
            # We embed a timestamp in a comment to force the HTML content to be 'new' 
            # so the browser re-evaluates the script and plays the sound again.
            st.components.v1.html(
                f"""
                <!-- Refresh ID: {time.time()} -->
                <audio id="alert-sound" autoplay>
                    <source src="https://assets.mixkit.co/active_storage/sfx/2869/2869-preview.mp3" type="audio/mpeg">
                </audio>
                <script>
                    var audio = document.getElementById('alert-sound');
                    audio.volume = 0.5;
                    audio.play().catch(function(error) {{
                        console.log("Autoplay blocked or failed:", error);
                    }});
                </script>
                """,
                height=0
            )
        
        if st.button("ACKNOWLEDGE & DISMISS ALERT", type="primary", use_container_width=True):
            st.session_state['active_critical_alert'] = None
            st.rerun()

# ---------------------------------------------------------
# 5. SIDEBAR
# ---------------------------------------------------------
st.sidebar.title("System Monitor")


if kafka_status:
    st.sidebar.success("🟢 Kafka: Active")
else:
    st.sidebar.error("🔴 Kafka: Offline")

# System Checks Moved to Settings End
# System Checks
services = {"Hadoop NameNode": 9000, "Spark Master": 7077, "HDFS UI": 9870}
import socket
for name, port in services.items():
    try:
        socket.create_connection(("namenode" if "HDFS" in name or "Hadoop" in name else "spark-master", port), timeout=0.1)
        st.sidebar.markdown(f"🟢 {name}")
    except:
        st.sidebar.markdown(f"🔴 {name}")

st.sidebar.markdown("---")
# Active Model Stats (Text)
st.sidebar.subheader("Active Model")
try:
    if 'results' not in locals() or results is None:
        results_paths = [
            '/home/jovyan/work/training_results.json',
            '../processor/training_results.json',
            'training_results.json',
            '/app/../processor/training_results.json'
        ]
        results = None
        for path in results_paths:
            if os.path.exists(path):
                with open(path, 'r') as f:
                    results = json.load(f)
                break

    if results:
        best_model_name = results['best_model']['name'].replace('_', ' ').title()
        accuracy = results['models'][results['best_model']['name']]['accuracy']
        auc = results['best_model']['auc_roc']
        
        st.sidebar.write(f"**Model**: {best_model_name}")
        st.sidebar.write(f"**Accuracy**: {accuracy:.4%}")
        st.sidebar.write(f"**AUC-ROC**: {auc:.4f}")
        st.sidebar.caption(f"Trained: {results['timestamp']}")
    else:
        st.sidebar.warning("⚠️ Model stats not found.")
except Exception:
    st.sidebar.warning("⚠️ Could not load model stats")

st.sidebar.markdown("---")
if st.sidebar.button("Test Notification"):
    import random
    fake_alert = {
        'transaction_id': f'TEST-{int(time.time())}',
        'amount': round(random.uniform(501, 2500), 2),
        'fraud_probability': 0.99,
        'timestamp': time.strftime("%Y-%m-%d %H:%M:%S")
    }
    st.session_state['kafka_queue'].put(fake_alert)
    # We clear the last played audio ID so the test sound plays even if re-testing (with different timestamp ID)
    st.session_state['last_played_audio_id'] = None 
    st.sidebar.success("Alert Sent!")
    time.sleep(0.5)
    st.rerun()

# --- ALERT CONTROL CENTER ---
st.sidebar.markdown("---")
st.sidebar.markdown("### Alert Control Center")

# Visual Toggle
audio_on = st.sidebar.toggle("Enable Audio Alerts", value=st.session_state.get('audio_enabled', False), help="When enabled, you will hear a ping sound for every high-risk fraud detected.")
st.session_state['audio_enabled'] = audio_on

if st.session_state['audio_enabled']:
    st.sidebar.success("Sound: ON")
    if st.sidebar.button("Preview Ping"):
        st.components.v1.html(
            f"""
            <!-- Preview ID: {time.time()} -->
            <audio id="preview-sound" autoplay>
                <source src="https://assets.mixkit.co/active_storage/sfx/2869/2869-preview.mp3" type="audio/mpeg">
            </audio>
            <script>
                document.getElementById('preview-sound').play();
            </script>
            """,
            height=0
        )
else:
    st.sidebar.info("Sound: MUTED 🔇")

# ---------------------------------------------------------
# 6. MAIN CONTENT
# ---------------------------------------------------------

# --- HELPER: Load Batch Data (from Hadoop MapReduce) ---
def load_batch_data():
    """
    Parses daily_report_output.txt to get historical averages.
    Format: Class: 0, Count: 123, Avg Amount: 45.67
    """
    batch_stats = {
        0: {'count': 0, 'total_amt': 0.0},
        1: {'count': 0, 'total_amt': 0.0}
    }
    try:
        if os.path.exists('daily_report_output.txt'):
            with open('daily_report_output.txt', 'r') as f:
                for line in f:
                    try:
                        parts = line.split(',')
                        if len(parts) >= 3:
                            cls = int(parts[0].split(':')[1].strip())
                            cnt = int(parts[1].split(':')[1].strip())
                            avg = float(parts[2].split(':')[1].strip())
                            
                            if cls in batch_stats:
                                batch_stats[cls]['count'] += cnt
                                batch_stats[cls]['total_amt'] += (cnt * avg)
                    except:
                        continue # Skip malformed lines
    except Exception as e:
        print(f"Batch load error: {e}")
        return None

    # Calculate final averages
    final_results = {}
    for cls, data in batch_stats.items():
        if data['count'] > 0:
            final_results[cls] = {
                'avg': data['total_amt'] / data['count'],
                'count': data['count']
            }
        else:
            final_results[cls] = {'avg': 0.0, 'count': 0}
            
    return final_results

batch_data = load_batch_data()

# --- TOP METRICS ---
with st.container():
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Frauds", st.session_state['fraud_count'], delta_color="inverse")
    with col2:
        st.metric("Fraud Amount", f"${st.session_state['fraud_amount']:,.2f}")
    with col3:
        amt = st.session_state['fraud_amount']
        cnt = st.session_state['fraud_count']
        st.metric("Live Avg Amount", f"${(amt/cnt) if cnt>0 else 0:,.2f}")
    with col4:
        st.metric("Processed", f"{st.session_state['total_processed']:,}")

# --- COMPARISON BANNER (Batch vs Speed) ---
if batch_data and batch_data[1]['count'] > 0:
    st.markdown("<br>", unsafe_allow_html=True)
    with st.container():
        st.markdown("### Lambda Architecture Insights")
        m_col1, m_col2, m_col3 = st.columns(3)
        hist_avg = batch_data[1]['avg']
        live_avg = (amt/cnt) if cnt>0 else 0.0
        delta = live_avg - hist_avg
        
        m_col1.metric("Speed Layer (Live)", f"${live_avg:,.2f}")
        m_col2.metric("Batch Layer (Historical)", f"${hist_avg:,.2f}", delta=f"${delta:,.2f}", delta_color="inverse")
        m_col3.info("Historical data processed via Hadoop MapReduce")

st.markdown("---")

# Strings for charts
# Load Training Results for Model Performance
try:
    results_paths = [
        '/home/jovyan/work/training_results.json',
        '../processor/training_results.json',
        'training_results.json',
        '/app/../processor/training_results.json'
    ]
    results = None
    for path in results_paths:
        if os.path.exists(path):
            with open(path, 'r') as f:
                results = json.load(f)
            break
except:
    results = None

# Charts layout
st.markdown("---")
chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    with st.container():
        st.subheader("Model Performance")
        if results and len(results.get('models', {})) > 1:
            # Model Comparison Bar Chart
            metrics_data = []
            for model_name, model_data in results['models'].items():
                for metric in ['accuracy', 'precision', 'recall', 'f1_score']:
                    if metric in model_data:
                        metrics_data.append({
                            'Model': model_name.replace('_', ' ').title(),
                            'Metric': metric.replace('_', ' ').upper(),
                            'Score': model_data[metric]
                        })
            
            if metrics_data:
                df_metrics = pd.DataFrame(metrics_data)
                fig_comparison = px.bar(
                    df_metrics, 
                    x='Metric', 
                    y='Score', 
                    color='Model',
                    barmode='group', 
                    title="Model Comparison Matrix",
                    color_discrete_map={
                        'Random Forest': '#3498db',
                        'Logistic Regression': '#e74c3c'
                    }
                )
                fig_comparison.update_layout(
                    height=300,
                    margin=dict(l=10, r=10, t=40, b=10),
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color="white"),
                    yaxis=dict(range=[0.8, 1.0])
                )
                st.plotly_chart(fig_comparison, use_container_width=True)
            
            # Add Confusion Matrix for Best Model
            best_model_key = results['best_model']['name']
            cm = results['models'][best_model_key].get('confusion_matrix')
            if cm:
                st.markdown(f"**Confusion Matrix ({best_model_key.replace('_', ' ').title()})**")
                z = [[cm['tn'], cm['fp']], [cm['fn'], cm['tp']]]
                x_labels = ['Normal', 'Fraud']
                y_labels = ['Normal', 'Fraud']
                fig_cm = go.Figure(data=go.Heatmap(
                    z=z, x=x_labels, y=y_labels, 
                    colorscale='RdBu_r',
                    text=[[f"TN: {z[0][0]}", f"FP: {z[0][1]}"], [f"FN: {z[1][0]}", f"TP: {z[1][1]}"]],
                    texttemplate="%{text}",
                    showscale=False
                ))
                fig_cm.update_layout(
                    height=200, margin=dict(l=0, r=0, t=0, b=0),
                    paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color="white"),
                    xaxis_title="Predicted", yaxis_title="Actual"
                )
                st.plotly_chart(fig_cm, use_container_width=True)
        else:
            st.info("Train the model to see performance stats.")

with chart_col2:
    st.subheader("Fraud Trend Analysis")
    if st.session_state['alerts']:
        df_trend = pd.DataFrame(st.session_state['alerts'])
        # Convert amount string to float
        df_trend['numeric_amount'] = df_trend['amount'].astype(str).str.replace('$','').str.replace(',','').astype(float)
        # Assuming timestamps are arriving in order (newest first), reverse for plotting
        df_trend = df_trend.iloc[::-1].reset_index(drop=True)
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df_trend.index, 
            y=df_trend['numeric_amount'],
            mode='lines+markers',
            name='Fraud Amount',
            line=dict(color='#e74c3c', width=2),
            marker=dict(size=6)
        ))
        
        fig.update_layout(
             height=300, 
             margin=dict(t=30,b=10,l=10,r=10), 
             paper_bgcolor='rgba(0,0,0,0)', 
             plot_bgcolor='rgba(0,0,0,0)', 
             font=dict(color="white"),
             title="Live Fraud Amount Trend",
             xaxis_title="Alert Sequence",
             yaxis_title="Amount ($)"
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Waiting for alerts to generate trend line...")

# ---------------------------------------------------------
# 6b. LIVE ALERTS FEED
# ---------------------------------------------------------
st.markdown("---")
st.subheader("Live Alerts Feed")
if st.session_state['alerts']:
    st.dataframe(pd.DataFrame(st.session_state['alerts']), use_container_width=True, hide_index=True)
else:
    st.info("Waiting for data... Start the streaming job or click 'Test Notification' to see alerts.")

# ---------------------------------------------------------
# 7. NOTIFICATIONS (SINGLE TOAST) & AUTO-REFRESH
# ---------------------------------------------------------
# Show toast for the latest significant alert (> 500)
if 'latest_sig_alert' in st.session_state and st.session_state['latest_sig_alert']:
    latest = st.session_state['latest_sig_alert']
    # Only toast if we haven't toasted THIS specific alert ID yet
    if st.session_state.get('last_toasted_id') != latest['transaction_id']:
        msg = f"Amt: {latest['amount']} | Prob: {latest['probability']}"
        st.toast(f"🚨 CRITICAL FRAUD DETECTED: {msg}\nID: {latest['transaction_id']}", icon='🚨')
        st.session_state['last_toasted_id'] = latest['transaction_id']

# Footer / Auto-refresh
st.markdown("---")
# Professional Status Bar
st.markdown("""
<div style="display: flex; justify-content: space-between; color: #888; font-size: 0.8em;">
    <span>🟢 <b>System Status:</b> Online & Monitoring</span>
    <span>⚡ <b>Latency:</b> < 2.0s</span>
</div>
""", unsafe_allow_html=True)

time.sleep(2)
st.rerun()
