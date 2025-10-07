import streamlit as st
from datetime import datetime, timedelta
import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from textblob import TextBlob  # simple sentiment analyzer | eto ung nag papagana sa language 

# -----------------------------
# Basic User Database
# -----------------------------
USERS = {
    "admin": {"password": "admin123", "role": "Administrator"},
    "Kaven": {"password": "1", "role": "Engineer"},
    "manager": {"password": "mgr123", "role": "Manager"},
}

# Initialize session state
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "user" not in st.session_state:
    st.session_state.user = None
if "role" not in st.session_state:
    st.session_state.role = None

# -----------------------------
# Sample Data
# -----------------------------
sla_policies = [
    {"type": "Standard", "timeframe": "24 hours", "status": "Active"},
    {"type": "Premium", "timeframe": "8 hours", "status": "Active"},
    {"type": "VIP", "timeframe": "4 hours", "status": "Active"},
]

cases = [
    {"case_number": "CAS-001-2024", "priority": "High", "customer": "Acme Corp",
     "engineer": "John Smith", "created_date": datetime.now() - timedelta(hours=2),
     "sla_status": "In Progress"},
    {"case_number": "CAS-002-2024", "priority": "Critical", "customer": "TechStart Inc",
     "engineer": "Sarah Johnson", "created_date": datetime.now() - timedelta(hours=20),
     "sla_status": "Nearing Non-compliance"},
    {"case_number": "CAS-003-2024", "priority": "Medium", "customer": "Global Services",
     "engineer": "Mike Davis", "created_date": datetime.now() - timedelta(hours=30),
     "sla_status": "Non-compliant"},
    {"case_number": "CAS-004-2024", "priority": "Critical", "customer": "NetCorp",
     "engineer": "John Smith", "created_date": datetime.now() - timedelta(hours=1),
     "sla_status": "In Progress"},
]

# -----------------------------
# Main App Layout
# -----------------------------
def main():
    st.set_page_config(page_title="D365 SLA Manager", layout="wide")
    st.title("💼 Escalert")

    if not check_login():
        st.subheader("🔐 Please log in to continue")
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        st.button("Login", on_click=login, args=(username, password))
        st.info("Default users: `admin`, `engineer1`, `manager`")
        st.caption("Passwords: admin123, eng123, mgr123")
        return

    # Logged-in layout
    st.sidebar.title("Navigation")
    page = st.sidebar.radio("Go to", [
        "👤 User Dashboard",
#        "⚙️ Step 1: D365 Configuration",
#        "📁 Step 2: Data Fields",
#        "🔗 Step 3: Power Automate",
        "📊 SLA Dashboard",
        "😡 Customer Sentiment Dashboard",
    ])
    st.sidebar.button("Logout", on_click=logout)

    if page == "👤 User Dashboard":
        user_dashboard()
    elif page == "⚙️ Step 1: D365 Configuration":
        step1_page()
    elif page == "📁 Step 2: Data Fields":
        step2_page()
    elif page == "🔗 Step 3: Power Automate":
        step3_page()
    elif page == "📊 SLA Dashboard":
        dashboard_page()
    elif page == "😡 Customer Sentiment Dashboard":
        sentiment_dashboard()

# -----------------------------
# Authentication Functions
# -----------------------------
def check_login():
    """
    Checks if the user is currently logged in by accessing the session state.

    Returns:
        bool: True if user is logged in, False otherwise. Value is retrieved from st.session_state.logged_in
    """
    return st.session_state.logged_in

def login(username, password):
    if username in USERS and USERS[username]["password"] == password:
        st.session_state.logged_in = True
        st.session_state.username = username
        st.session_state.role = USERS[username]["role"]
        return True
    return False

def logout():
    st.session_state.logged_in = False
    st.session_state.user = None
    st.session_state.role = None

# -----------------------------
# Pages
# -----------------------------
def user_dashboard():
    st.header(f"👤 User Dashboard — {st.session_state.username}")
    st.write(f"**Role:** {st.session_state.role}")
    st.markdown("---")

    # Filter cases for this user (simulate ownership)
    user_cases = [c for c in cases if st.session_state.username.lower() in c["engineer"].lower()] or cases

    # KPI Metrics
    total = len(user_cases)
    critical = sum(c["priority"] == "Critical" for c in user_cases)
    nearing = sum(c["sla_status"] == "Nearing Non-compliance" for c in user_cases)
    non_compliant = sum(c["sla_status"] == "Non-compliant" for c in user_cases)

    st.subheader("📈 Summary Overview")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Cases", total)
    col2.metric("Critical Cases", critical)
    col3.metric("SLA Nearing Violation", nearing)
    col4.metric("Non-Compliant", non_compliant)

    # Critical Cases Section
    st.markdown("### 🚨 Critical Cases")
    critical_cases = [c for c in user_cases if c["priority"] == "Critical"]
    if critical_cases:
        st.dataframe(critical_cases, use_container_width=True)
    else:
        st.info("No active critical cases assigned.")

    # SLA Alerts Section
    st.markdown("### ⏰ SLA Alerts")
    sla_alerts = [c for c in user_cases if c["sla_status"] in ["Nearing Non-compliance", "Non-compliant"]]
    if sla_alerts:
        for alert in sla_alerts:
            color = "🟠" if alert["sla_status"] == "Nearing Non-compliance" else "🔴"
            st.markdown(f"{color} **{alert['case_number']}** — {alert['customer']} | Status: **{alert['sla_status']}** | Engineer: {alert['engineer']}")
