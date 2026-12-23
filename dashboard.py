import streamlit as st
import pandas as pd
import os
import plotly.express as px
st.set_page_config(
    page_title="Smart Expense Dashboard",
    page_icon="💰",
    layout="wide"
)

st.title("💰 Smart Expense Dashboard")
st.subheader("Manage and analyze your spending")

# Load expense data
if os.path.exists("expenses.csv"):
    df = pd.read_csv("expenses.csv")
else:
    df = pd.DataFrame(
        columns=["category", "amount", "description"]
    )

# Add expense
st.header("Add New Expense")

with st.form("expense_form"):
    category = st.selectbox(
        "Category",
        ["Food", "Travel", "Education", "Shopping", "Other"]
    )

    amount = st.number_input(
        "Amount (₹)",
        min_value=0.0,
        step=10.0
    )

    description = st.text_input("Description")

    submit = st.form_submit_button("Add Expense")

    if submit and amount > 0:
        new_expense = pd.DataFrame([{
            "category": category,
            "amount": amount,
            "description": description,
            "date":
        pd.Timestamp.today().strftime("%Y-%m-%d")

        }])

        df = pd.concat([df, new_expense], ignore_index=True)
        df.to_csv("expenses.csv", index=False)

        st.success("Expense added successfully!")
        st.rerun()

# Dashboard summary
st.header("Expense Summary")

if not df.empty:
    total = df["amount"].sum()
    count = len(df)

    col1, col2 = st.columns(2)

    col1.metric("Total Spending", f"₹{total:.2f}")
    col2.metric("Total Transactions", count)
    st.header("Your Expenses")
    st.dataframe(df, use_container_width=True)

    st.header("Category-wise Spending")

    chart_data = df.groupby("category", as_index=False)["amount"].sum()

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Spending Bar Chart")
        st.bar_chart(chart_data.set_index("category")["amount"])

    with col2:
        st.subheader("Spending Pie Chart")
        fig = px.pie(
            chart_data,
            values="amount",
            names="category",
            hole=0.4
        )
        st.plotly_chart(fig, use_container_width=True)   

else:
    st.info("No expenses available. Add your first expense!")

# Monthly Expense Analysis
st.divider()
st.header("📅 Monthly Expense Analysis")

if not df.empty and "date" in df.columns:

    monthly_df = df.copy()

    monthly_df["date"] = pd.to_datetime(
        monthly_df["date"], errors="coerce"
    )

    monthly_df = monthly_df.dropna(subset=["date"])

    if not monthly_df.empty:

        monthly_df["month"] = (
            monthly_df["date"].dt.to_period("M").astype(str)
        )

        monthly_summary = (
            monthly_df.groupby("month", as_index=False)["amount"]
            .sum()
        )

        st.subheader("Your Monthly Spending")

        fig_monthly = px.bar(
            monthly_summary,
            x="month",
            y="amount",
            title="Monthly Expense Overview",
            labels={
                "month": "Month",
                "amount": "Total Spending (₹)"
            },
            color="amount"
        )

        st.plotly_chart(
            fig_monthly,
            use_container_width=True
        )

        st.subheader("Monthly Spending Details")

        st.dataframe(
            monthly_summary,
            use_container_width=True
        )

    else:
        st.info("No valid expense dates found.")

else:
    st.info("Add expenses with dates to see monthly analysis.")    

# Monthly Budget Tracker
st.divider()
st.header("💰 Monthly Budget Tracker")

monthly_budget = st.number_input(
    "Set Your Monthly Budget (₹)",
    min_value=0.0,
    value=5000.0,
    step=500.0
)

if "date" in df.columns and not df.empty:

    budget_df = df.copy()
    budget_df["date"] = pd.to_datetime(
        budget_df["date"], errors="coerce"
    )

    current_month = pd.Timestamp.today().to_period("M")

    current_expenses = budget_df[
        budget_df["date"].dt.to_period("M") == current_month
    ]["amount"].sum()

    remaining = monthly_budget - current_expenses

    st.metric("Monthly Budget", f"₹{monthly_budget:,.2f}")
    st.metric("Spent This Month", f"₹{current_expenses:,.2f}")
    st.metric("Remaining Budget", f"₹{remaining:,.2f}")

    if remaining >= 0:
        st.success("You are within your monthly budget!")
    else:
        st.warning("You have exceeded your monthly budget!")

else:
    st.info("Add expenses to start tracking your budget.")    