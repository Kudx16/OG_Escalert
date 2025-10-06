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
    "engineer1": {"password": "eng123", "role": "Engineer"},
    "manager": {"password": "mgr123", "role": "Manager"},
}

# -----------------------------
# Session State Helper
# -----------------------------
def check_login():
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False
    return st.session_state.logged_in

def login(username, password):
    if username in USERS and USERS[username]["password"] == password:
        st.session_state.logged_in = True
        st.session_state.username = username
        st.session_state.role = USERS[username]["role"]
        st.success(f"✅ Welcome {username}! Role: {st.session_state.role}")
    else:
        st.error("❌ Invalid username or password")

def logout():
    st.session_state.logged_in = False
    for key in ["username", "role"]:
        st.session_state.pop(key, None)
    st.info("You have been logged out.")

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
        "⚙️ Step 1: Escalert Configuration",
        "📁 Step 2: Data Fields",
        "🔗 Step 3: Power Automate",
        "📊 SLA Dashboard",
    ])
    st.sidebar.button("Logout", on_click=logout)

    if page == "👤 User Dashboard":
        user_dashboard()
    elif page == "⚙️ Step 1: Escalert Configuration":
        step1_page()
    elif page == "📁 Step 2: Data Fields":
        step2_page()
    elif page == "🔗 Step 3: Power Automate":
        step3_page()
    elif page == "📊 SLA Dashboard":
        dashboard_page()

# -----------------------------------------------------------------------------------------------------------------------------------
# -----------------------------
# Customer Sentiment Dashboard
# -----------------------------
sla_policies = [
    {"type": "Standard", "timeframe": "24 hours", "status": "Active"},
    {"type": "Premium", "timeframe": "8 hours", "status": "Active"},
    {"type": "VIP", "timeframe": "4 hours", "status": "Active"},
]

st.set_page_config(page_title="Customer Sentiment Dashboard", layout="wide")

st.title("😡 Customer Sentiment & Follow-Up Dashboard")
st.markdown("Monitor irate customer messages and follow-up requests in real time.")

# --- Customer Sentiment Dashboard ---
cases = [
    ("CAS-1010", "TechNova Inc", "Critical", "This is unacceptable! We've been waiting for days and no one has responded!"),
    ("CAS-1011", "SmartLink Ltd", "High", "Your support team is completely ignoring our issue. Very disappointed!"),
    ("CAS-1012", "PixelEdge", "Medium", "Please provide an update soon. We’re getting worried."),
    ("CAS-1013", "CloudEase", "Low", "Thanks for the help earlier, just checking in again."),
    ("CAS-1014", "DataGenix Inc", "Critical", "This problem has caused major downtime — this is ridiculous!"),
    ("CAS-1015", "NeoCorp", "Medium", "Please follow up on our previous ticket — we still need assistance."),
]

df = pd.DataFrame(cases, columns=["Case Number", "Customer", "Priority", "Customer Message"])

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
        color = "background-color: #8B0000;"  # Dark red
    elif row["Follow-up Request"]:
        color = "background-color: #ff4d01;"  # Orange
    return [color] * len(row)
#--------------------------------------------------------------------------------------------------------------------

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
    else:
        st.success("✅ No current SLA alerts!")

