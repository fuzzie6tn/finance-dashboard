import streamlit as st
import pandas as pd
import plotly.express as p
import json
import os
from sklearn.linear_model import LinearRegression
import numpy as np

st.set_page_config(page_title="Finance App", page_icon="💰", layout="centered")

category_file = "categories.json"

if category_file not in st.session_state:
    st.session_state.categories = {"Uncategorized": []}

if os.path.exists(category_file):  # checking if file exists using json
    with open(category_file, "r") as f:
        st.session_state.categories = json.load(f)


def train_spending_model(df):
    # 1. Prepare data for monthly prediction
    monthly_spending = (
        df[df["Debit/Credit"] == "Debit"]
        .set_index("Date")["Amount"]
        .resample("M")
        .sum()
        .reset_index()
    )
    monthly_spending["Month_Index"] = (
        monthly_spending["Date"].dt.year - monthly_spending["Date"].dt.year.min()
    ) * 12 + monthly_spending["Date"].dt.month

    if len(monthly_spending) < 3:  # Need at least a couple of months of data
        return None, None

    # 2. Define Features (X) and Target (y)
    X = monthly_spending[["Month_Index"]]
    y = monthly_spending["Amount"]

    # 3. Train the model
    model = LinearRegression()
    model.fit(X, y)

    # 4. Predict the next month
    last_month_index = X["Month_Index"].max()
    next_month_index = last_month_index + 1

    # Prediction: [[next_month_index]] ensures the input is a 2D array/list
    prediction = model.predict([[next_month_index]])[0]

    # You might want to get the actual date of the prediction
    last_date = monthly_spending["Date"].max()
    next_date = last_date + pd.DateOffset(months=1)

    return prediction, next_date.strftime("%B %Y")


def save_categories():
    with open(category_file, "w") as f:
        json.dump(st.session_state.categories, f)


def categorized_transactions(df):
    df["Category"] = "Uncategorized"

    for category, keywords in st.session_state.categories.items():
        if category == "Uncategorized" or not keywords:  # it has nothing in it then
            continue

        lowered_keywords = [keyword.lower().strip() for keyword in keywords]

        for idx, row in df.iterrows():  # iterate over each row
            details = row["Details"].lower().strip()
            if details in lowered_keywords:
                df.at[idx, "Category"] = category

    return df


def load_transaction(file):
    try:
        df = pd.read_csv(file)
        df.columns = [
            col.strip() for col in df.columns
        ]  # list comprehension - the column that i am gonna have in my dataframe is same but i am gonna remove the white spaces
        df["Amount"] = df["Amount"].str.replace(",", "").astype(float)
        df["Date"] = pd.to_datetime(df["Date"], format="%d %b %Y")

        return categorized_transactions(df)
    except Exception as e:
        st.error(f"Error processing file: {str(e)}")
        return None


def add_keyword_to_category(category, keyword):
    keyword = keyword.strip()
    if keyword and keyword not in st.session_state.categories[category]:
        st.session_state.categories[category].append(keyword)
        save_categories()
        return True
    return False


def main():
    st.title("FINANCE DASHBOARD")  # the title using streamlit
    uploaded_file = st.file_uploader(
        "Upload your transaction CSV file", type=["csv"]
    )  # streamlit method for the uploader with type

    if uploaded_file is not None:
        df = load_transaction(uploaded_file)

        if df is not None:
            debits_df = df[df["Debit/Credit"] == "Debit"].copy()
            credits_df = df[df["Debit/Credit"] == "Credit"].copy()

            st.session_state.debits_df = debits_df.copy()

            tab1, tab2 = st.tabs(["Expenses (Debits)", "Payments (Credits)"])
            with tab1:
                new_category = st.text_input("New Category Name")
                add_button = st.button("Add Category")

                if add_button and new_category:
                    if new_category not in st.session_state.categories:
                        st.session_state.categories[new_category] = []
                        save_categories()
                        st.rerun()

                st.subheader("Your Expenses")
                edited_df = st.data_editor(
                    st.session_state.debits_df[
                        ["Date", "Details", "Amount", "Category"]
                    ],
                    column_config={
                        "Date": st.column_config.DateColumn(
                            "Date", format="DD/MM/YYYY"
                        ),
                        "Amount": st.column_config.NumberColumn(
                            "Amount", format="%.2f Rs"
                        ),
                        "Category": st.column_config.SelectboxColumn(
                            "Category", options=list(st.session_state.categories.keys())
                        ),
                    },
                    hide_index=True,
                    use_container_width=True,
                    key="category_editor",
                )

                save_button = st.button("Apply Changes", type="primary")
                if save_button:
                    for idx, row in edited_df.iterrows():
                        new_category = row["Category"]
                        if (
                            new_category
                            == st.session_state.debits_df.at[idx, "Category"]
                        ):
                            continue

                        details = row["Details"]
                        st.session_state.debits_df.at[idx, "Category"] = new_category
                        add_keyword_to_category(new_category, details)

            st.subheader("Expense Summary")
            category_totals = (
                st.session_state.debits_df.groupby("Category")["Amount"]
                .sum()
                .reset_index()
            )
            category_totals = category_totals.sort_values("Amount", ascending=False)

            st.dataframe(
                category_totals,
                column_config={
                    "Amount": st.column_config.NumberColumn("Amount", format="%.2f Rs")
                },
                use_container_width=True,
                hide_index=True,
            )

            # chart display
            fig = p.pie(
                category_totals,
                values="Amount",
                names="Category",
                title="Expenses by Category",
            )
            # show it on screen
            st.plotly_chart(fig, use_container_width=True)  # it displays the chart

            with tab2:
                st.subheader("Income Summary")
                total_payments = credits_df["Amount"].sum()
                st.metric("Total Payments", f"{total_payments:,.2f} Rs")
                st.write(credits_df)

            prediction, next_month_str = train_spending_model(df)

            if prediction is not None:
                st.subheader("Financial Forecast")
                st.metric(
                    f"Forecasted Spending for {next_month_str}",
                    f"{prediction:,.2f} Rs",
                    delta=f"{(prediction - debits_df['Amount'].sum() / len(debits_df['Date'].dt.to_period('M').unique())):,.2f} Rs vs Avg",  # A simple comparison to average
                    delta_color="inverse",
                )
            else:
                st.info(
                    "💡 Need at least **3 months** of expense data to generate a financial forecast."
                )


main()
