
import streamlit as st
import pandas as pd
import altair as alt
from io import StringIO

st.set_page_config(page_title="Budget Analyzer", layout="wide")
st.title("💰 Budget Analyzer (No Errors Version)")

# -----------------------------
# Sample Data (always works)
# -----------------------------
SAMPLE = """Date,Category,Amount
2024-01-03,Salary,5000
2024-01-10,Groceries,-120
2024-01-12,Utilities,-60
2024-02-01,Rent,-1200
2024-02-10,Groceries,-140
2024-03-01,Rent,-1200
2024-03-25,Bonus,800
"""

# -----------------------------
# File Upload
# -----------------------------
st.sidebar.header("Upload CSV")
file = st.sidebar.file_uploader("Choose a CSV file", type="csv")
use_sample = st.sidebar.button("Use Sample Data")

if use_sample:
    df = pd.read_csv(StringIO(SAMPLE))
elif file:
    df = pd.read_csv(file)
else:
    st.info("Upload a CSV or click 'Use Sample Data'.")
    st.stop()

# -----------------------------
# Validation
# -----------------------------
required = ["Date", "Amount"]
missing = [col for col in required if col not in df.columns]

if missing:
    st.error(f"Missing required column(s): {', '.join(missing)}")
    st.stop()

df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce")

df = df.dropna(subset=["Date", "Amount"])

if "Category" not in df.columns:
    df["Category"] = "Uncategorized"

# -----------------------------
# KPIs
# -----------------------------
income = df[df.Amount > 0].Amount.sum()
expense = -df[df.Amount < 0].Amount.sum()
net = income - expense

c1, c2, c3 = st.columns(3)
c1.metric("Income", f"${income:,.2f}")
c2.metric("Expense", f"${expense:,.2f}")
c3.metric("Net", f"${net:,.2f}")

# -----------------------------
# Monthly Chart
# -----------------------------
df["Month"] = df["Date"].dt.to_period("M").dt.to_timestamp()
monthly = df.groupby("Month")["Amount"].sum().reset_index()

st.subheader("📅 Monthly Net Flow")
chart = alt.Chart(monthly).mark_bar().encode(
    x="Month:T",
    y="Amount:Q",
    tooltip=["Month", "Amount"]
)
st.altair_chart(chart, use_container_width=True)

# -----------------------------
# Category Chart
# -----------------------------
cat = df.groupby("Category")["Amount"].sum().reset_index()

st.subheader("📂 Category Breakdown")
chart2 = alt.Chart(cat).mark_bar().encode(
    x="Category:N",
    y="Amount:Q",
    tooltip=["Category", "Amount"]
)
st.altair_chart(chart2, use_container_width=True)

# -----------------------------
# Table
# -----------------------------
st.subheader("📄 Transactions")
st.dataframe(df.sort_values("Date", ascending=False))

# -----------------------------
# Download
# -----------------------------
csv = df.to_csv(index=False).encode("utf-8")
st.sidebar.download_button("Download Clean CSV", csv, "clean_budget.csv", "text/csv")