# ------------------------------
#  📧 Case Alert Template Section
# ------------------------------
    st.markdown("---")
    st.subheader("📢 Design Alert / Notification Templates")

    selected_case = st.selectbox(
        "Select Case to Generate Alert",
        [c["case_number"] for c in user_cases],
        index=0 if user_cases else None
    )

    selected = next((c for c in user_cases if c["case_number"] == selected_case), None)

    if selected:
        # Template generators
        def generate_email_template(case):
            return f"""
Subject: ⚠️ SLA Alert - {case['case_number']} ({case['customer']})

Dear Team,

This is an automated SLA alert for **Case {case['case_number']}** assigned to **{case['engineer']}**.

**Details:**
- Customer: {case['customer']}
- Priority: {case['priority']}
- SLA Status: {case['sla_status']}
- Created Date: {case['created_date'].strftime('%Y-%m-%d %H:%M:%S')}

**Recommended Action:**
Please review the case immediately and ensure SLA compliance. 
If nearing or exceeding SLA time, escalate to Tier 2 or management.

Thank you,  
_SLA Monitoring Bot_
"""

        def generate_teams_message(case):
            return f"""
💬 **SLA Alert Notification**

📌 Case: **{case['case_number']}**
👤 Engineer: {case['engineer']}
🏢 Customer: {case['customer']}
⚠️ Status: {case['sla_status']}
🔥 Priority: {case['priority']}

Please check this case immediately.
> Recommended: Escalate if not resolved within the next SLA timeframe.
"""

    col1, col2 = st.columns(2)

    if col1.button("📨 Generate Email Template"):
            st.code(generate_email_template(selected), language="text")

        if col2.button("💬 Generate Teams Chat Alert"):
            st.code(generate_teams_message(selected), language="markdown")


    # 🧠 Case Recommendations
st.markdown("---")
st.subheader("🧠 Case Recommendations")

def generate_recommendation(case):
        """AI-style recommendation logic"""
        hours_open = (datetime.now() - case["created_date"]).total_seconds() / 3600
        if case["priority"] == "Critical" and case["sla_status"] == "In Progress":
            return "⚠️ Escalate this critical case to Tier 2 or management immediately."
        elif case["sla_status"] == "Nearing Non-compliance":
            return "🕒 Send an update to the customer and prioritize resolution."
        elif case["sla_status"] == "Non-compliant":
            return "❌ Case has breached SLA. Review incident cause and report to manager."
        elif hours_open > 24 and case["priority"] == "High":
            return "📅 Case open for over 24 hours — consider reassigning or escalating."
        elif case["sla_status"] == "In Progress":
            return "✅ Continue monitoring; SLA currently within acceptable range."
        else:
            return "ℹ️ Review SLA target timeframes for optimization."

recommendations = [
        {"Case": c["case_number"], "Customer": c["customer"], "Recommendation": generate_recommendation(c)}
        for c in user_cases
    ]

st.table(recommendations)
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
    # ------------------------------
    # ⚙️ Teams Automation Settings
    # ------------------------------
    st.markdown("---")
    st.subheader("⚙️ Teams Automation Settings")

    # Automation toggle
    auto_teams_enabled = st.checkbox("Enable automatic Teams SLA alerts", value=False)
    webhook_url = st.text_input("Teams Webhook URL (for actual automation)", placeholder="https://outlook.office.com/webhook/...")
    
    trigger_conditions = st.multiselect(
        "Trigger Teams alert when SLA status is:",
        ["Nearing Non-compliance", "Non-compliant"],
        default=["Non-compliant"]
    )

    st.markdown("**Schedule:**")
    schedule = st.radio(
        "Choose alert frequency",
        ["Immediate on condition", "Every 1 hour", "Every 6 hours", "Daily Summary"],
        index=0
    )

    st.info("💡 Tip: Use an incoming webhook in Microsoft Teams to automate SLA alerts. "
            "For now, this will simulate alert generation without actually sending it.")

    if st.button("💬 Simulate Automated Teams Alert Now"):
        triggered_cases = [c for c in user_cases if c["sla_status"] in trigger_conditions]
        
        if triggered_cases:
            st.success(f"Simulating sending {len(triggered_cases)} Teams alerts...")
            for case in triggered_cases:
                alert_text = f"""
📢 **Automated SLA Alert**
Case: **{case['case_number']}**
Customer: {case['customer']}
Engineer: {case['engineer']}
Priority: {case['priority']}
Status: {case['sla_status']}

⚠️ This message was automatically generated based on your configuration.
"""
                st.code(alert_text, language="markdown")
        else:
            st.warning("No cases match your trigger conditions.")

