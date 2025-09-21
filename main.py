import streamlit as st
import pandas as pd
from datetime import date

DATA_PATH = "data/expenses.csv"

def load_data():
    try:
        return pd.read_csv(DATA_PATH, parse_dates=["date"])
    except FileNotFoundError:
        return pd.DataFrame(columns=["date","amount","category","description","merchant","payment_method"])

def save_row(row):  
    df = load_data()
    df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)
    df.to_csv(DATA_PATH, index=False)

st.title("Personal Finance Dashboard — MVP")
with st.form("add"):
    d = st.date_input("Date", value=date.today())
    amt = st.number_input("Amount", min_value=0.0, format="%.2f")
    desc = st.text_input("Description")
    merchant = st.text_input("Merchant")
    category = st.selectbox("Category", ["Uncategorized","Food","Travel","Shopping","Bills"])
    pm = st.selectbox("Payment Method", ["card","cash","upi"])
    submitted = st.form_submit_button("Add")
    if submitted:
        save_row({"date": d, "amount": amt, "category": category, "description": desc, "merchant": merchant, "payment_method": pm})
        st.success("Saved!")
st.write(load_data().sort_values("date", ascending=False))
