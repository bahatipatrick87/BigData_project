import streamlit as st
import plotly.graph_objects as go
from kafka import KafkaConsumer
import json
import pandas as pd
import os
import threading
import queue
import time
from streamlit.runtime.scriptrunner import add_script_run_ctx

st.set_page_config(page_title="Fraud Detection Dashboard", layout="wide", page_icon="🚨")

# Load Premium CSS
if os.path.exists('style.css'):
    with open('style.css') as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)
else:
    # Inline fallback if file not found
    st.markdown("""
    <style>
    .stApp { background: #0e1117; color: white; }
    .metric-container { 
        background: rgba(0, 0, 0, 0.7); 
        padding: 25px; 
        border-radius: 15px; 
        border: 1px solid rgba(255, 255, 255, 0.1);
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.8);
    }
    </style>
    """, unsafe_allow_html=True)

st.title("🚨 Real-Time Fraud Detection Dashboard")

# Kafka Config
KAFKA_BROKER = os.environ.get('KAFKA_BROKER', 'localhost:9092')
TOPIC = 'fraud-alerts'

# Initialize session state
if 'fraud_count' not in st.session_state:
    st.session_state['fraud_count'] = 0
if 'fraud_amount' not in st.session_state:
    st.session_state['fraud_amount'] = 0.0
if 'total_txns' not in st.session_state:
    st.session_state['total_txns'] = 0
if 'alerts' not in st.session_state:
    st.session_state['alerts'] = []
if 'kafka_queue' not in st.session_state:
    st.session_state['kafka_queue'] = queue.Queue()
if 'consumer_thread' not in st.session_state:
    st.session_state['consumer_thread'] = None
if 'consumer_running' not in st.session_state:
    st.session_state['consumer_running'] = False

# Kafka Consumer Thread
def start_kafka_consumer():
    """Start Kafka consumer thread"""
    def kafka_consumer_thread():
        """Background thread to consume Kafka messages"""
        consumer = None
        while st.session_state.get('consumer_running', True):
            try:
                if consumer is None:
                    # Use unique consumer group to read from beginning on restart
                    import uuid
                    consumer = KafkaConsumer(
                        TOPIC,
                        bootstrap_servers=[KAFKA_BROKER],
                        value_deserializer=lambda m: json.loads(m.decode('utf-8')),
                        auto_offset_reset='earliest',  # Read from beginning to catch all messages
                        consumer_timeout_ms=10000,
                        enable_auto_commit=True,
                        group_id=f'fraud-dashboard-{uuid.uuid4().hex[:8]}'  # Unique group each time
                    )
                
                for message in consumer:
                    try:
                        alert = message.value
                        if 'kafka_queue' in st.session_state:
                            st.session_state['kafka_queue'].put(alert, timeout=0.1)
                    except queue.Full:
                        pass
                    except Exception as e:
                        print(f"Error processing message: {e}")
                        break
                        
            except Exception as e:
                print(f"Kafka consumer error: {e}")
                if consumer:
                    try:
                        consumer.close()
                    except:
                        pass
                    consumer = None
                time.sleep(2)  # Wait before retrying
    
    thread = threading.Thread(target=kafka_consumer_thread, daemon=True)
    add_script_run_ctx(thread)
    thread.start()
    return thread

# Check Kafka connection and start consumer
try:
    test_consumer = KafkaConsumer(
        bootstrap_servers=[KAFKA_BROKER],
        consumer_timeout_ms=1000
    )
    test_consumer.close()
    kafka_status = True
    # Always restart consumer if not running to ensure it picks up messages
    if not st.session_state.get('consumer_running', False) or st.session_state.get('consumer_thread') is None:
        st.session_state['consumer_running'] = True
        st.session_state['consumer_thread'] = start_kafka_consumer()
except Exception as e:
    kafka_status = False
# --------------------------------

# Sidebar: System Status & Model Stats
st.sidebar.title("💎 System Monitor")

if kafka_status:
    st.sidebar.success("🟢 Kafka: Active")
else:
    st.sidebar.error("🔴 Kafka: Offline")

# Health Checks for Other Services (via socket checks)
import socket
def check_service(host, port):
    try:
        socket.create_connection((host, port), timeout=0.5)
        return True
    except:
        return False

st.sidebar.markdown("### 🧬 Infrastructure")
services = {
    "Hadoop NameNode": ("namenode", 9000),
    "Spark Master": ("spark-master", 7077),
    "HDFS Web UI": ("namenode", 9870)
}

for name, (host, port) in services.items():
    if check_service(host, port):
        st.sidebar.markdown(f"🟢 {name}")
    else:
        st.sidebar.markdown(f"🔴 {name}")

st.sidebar.markdown("---")
st.sidebar.subheader("🤖 Active Model")

