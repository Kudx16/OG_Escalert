import pandas as pd
import datetime as dt
import random
from textblob import TextBlob

# =========================================================
# SENTIMENT FUNCTION
# =========================================================
def analyze_sentiment(text):
    from textblob import TextBlob
    blob = TextBlob(text)
    polarity = blob.sentiment.polarity
    if polarity > 0.1:
        return "Positive"
    elif polarity < -0.1:
        return "Negative"
    else:
        return "Neutral"

# =========================================================
# LOAD OR GENERATE DATA
# =========================================================
def load_data():
    try:
        df = pd.read_csv("data/cases.csv")
    except FileNotFoundError:
        df = generate_demo_data()
        save_data(df)
    return df

def save_data(df):
    df.to_csv("data/cases.csv", index=False)

# =========================================================
# DEMO DATA CREATOR
# =========================================================
def generate_demo_data():
    random.seed(42)
    names = ["Alice","Bob","Charlie","Dana","Eli","Fiona","George","Hannah","Ian","Julia",
             "Kevin","Lana","Mika","Nathan","Olivia","Paula","Quinn","Rex","Sara","Tom"]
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
