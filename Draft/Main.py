import streamlit as st
import pandas as pd
import plotly.express as px
from textblob import TextBlob
import random
import datetime as dt
from data_manager import load_data

# =========================================================
# SENTIMENT ANALYSIS
# =========================================================
def analyze_sentiment(text):
    blob = TextBlob(text)
    polarity = blob.sentiment.polarity
    if polarity > 0.1:
        return "Positive"
    elif polarity < -0.1:
        return "Negative"
    else:
        return "Neutral"

# =========================================================
# DEMO DATA GENERATOR
# =========================================================
def generate_demo_data():
    random.seed(42)
    names = ["Alice", "Bob", "Charlie", "Dana", "Eli", "Fiona", "George", "Hannah", "Ian", "Julia", "Kevin", "Lana", "Mika", "Nathan", "Olivia", "Paula", "Quinn", "Rex", "Sara", "Tom"]
    issues = [
        "Waiting for update, please respond soon.",
        "App keeps crashing, need help.",
        "Still unresolved after multiple attempts.",
        "Slow service today.",
        "Happy with the recent fix!",
        "Can you check on my follow-up?",
        "Patch didn't work, issue persists.",
        "Customer is irate about delays.",
        "Escalate to backend team for investigation.",
        "Thanks for quick resolution."
    ]

    data = []
    for i in range(1, 41):
        msg = random.choice(issues)
        sentiment = analyze_sentiment(msg)
        temp = "Cool" if sentiment == "Positive" else ("Warm" if sentiment == "Neutral" else "Hot")
        sla_progress = random.randint(40, 100)
        status = "Open" if sla_progress < 100 else "Closed"
        follow_up = "Yes" if "follow" in msg.lower() or "irate" in msg.lower() else "No"
        date_opened = dt.date.today() - dt.timedelta(days=random.randint(1, 10))
        data.append({
            "Case ID": f"C-{1000+i}",
            "Customer": random.choice(names),
            "Message": msg,
            "Sentiment": sentiment,
            "Customer Temperature": temp,
            "SLA Progress (%)": sla_progress,
            "Status": status,
            "Follow-Up Required": follow_up,
            "Date Opened": date_opened
        })
    return pd.DataFrame(data)

# =========================================================
# MAIN DASHBOARD
# =========================================================
def main():
    st.set_page_config(page_title="EscaLert – AI Service Dashboard", layout="wide")
    st.title("📊 EscaLert – AI Service Operations Dashboard")
    st.caption("A proactive alerting and customer monitoring solution for SLA, Sentiment, and Case Management.")

    df = generate_demo_data()

    # =========================================================
    # FILTERS
    # =========================================================
    st.sidebar.header("🔍 Filters")
    sentiment_filter = st.sidebar.multiselect("Filter by Sentiment", options=df["Sentiment"].unique(), default=df["Sentiment"].unique())
    status_filter = st.sidebar.multiselect("Filter by Status", options=df["Status"].unique(), default=["Open"])
    df_filtered = df[(df["Sentiment"].isin(sentiment_filter)) & (df["Status"].isin(status_filter))]

    # =========================================================
    # SUMMARY CARDS
    # =========================================================
    st.divider()
    st.subheader("📈 Key Metrics")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Open Cases", len(df_filtered[df_filtered["Status"] == "Open"]))
    col2.metric("Closed Cases", len(df_filtered[df_filtered["Status"] == "Closed"]))
    col3.metric("Follow-Up Needed", len(df_filtered[df_filtered["Follow-Up Required"] == "Yes"]))
    avg_sla = round(df_filtered["SLA Progress (%)"].mean(), 1)
    col4.metric("Avg SLA Progress", f"{avg_sla}%")

    # =========================================================
    # GRAPH 1: SLA PERFORMANCE
    # =========================================================
    st.divider()
    st.subheader("📊 SLA Performance Overview")
    fig_sla = px.histogram(
        df_filtered,
        x="SLA Progress (%)",
        nbins=10,
        title="SLA Progress Distribution",
        color="Status",
        color_discrete_sequence=["#FF6961", "#77DD77"]
    )
    fig_sla.update_layout(xaxis_title="SLA Progress (%)", yaxis_title="Case Count", bargap=0.2)
    st.plotly_chart(fig_sla, use_container_width=True)

    # =========================================================
    # GRAPH 2: CUSTOMER TEMPERATURE DISTRIBUTION
    # =========================================================
    st.subheader("🌡️ Customer Temperature Breakdown")
    temp_counts = df_filtered["Customer Temperature"].value_counts().reset_index()
    temp_counts.columns = ["Temperature", "Count"]
    fig_temp = px.pie(temp_counts, values="Count", names="Temperature",
                      color="Temperature",
                      color_discrete_map={"Cool": "#77DD77", "Warm": "#FFD166", "Hot": "#FF6961"},
                      title="Customer Temperature Distribution")
    st.plotly_chart(fig_temp, use_container_width=True)

    # =========================================================
    # GRAPH 3: CASE STATUS TIMELINE
    # =========================================================
    st.subheader("📅 Case Updates Over Time")
    daily_cases = df_filtered.groupby("Date Opened").size().reset_index(name="Cases Opened")
    fig_time = px.line(daily_cases, x="Date Opened", y="Cases Opened", title="Cases Opened per Day", markers=True)
    st.plotly_chart(fig_time, use_container_width=True)

    # =========================================================
    # CASE TABLE
    # =========================================================
    st.divider()
    st.subheader("🧾 Detailed Case List")
    st.dataframe(df_filtered[["Case ID", "Customer", "Message", "Sentiment", "Customer Temperature", "SLA Progress (%)", "Follow-Up Required", "Status"]],
                 use_container_width=True)

if __name__ == "__main__":
    main()