#======Language watch======#
def create_customer_sentiment_dashboard(df):
    st.markdown("## 🧭 Customer Sentiment & Follow-Up Dashboard")

    # --------------------------
    # Filter setup
    # --------------------------
    st.sidebar.header("Filters")
    selected_priority = st.sidebar.selectbox("Priority", ["All", "Critical", "High", "Medium", "Low"])
    selected_status = st.sidebar.selectbox("Case Status", ["All", "Follow-Up Needed", "Customer Replied", "Resolved"])

    # --------------------------
    # Simulated data (if df not given)
    # --------------------------
    if df is None or df.empty:
        df = pd.DataFrame([
            {
                "Case Number": "CAS-1001",
                "Customer": "Bright Solutions",
                "Priority": "High",
                "Engineer": "Lara Gomez",
                "Status": "Follow-Up Needed",
                "Customer Message": "We are still waiting for an update! This is taking too long.",
                "Last Updated": datetime.now() - timedelta(hours=4)
            },
            {
                "Case Number": "CAS-1002",
                "Customer": "Innovent Corp",
                "Priority": "Medium",
                "Engineer": "John Smith",
                "Status": "Customer Replied",
                "Customer Message": "Thanks for the update, please check again next week.",
                "Last Updated": datetime.now() - timedelta(days=1)
            },
            {
                "Case Number": "CAS-1003",
                "Customer": "DataGenix Inc",
                "Priority": "Critical",
                "Engineer": "Sarah Johnson",
                "Status": "Follow-Up Needed",
                "Customer Message": "This is ridiculous. I already escalated this issue!",
                "Last Updated": datetime.now() - timedelta(hours=2)
            }
        ])

    # --------------------------
    # Apply filters
    # --------------------------
    filtered_df = df.copy()
    if selected_priority != "All":
        filtered_df = filtered_df[filtered_df["Priority"] == selected_priority]
    if selected_status != "All":
        filtered_df = filtered_df[filtered_df["Status"] == selected_status]

    # --------------------------
    # Detect Irate/Angry customers
    # --------------------------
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

    filtered_df["Sentiment"] = filtered_df["Customer Message"].apply(detect_irate)

    st.markdown("### 📞 Customer Follow-Up Requests & Sentiment Detection")
    st.dataframe(filtered_df[["Case Number", "Customer", "Priority", "Engineer", "Status", "Sentiment", "Customer Message", "Last Updated"]])

    # --------------------------
    # Irate case summary
    # --------------------------
    irate_cases = filtered_df[filtered_df["Sentiment"] == "😡 Irate"]
    if not irate_cases.empty:
        st.markdown("### ⚠️ Irate Customer Alerts")
        for _, row in irate_cases.iterrows():
            st.warning(f"**{row['Customer']}** ({row['Case Number']}) — *{row['Customer Message']}*")

    # --------------------------
    # Action buttons
    # --------------------------
    st.markdown("### 💬 Quick Actions")
    selected_case = st.selectbox("Select Case to Generate Response", filtered_df["Case Number"].tolist())

    if st.button("📧 Generate Calming Response Email"):
        st.code(f"""
Subject: Follow-Up on Your Case {selected_case}

Dear {filtered_df.loc[filtered_df['Case Number'] == selected_case, 'Customer'].values[0]},

We sincerely apologize for the inconvenience you've experienced. 
Our team is actively working on your concern and will provide an update shortly. 
Your patience is greatly appreciated.

Kind regards,  
Customer Care Team
""", language="markdown")

    if st.button("💬 Generate Teams Alert to Engineer"):
        engineer = filtered_df.loc[filtered_df['Case Number'] == selected_case, 'Engineer'].values[0]
        st.code(f"""
💬 **Teams Alert**

🔔 *New Customer Follow-Up / Irate Case Alert*

Case: {selected_case}  
Engineer: {engineer}  
Status: Follow-Up Needed

Please prioritize and respond within SLA target.
""", language="markdown")

# -----------------------------
# Run App
# -----------------------------
if __name__ == "__main__":
    main()