# Load Training Results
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
    
    if results:
        best_model_name = results['best_model']['name'].replace('_', ' ').title()
        accuracy = results['models'][results['best_model']['name']]['accuracy']
        auc = results['best_model']['auc_roc']
        
        st.sidebar.write(f"**Model**: {best_model_name}")
        st.sidebar.write(f"**Accuracy**: {accuracy:.4%}")
        st.sidebar.write(f"**AUC-ROC**: {auc:.4f}")
        st.sidebar.caption(f"Trained: {results['timestamp']}")
    else:
        st.sidebar.warning("⚠️ Model stats not found. Please train the model first.")
except Exception:
    st.sidebar.warning("⚠️ Could not load model stats")

# Process queued alerts (non-blocking)
alerts_processed = 0
max_alerts_per_refresh = 50

while alerts_processed < max_alerts_per_refresh:
    try:
        alert = st.session_state['kafka_queue'].get_nowait()
        
        st.session_state['fraud_count'] += 1
        st.session_state['fraud_amount'] += float(alert.get('amount', 0))
        st.session_state['total_txns'] += 100  # Estimate: ~100 normal per fraud
        
        # Add to alerts list (keep last 20)
        # Handle both 'fraud_probability' (from streaming) and 'probability' (legacy)
        prob = alert.get('fraud_probability', alert.get('probability', 'N/A'))
        if isinstance(prob, (int, float)):
            prob = f"{float(prob):.2%}"  # Format as percentage (e.g. 85.20%)
        
        st.session_state['alerts'].insert(0, {
            'transaction_id': alert.get('transaction_id', 'N/A'),
            'amount': f"${float(alert.get('amount', 0)):,.2f}",
            'probability': prob,
            'timestamp': alert.get('timestamp', 'N/A')
        })
        if len(st.session_state['alerts']) > 20:
            st.session_state['alerts'].pop()
        
        alerts_processed += 1
    except queue.Empty:
        break
    except Exception as e:
        st.error(f"Error processing alert: {e}")
        break

# Metrics
col1, col2, col3, col4 = st.columns(4)

count = st.session_state['fraud_count']
amt = st.session_state['fraud_amount']
total = st.session_state['total_txns']

with col1:
    st.markdown('<div class="metric-container">', unsafe_allow_html=True)
    st.metric("Total Frauds", count)
    st.markdown('</div>', unsafe_allow_html=True)
with col2:
    st.markdown('<div class="metric-container">', unsafe_allow_html=True)
    st.metric("Fraud Amount", f"${amt:,.2f}")
    st.markdown('</div>', unsafe_allow_html=True)
with col3:
    st.markdown('<div class="metric-container">', unsafe_allow_html=True)
    st.metric("Avg Fraud Amount", f"${(amt/count) if count > 0 else 0:,.2f}")
    st.markdown('</div>', unsafe_allow_html=True)
with col4:
    st.markdown('<div class="metric-container">', unsafe_allow_html=True)
    st.metric("Detection Rate", f"{(count/total*100) if total > 0 else 0:.4f}%")
    st.markdown('</div>', unsafe_allow_html=True)

# Layout: Charts in 2 columns
chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.subheader("📊 Model Performance")
    if 'results' in locals() and results and 'logistic_regression' in results['models']:
        cm = results['models']['logistic_regression'].get('confusion_matrix')
        if cm:
            z = [[cm['tn'], cm['fp']], [cm['fn'], cm['tp']]]
            x = ['Predicted Normal', 'Predicted Fraud']
            y = ['Actual Normal', 'Actual Fraud']
            fig_cm = go.Figure(data=go.Heatmap(
                z=z, x=x, y=y, 
                colorscale='Reds',
                text=[[str(v) for v in row] for row in z],
                texttemplate="%{text}",
                showscale=False
            ))
            fig_cm.update_layout(height=300, margin=dict(l=20, r=20, t=20, b=20),
                                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                                font=dict(color="white"))
            st.plotly_chart(fig_cm, use_container_width=True)
        else:
            st.info("Confusion matrix details not found.")
    else:
        st.info("Train the model to see Confusion Matrix.")

with chart_col2:
    st.subheader("📈 Distribution")
    fig = go.Figure(data=[
        go.Bar(x=['Normal', 'Fraud'], 
               y=[max(0, total-count), count],
               marker_color=['#2ecc71', '#e74c3c'],
               text=[max(0, total-count), count],
               textposition='auto')
    ])
    fig.update_layout(
        height=300,
        margin=dict(l=20, r=20, t=20, b=20),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color="white"),
        yaxis_title="Count"
    )
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")
st.subheader("🚨 Live Fraud Alerts")

# Table
if st.session_state['alerts']:
    df_alerts = pd.DataFrame(st.session_state['alerts'])
    # Color severity (optional enhancement but let's keep it clean first)
    st.dataframe(df_alerts, width='stretch', hide_index=True)
else:
    st.info("⏳ Waiting for fraud alerts... Start the streaming job to see alerts here.")

# Auto-refresh placeholder
placeholder = st.empty()
placeholder.info("📊 Dashboard auto-refreshes every 2 seconds...")

# Use st.rerun() for auto-refresh - this will be called by a timer in Streamlit
if st.session_state.get('auto_refresh', True):
    time.sleep(2)
    st.rerun()
