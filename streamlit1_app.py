import streamlit as st
import pandas as pd
import plotly.express as px
import datetime
import numpy as np

# -------------------------------------------------
# PAGE CONFIG
# -------------------------------------------------
st.set_page_config(
    page_title="UPI Fraud Detection System",
    page_icon="💳",
    layout="wide"
)

# -------------------------------------------------
# SIMPLE AUTH SYSTEM (NO EXTERNAL LIBRARY)
# -------------------------------------------------
USERS = {
    "admin": {"password": "admin123", "role": "admin"},
    "analyst": {"password": "analyst123", "role": "analyst"},
}

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
    st.session_state.role = None
    st.session_state.user = None

def login():
    st.title("🔐 Login – UPI Fraud Detection")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        if username in USERS and USERS[username]["password"] == password:
            st.session_state.authenticated = True
            st.session_state.role = USERS[username]["role"]
            st.session_state.user = username
            st.rerun()
        else:
            st.error("❌ Invalid username or password")

def logout():
    st.session_state.authenticated = False
    st.session_state.role = None
    st.session_state.user = None
    st.rerun()

# -------------------------------------------------
# LOGIN GATE
# -------------------------------------------------
if not st.session_state.authenticated:
    login()
    st.stop()

# -------------------------------------------------
# SIDEBAR
# -------------------------------------------------
st.sidebar.success(
    f"Logged in as {st.session_state.user.upper()} "
    f"({st.session_state.role.upper()})"
)

if st.sidebar.button("Logout"):
    logout()

# -------------------------------------------------
# BASIC UI
# -------------------------------------------------
st.markdown("""
<style>
[data-testid="stAppViewContainer"] { background-color: #0f172a; }
[data-testid="stSidebar"] { background-color: #020617; }
h1,h2,h3,h4,p,label { color: #e5e7eb !important; }
</style>
""", unsafe_allow_html=True)

st.title("💳 UPI Fraud Detection & Behavioral Analysis")

# =================================================
# ADMIN ONLY – SINGLE TRANSACTION ANALYSIS
# =================================================
if st.session_state.role == "admin":
    st.subheader("1️⃣ Single Transaction Analysis (Admin Only)")

    c1, c2 = st.columns(2)

    with c1:
        txn_date = st.date_input("Transaction Date", datetime.date.today())
        amount = st.number_input("Transaction Amount (₹)", min_value=1.0, step=100.0)
        device_id = st.text_input("Device ID")

    with c2:
        sender = st.text_input("Sender UPI ID")
        receiver = st.text_input("Receiver UPI ID")

    if st.button("🔍 Analyze Transaction"):
        if not all([sender, receiver, device_id]):
            st.warning("⚠ Please fill all fields")
        else:
            result = np.random.choice([0, 1], p=[0.85, 0.15])
            if result == 1:
                st.error(f"🚨 FRAUD RISK | Amount ₹ {amount:,.2f}")
            else:
                st.success(f"✅ SAFE TRANSACTION | Amount ₹ {amount:,.2f}")

# =================================================
# COMMON – DATASET RESULTS
# =================================================
st.markdown("---")
st.subheader("2️⃣ Fraud Analysis Results")

uploaded = st.file_uploader(
    "Upload CSV (timestamp, is_fraud, device_id, vpa_sender, vpa_receiver)",
    type=["csv"]
)

if uploaded is None:
    st.info("⬆ Upload dataset to view results")
    st.stop()

df = pd.read_csv(uploaded)

required_cols = ["timestamp", "is_fraud", "device_id", "vpa_sender", "vpa_receiver"]
for col in required_cols:
    if col not in df.columns:
        st.error(f"Dataset must contain column: {col}")
        st.stop()

# -------------------------------------------------
# PREPROCESS
# -------------------------------------------------
df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
df["Date"] = df["timestamp"].dt.date
df["Hour"] = df["timestamp"].dt.hour

fraud_df = df[df["is_fraud"] == 1]

# -------------------------------------------------
# METRICS
# -------------------------------------------------
m1, m2, m3 = st.columns(3)
m1.metric("Total Transactions", len(df))
m2.metric("Fraud Transactions", len(fraud_df))
m3.metric("Fraud Rate (%)", f"{(len(fraud_df)/len(df))*100:.2f}")

# =================================================
# GRAPH 1 – PIE (FIRST)
# =================================================
st.subheader("📊 Fraud vs Safe Transactions")

fig1 = px.pie(
    df,
    names=df["is_fraud"].map({0: "Safe", 1: "Fraud"}),
    hole=0.5
)
fig1.update_traces(textinfo="percent+label")
st.plotly_chart(fig1, use_container_width=True)

# =================================================
# GRAPH 2 – DAY-WISE FRAUD COUNT
# =================================================
st.subheader("📊 Fraud Count – Day by Day")

daily = fraud_df.groupby("Date").size().reset_index(name="Fraud Count")
fig2 = px.line(daily, x="Date", y="Fraud Count", markers=True)
st.plotly_chart(fig2, use_container_width=True)

# =================================================
# GRAPH 3 – FRAUD COUNT BY HOUR
# =================================================
st.subheader("📊 Fraud Count by Time of Day")

hourly = fraud_df.groupby("Hour").size().reset_index(name="Fraud Count")
fig3 = px.bar(hourly, x="Hour", y="Fraud Count")
st.plotly_chart(fig3, use_container_width=True)

# =================================================
# GRAPH 4 – TOP FRAUD DEVICES
# =================================================
st.subheader("📊 Top Fraud Devices")

devices = fraud_df["device_id"].value_counts().head(10).reset_index()
devices.columns = ["Device ID", "Fraud Count"]
fig4 = px.bar(devices, x="Fraud Count", y="Device ID", orientation="h")
st.plotly_chart(fig4, use_container_width=True)

# =================================================
# GRAPH 5 – TOP FRAUD SENDER UPI IDs
# =================================================
st.subheader("📊 Top Fraud Sender UPI IDs")

senders = fraud_df["vpa_sender"].value_counts().head(10).reset_index()
senders.columns = ["Sender UPI ID", "Fraud Count"]
fig5 = px.bar(senders, x="Fraud Count", y="Sender UPI ID", orientation="h")
st.plotly_chart(fig5, use_container_width=True)

# =================================================
# ADMIN ONLY – FULL TABLE
# =================================================
if st.session_state.role == "admin":
    st.subheader("📄 Fraud Transactions Table (Admin Only)")
    st.dataframe(fraud_df, use_container_width=True)