# Move the customer sentiment dashboard code to its own function
def sentiment_dashboard():
    st.title("😡 Customer Sentiment & Follow-Up Dashboard")
    st.markdown("Monitor irate customer messages and follow-up requests in real time.")

    # --- Sample Data ---
    data = [
        ("CAS-1010", "TechNova Inc", "Critical", "This is unacceptable! We've been waiting for days and no one has responded!"),
        ("CAS-1011", "SmartLink Ltd", "High", "Your support team is completely ignoring our issue. Very disappointed!"),
        ("CAS-1012", "PixelEdge", "Medium", "Please provide an update soon. We’re getting worried."),
        ("CAS-1013", "CloudEase", "Low", "Thanks for the help earlier, just checking in again."),
        ("CAS-1014", "DataGenix Inc", "Critical", "This problem has caused major downtime — this is ridiculous!"),
        ("CAS-1015", "NeoCorp", "Medium", "Please follow up on our previous ticket — we still need assistance."),
    ]

    df = pd.DataFrame(data, columns=["Case Number", "Customer", "Priority", "Customer Message"])

    # --- Sentiment Detection Function ---
    def detect_irate(message):
        analysis = TextBlob(message)
        polarity = analysis.sentiment.polarity
        if polarity < -0.3:
            return "😡 Irate"
        elif polarity < 0:
            return "😕 Slightly Negative"
        elif polarity > 0.3:
            return "😊 Positive"
        else:
            return "😐 Neutral"

    df["Sentiment"] = df["Customer Message"].apply(detect_irate)

    # --- Tag follow-up requests (simple keyword search) ---
    df["Follow-up Request"] = df["Customer Message"].str.contains("follow up|follow-up|update", case=False)

    # --- Display summary statistics ---
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Cases", len(df))
    with col2:
        st.metric("Irate Customers", sum(df["Sentiment"] == "😡 Irate"))
    with col3:
        st.metric("Follow-Up Requests", sum(df["Follow-up Request"]))

    st.divider()

    # --- Filter options ---
    view = st.radio("Select View:", ["All Cases", "Irate Customers Only", "Follow-Up Requests"])

    if view == "Irate Customers Only":
        df_view = df[df["Sentiment"] == "😡 Irate"]
    elif view == "Follow-Up Requests":
        df_view = df[df["Follow-up Request"]]
    else:
        df_view = df

    # --- Color highlight function ---
    def highlight_irate(row):
        color = ""
        if row["Sentiment"] == "😡 Irate":
            color = "background-color: #ffcccc;"  # light red
        elif row["Follow-up Request"]:
            color = "background-color: #fff2cc;"  # light yellow
        return [color] * len(row)

    st.subheader("📋 Case List")
    st.dataframe(df_view.style.apply(highlight_irate, axis=1), use_container_width=True)
    st.divider()

    # --- Generate Alert Buttons ---
    st.subheader("⚙️ Generate Communication Templates")

    colA, colB = st.columns(2)

    with colA:
        if st.button("📧 Generate Alert Email Template"):
            st.code(
                """Subject: SLA Breach Alert – Immediate Action Required
Hi Team,

The following cases are at risk or have breached SLA:
- CAS-1010 (TechNova Inc)
- CAS-1014 (DataGenix Inc)

Please prioritize resolution and update the customer immediately.

Regards,
SLA Monitoring Bot""",
                language="text",
            )

    with colB:
        if st.button("💬 Generate Teams Chat Alert"):
            st.code(
                """@Team 🚨 SLA Alert!
Critical cases detected:
- CAS-1010 – Customer is IRATE 😡
- CAS-1014 – SLA non-compliance risk

Please review and respond ASAP!""",
                language="text",
            )

#--------------------------------------
def step1_page():
    st.header("⚙️ Step 1: Analyze Current D365 Configuration")
    st.markdown("_Navigate to: Settings > Service Management > Service Level Agreements_")
    st.table(sla_policies)

    checklist = [
        "SLA policies are active and properly configured",
        "SLA KPI Instance records are being created for new cases",
        "All SLA types have defined timeframes",
        "Power Automate connection is established"
    ]
    completed = []
    for c in checklist:
        if st.checkbox(c):
            completed.append(c)
    if len(completed) == len(checklist):
        st.success("✅ Step 1 verification complete!")

def step2_page():
    st.header("📁 Step 2: Identify Key Data Fields")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Case Entity Fields:**")
        st.markdown("- Case Number\n- Priority Level\n- Customer\n- Engineer\n- Created Date\n- SLA Status")
    with col2:
        st.markdown("**SLA KPI Instance Fields:**")
        st.markdown("- Applicable From\n- Applicable Until\n- Status\n- Warning Time\n- Failure Time")
    st.subheader("Sample Data")
    st.json({
        "case_number": "CAS-001-2024",
        "priority": "High",
        "customer": "Acme Corp",
        "engineer": "John Smith",
        "created_date": datetime.now().isoformat(),
        "sla_status": "In Progress"
    })

def step3_page():
    st.header("🔗 Step 3: Power Automate Environment Setup")
    st.markdown("""
    1. Navigate to [make.powerautomate.com](https://make.powerautomate.com)
    2. Use the same environment as D365
    3. Ensure you have 'Environment Maker' role
    4. Test a sample D365 connection
    """)
    if st.button("Test Connection"):
        st.success("✅ Connected successfully to D365!")

def dashboard_page():
    st.header("📊 SLA Performance Dashboard")

    total = len(cases)
    in_progress = sum(c["sla_status"] == "In Progress" for c in cases)
    nearing = sum(c["sla_status"] == "Nearing Non-compliance" for c in cases)
    non_compliant = sum(c["sla_status"] == "Non-compliant" for c in cases)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Cases", total)
    col2.metric("In Progress", in_progress)
    col3.metric("Nearing Non-compliance", nearing)
    col4.metric("Non-compliant", non_compliant)

    st.subheader("Active Cases")
    st.dataframe(cases)

# -----------------------------
# Run App
# -----------------------------

