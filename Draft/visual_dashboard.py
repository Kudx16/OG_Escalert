from data_manager import load_data
import matplotlib.pyplot as plt
import streamlit as st

df = load_data()

st.title("📉 EscaLert Visual Analytics")

# SLA Distribution
st.subheader("SLA Progress Distribution")
fig, ax = plt.subplots()
ax.hist(df["SLA Progress (%)"], bins=10)
st.pyplot(fig)

# Customer Temperature Pie Chart
st.subheader("Customer Temperature Breakdown")
temp_counts = df["Customer Temperature"].value_counts()
st.bar_chart(temp_counts)
