"""
EscaLert User Dashboard with NLP and Auto-Alerts
Filename: user_dashboard.py
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta
import random
import re
from textblob import TextBlob
import json

# =========================================================
# SETTINGS MANAGEMENT
# =========================================================
def load_user_settings(username):
    """Load user notification settings"""
    try:
        with open(f"settings_{username}.json", "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {
            "teams_enabled": False,
            "teams_webhook": "",
            "email_enabled": False,
            "email_address": "",
            "alert_triggers": {
                "critical_cases": True,
                "irate_customers": True,
                "sla_breach": True,
                "high_risk_nlp": True
            },
            "alert_thresholds": {
                "irate_score": 50,
                "sla_percentage": 80
            }
        }

def save_user_settings(username, settings):
    """Save user notification settings"""
    try:
        with open(f"settings_{username}.json", "w") as f:
            json.dump(settings, f, indent=4)
        return True
    except Exception as e:
        st.error(f"Error saving settings: {e}")
        return False

# =========================================================
# NLP FUNCTIONS
# =========================================================
def analyze_sentiment_advanced(text):
    """Advanced sentiment analysis using TextBlob NLP"""
    blob = TextBlob(text)
    return {
        'polarity': blob.sentiment.polarity,
        'subjectivity': blob.sentiment.subjectivity
    }

def detect_emotions(text):
    """Detect specific emotions in text"""
    text_lower = text.lower()
    emotions = {
        'anger': ['angry', 'furious', 'outraged', 'mad', 'irate'],
        'frustration': ['frustrated', 'annoyed', 'fed up', 'sick of'],
        'threat': ['lawsuit', 'lawyer', 'sue', 'legal action'],
        'urgency': ['urgent', 'asap', 'immediately', 'emergency', 'critical']
    }
    
    detected = {}
    for emotion, keywords in emotions.items():
        matches = [kw for kw in keywords if kw in text_lower]
        if matches:
            detected[emotion] = matches
    return detected

def calculate_irate_score_nlp(text):
    """Calculate irate score using NLP"""
    sentiment = analyze_sentiment_advanced(text)
    emotions = detect_emotions(text)
    
    # Calculate scores
    sentiment_score = max(0, -sentiment['polarity'] * 40)
    emotion_weights = {'anger': 10, 'frustration': 7, 'threat': 8, 'urgency': 2}
    emotion_score = min(sum(emotion_weights.get(e, 0) for e in emotions.keys()), 30)
    
    # Check patterns
    pattern_score = 0
    if len(re.findall(r'[!?]{2,}', text)) > 0:
        pattern_score += 5
    if len(re.findall(r'\b[A-Z]{3,}\b', text)) > 2:
        pattern_score += 8
    
    total_score = sentiment_score + emotion_score + pattern_score
    
    # Determine severity
    if total_score >= 70:
        severity, risk_level = "Critical - High Risk", 4
    elif total_score >= 50:
        severity, risk_level = "High Risk", 3
    elif total_score >= 30:
        severity, risk_level = "Medium Risk", 2
    elif total_score >= 15:
        severity, risk_level = "Low Risk", 1
    else:
        severity, risk_level = "Normal", 0
    
    return {
        'is_irate': total_score >= 15,
        'irate_score': round(total_score, 1),
        'risk_level': risk_level,
        'severity': severity,
        'sentiment_polarity': round(sentiment['polarity'], 3),
        'detected_emotions': emotions,
        'sentiment_label': 'Negative' if sentiment['polarity'] < -0.1 else 'Positive' if sentiment['polarity'] > 0.1 else 'Neutral'
    }

# =========================================================
# DATA GENERATOR
# =========================================================
def generate_user_cases(username):
    """Generate cases with NLP analysis"""
    random.seed(hash(username))
    
    names = ["Alice", "Bob", "Charlie", "Dana", "Eli", "Fiona"]
    issues = [
        "Waiting for update, please respond soon.",
        "This is UNACCEPTABLE!!! I've been waiting for 3 DAYS!!!",
        "Very disappointed with the service.",
        "URGENT - System down! Need help NOW!!!",
        "I am FURIOUS with your service!",
        "Thanks for your help.",
        "Getting really frustrated here.",
        "I want to speak to a manager RIGHT NOW!!!",
        "DISGUSTED! I will contact my lawyer!",
        "Happy with the recent fix!"
    ]
    
    data = []
    for i in range(1, 21):
        msg = random.choice(issues)
        nlp = calculate_irate_score_nlp(msg)
        
        if nlp['irate_score'] >= 70:
            priority = "Critical"
            sla = random.randint(80, 98)
        elif nlp['irate_score'] >= 50:
            priority = random.choice(["High", "Critical"])
            sla = random.randint(70, 92)
        else:
            priority = random.choice(["Low", "Medium", "High"])
            sla = random.randint(45, 98)
        
        status = random.choice(["Open", "In Progress", "Resolved"])
        
        data.append({
            "Case ID": f"C-{2000+i}",
            "Customer": random.choice(names),
            "Message": msg,
            "Priority": priority,
            "SLA Progress (%)": sla,
            "SLA Hours Remaining": round((100 - sla) / 100 * 48, 1),
            "Status": status,
            "Is Escalated": priority in ["High", "Critical"] or sla > 85,
            "Is Critical": priority == "Critical" or nlp['irate_score'] >= 60,
            "Is Irate": nlp['is_irate'],
            "Irate Score": nlp['irate_score'],
            "Risk Level": nlp['risk_level'],
            "Severity": nlp['severity'],
            "Sentiment": nlp['sentiment_label'],
            "Sentiment Score": nlp['sentiment_polarity'],
            "Date Opened": (datetime.now() - timedelta(days=random.randint(0, 7))).strftime("%Y-%m-%d %H:%M")
        })
    
    return pd.DataFrame(data)

# =========================================================
# NOTIFICATION SETTINGS PAGE
# =========================================================
def show_notification_settings(username):
    """Display notification settings page"""
    st.title("⚙️ Notification Settings")
    st.caption("Configure auto-alerts for Microsoft Teams and Outlook")
    
    settings = load_user_settings(username)
    
    st.divider()
    
    # Teams Configuration
    st.subheader("📢 Microsoft Teams Alerts")
    col1, col2 = st.columns([1, 3])
    
    with col1:
        teams_enabled = st.toggle("Enable Teams", value=settings["teams_enabled"])
    with col2:
        teams_webhook = st.text_input(
            "Teams Webhook URL",
            value=settings["teams_webhook"],
            placeholder="https://outlook.office.com/webhook/...",
            disabled=not teams_enabled
        )
    
    with st.expander("📘 How to get Teams Webhook"):
        st.markdown("""
        1. Open Microsoft Teams
        2. Go to channel → ••• → Connectors
        3. Add **Incoming Webhook**
        4. Name it "EscaLert" and copy URL
        """)
    
    st.divider()
    
    # Email Configuration
    st.subheader("📧 Email Alerts")
    col1, col2 = st.columns([1, 3])
    
    with col1:
        email_enabled = st.toggle("Enable Email", value=settings["email_enabled"])
    with col2:
        email_address = st.text_input(
            "Email Address",
            value=settings["email_address"],
            placeholder="your.email@company.com",
            disabled=not email_enabled
        )
    
    st.divider()
    
    # Alert Triggers
    st.subheader("🎯 Alert Triggers")
    col1, col2 = st.columns(2)
    
    with col1:
        trigger_critical = st.checkbox("Critical Cases", value=settings["alert_triggers"]["critical_cases"])
        trigger_irate = st.checkbox("Irate Customers", value=settings["alert_triggers"]["irate_customers"])
    with col2:
        trigger_sla = st.checkbox("SLA Breach Risk", value=settings["alert_triggers"]["sla_breach"])
        trigger_nlp = st.checkbox("High Risk NLP", value=settings["alert_triggers"]["high_risk_nlp"])
    
    st.divider()
    
    # Thresholds
    st.subheader("📊 Alert Thresholds")
    col1, col2 = st.columns(2)
    
    with col1:
        irate_threshold = st.slider("Irate Score", 0, 100, settings["alert_thresholds"]["irate_score"])
    with col2:
        sla_threshold = st.slider("SLA %", 50, 100, settings["alert_thresholds"]["sla_percentage"])
    
    st.divider()
    
    # Save Button
    if st.button("💾 Save Settings", type="primary"):
        new_settings = {
            "teams_enabled": teams_enabled,
            "teams_webhook": teams_webhook,
            "email_enabled": email_enabled,
            "email_address": email_address,
            "alert_triggers": {
                "critical_cases": trigger_critical,
                "irate_customers": trigger_irate,
                "sla_breach": trigger_sla,
                "high_risk_nlp": trigger_nlp
            },
            "alert_thresholds": {
                "irate_score": irate_threshold,
                "sla_percentage": sla_threshold
            }
        }
        
        if save_user_settings(username, new_settings):
            st.success("✅ Settings saved!")
            st.balloons()

# =========================================================
# USER DASHBOARD
# =========================================================
def show_user_dashboard(username):
    """Main user dashboard"""
    st.title(f"👤 Welcome, {username}!")
    st.caption("🤖 AI-Powered Dashboard with NLP")
    
    df = generate_user_cases(username)
    df_active = df[df["Status"].isin(["Open", "In Progress"])]
    
    # Alert Cards
    st.divider()
    st.subheader("🚨 Your Active Alerts")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("🔺 Escalated", len(df_active[df_active["Is Escalated"]]))
    with col2:
        st.metric("⚠️ Critical", len(df_active[df_active["Is Critical"]]))
    with col3:
        st.metric("😡 Irate", len(df_active[df_active["Is Irate"]]))
    with col4:
        st.metric("⏰ SLA Risk", len(df_active[df_active["SLA Progress (%)"] > 80]))
    
    # Irate Customer Section
    st.divider()
    st.subheader("🤖 NLP-Detected Irate Customers")
    
    irate_cases = df_active[df_active["Is Irate"] == True].sort_values("Irate Score", ascending=False)
    
    if len(irate_cases) > 0:
        st.error(f"⚠️ {len(irate_cases)} customers with negative sentiment detected!")
        
        # Visualizations
        col1, col2 = st.columns(2)
        
        with col1:
            severity_counts = irate_cases["Severity"].value_counts().reset_index()
            severity_counts.columns = ["Severity", "Count"]
            fig = px.bar(severity_counts, x="Severity", y="Count", title="Risk Distribution")
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig2 = px.scatter(irate_cases, x="Sentiment Score", y="Irate Score", 
                            size="SLA Progress (%)", color="Risk Level",
                            title="Sentiment vs Irate Score")
            st.plotly_chart(fig2, use_container_width=True)
        
        # Case Details
        st.subheader("🔥 Irate Case Details")
        for _, case in irate_cases.iterrows():
            risk_icon = {4: "🔴", 3: "🟠", 2: "🟡", 1: "🟢", 0: "⚪"}
            
            with st.expander(f"{risk_icon[case['Risk Level']]} {case['Case ID']} - {case['Customer']} | Score: {case['Irate Score']:.1f}/100"):
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.warning(case['Message'])
                    st.write(f"**Sentiment:** {case['Sentiment']} ({case['Sentiment Score']:.2f})")
                
                with col2:
                    st.write(f"**Risk:** {case['Severity']}")
                    st.write(f"**Priority:** {case['Priority']}")
                    st.write(f"**SLA:** {case['SLA Progress (%)']}%")
                
                # Recommendations
                if case['Risk Level'] >= 4:
                    st.error("**Action:** Escalate to senior management immediately!")
                elif case['Risk Level'] == 3:
                    st.warning("**Action:** Manager intervention required")
                else:
                    st.info("**Action:** Respond with empathy and timeline")
    else:
        st.success("✅ No irate customers detected!")
    
    # Critical Cases
    st.divider()
    st.subheader("⚠️ Critical Cases")
    
    critical = df_active[df_active["Is Critical"] == True]
    if len(critical) > 0:
        for _, case in critical.iterrows():
            with st.container():
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.error(f"**{case['Case ID']}** - {case['Customer']}")
                    st.write(case['Message'])
                with col2:
                    st.write(f"**Priority:** {case['Priority']}")
                    st.write(f"**SLA:** {case['SLA Progress (%)']}%")
                st.divider()
    else:
        st.success("✅ No critical cases!")
    
    # SLA Alerts
    st.divider()
    st.subheader("⏰ SLA Risk Cases")
    
    sla_risk = df_active[df_active["SLA Progress (%)"] > 80].sort_values("SLA Progress (%)", ascending=False)
    if len(sla_risk) > 0:
        fig = px.bar(sla_risk, x="Case ID", y="SLA Progress (%)", 
                    color="Irate Score", title="Cases Near SLA Breach")
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(sla_risk[["Case ID", "Customer", "Priority", "SLA Progress (%)", "Status"]], 
                    use_container_width=True, hide_index=True)
    else:
        st.success("✅ All cases within SLA!")
    
    # Complete Case List
    st.divider()
    st.subheader("📋 All Your Cases")
    
    st.dataframe(df[["Case ID", "Customer", "Message", "Priority", "Status", 
                    "Sentiment", "Irate Score", "SLA Progress (%)", "Date Opened"]], 
                use_container_width=True, hide_index=True)
    
    st.download_button(
        "📥 Download CSV",
        data=df.to_csv(index=False).encode('utf-8'),
        file_name=f"cases_{username}_{datetime.now().strftime('%Y%m%d')}.csv",
        mime="text/csv"
    )