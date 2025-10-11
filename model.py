import streamlit as st
import pandas as pd
import plotly.express as p
import json
import os
from sklearn.linear_model import LinearRegression
import numpy as np
from typing import Optional, Tuple  # For type safety (Code Quality standard)

# --- 1. CONFIGURATION AND INITIAL SETUP ---
st.set_page_config(page_title="Finance App", page_icon="💰", layout="centered")

# File for storing Smart Categorization rules (Schema Enforcement)
category_file = "categories.json"

# Initialize session state for categories
if "categories" not in st.session_state:
    st.session_state.categories = {"Uncategorized": []}

# Load categories if the file exists
if os.path.exists(category_file):
    with open(category_file, "r") as f:
        try:
            st.session_state.categories = json.load(f)
        except json.JSONDecodeError:
            st.session_state.categories = {"Uncategorized": []}


def save_categories() -> None:
    """Saves the current category dictionary to the JSON file."""
    with open(category_file, "w") as f:
        json.dump(st.session_state.categories, f)


# 2. AI/ML INTEGRATION (Predictive Analytics)


def train_spending_model(df: pd.DataFrame) -> Tuple[Optional[float], Optional[str]]:
    """Trains a linear regression model to forecast next month's spending."""

    # 1. Prepare data for monthly prediction (Feature Engineering)
    debits_df = df[df["Debit/Credit"] == "Debit"].copy()

    if debits_df.empty:
        return None, None

    monthly_spending = (
        debits_df.set_index("Date")["Amount"].resample("M").sum().reset_index()
    )

    # Create Month Index (Numerical Feature)
    monthly_spending["Month_Index"] = (
        monthly_spending["Date"].dt.year - monthly_spending["Date"].dt.year.min()
    ) * 12 + monthly_spending["Date"].dt.month

    # Robust Error Management: Need at least 3 data points for Linear Regression stability
    if len(monthly_spending) < 3:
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

    prediction = model.predict([[next_month_index]])[0]

    # Calculate the date string for display
    last_date = monthly_spending["Date"].max()
    next_date = last_date + pd.DateOffset(months=1)

    return prediction, next_date.strftime("%B %Y")


# --- 3. CORE LOGIC FUNCTIONS ---


def categorized_transactions(df: pd.DataFrame) -> pd.DataFrame:
    """Automatically classifies expenses based on saved keywords."""
    df["Category"] = "Uncategorized"

    for category, keywords in st.session_state.categories.items():
        if category == "Uncategorized" or not keywords:
            continue

        lowered_keywords = [keyword.lower().strip() for keyword in keywords]

        # Smart Categorization: Iterate over each row
        for idx, row in df.iterrows():
            details = str(row.get("Details", "")).lower().strip()
            # If details match any keyword, update the category
            if details in lowered_keywords:
                df.at[idx, "Category"] = category

    return df


def load_transaction(file) -> Optional[pd.DataFrame]:
    """Loads CSV, cleans data, performs validation, and categorizes transactions."""
    try:
        df = pd.read_csv(file)

        # Check for required columns (Input Validation)
        required_cols = ["Date", "Amount", "Debit/Credit"]
        df_cols = [col.strip() for col in df.columns]

        if not all(col in df_cols for col in required_cols):
            st.error(
                f"Error: CSV file must contain columns: {', '.join(required_cols)}"
            )
            return None

        df.columns = df_cols  # Apply cleaned column names

        # Data Cleaning and Type Conversion
        df["Amount"] = df["Amount"].astype(str).str.replace(",", "").astype(float)
        df["Date"] = pd.to_datetime(df["Date"], format="%d %b %Y")

        # Ensure a Details column exists for categorization to prevent errors
        if "Details" not in df.columns:
            df["Details"] = "Transaction"

        return categorized_transactions(df)

    except Exception as e:
        # Graceful failure recovery (Exception Handling)
        st.error(f"Error processing file: Please check the format. Details: {str(e)}")
        return None


def add_keyword_to_category(category: str, keyword: str) -> bool:
    """Adds a new keyword to a category for future automatic categorization."""
    keyword = keyword.strip()
    if keyword and keyword not in st.session_state.categories.get(category, []):
        if category in st.session_state.categories:
            st.session_state.categories[category].append(keyword)
            save_categories()
            return True
    return False


# --- 4. MAIN STREAMLIT APPLICATION ---


def main():
    st.title("FINANCE DASHBOARD")

    uploaded_file = st.file_uploader("Upload your transaction CSV file", type=["csv"])

    if uploaded_file is not None:
        df = load_transaction(uploaded_file)

        if df is not None:
            # db.init_db() # If you are using an external database, uncomment this
            # db.insert_from_df(df) # If you are using an external database, uncomment this

            debits_df = df[df["Debit/Credit"] == "Debit"].copy()
            credits_df = df[df["Debit/Credit"] == "Credit"].copy()

            # Store debits for interactive editing
            st.session_state.debits_df = debits_df.copy()

            # Call the ML model once here (Optimization)
            prediction, next_month_str = train_spending_model(df)

            tab1, tab2 = st.tabs(["Expenses (Debits)", "Payments (Credits)"])

            # --- TAB 1: EXPENSES & AI FORECAST ---
            with tab1:
                # --- A. FINANCIAL FORECAST (AI Integration) ---
                if prediction is not None:
                    st.subheader("Financial Forecast")

                    # Calculate Monthly Average for delta comparison
                    monthly_averages = debits_df["Amount"].sum() / len(
                        debits_df["Date"].dt.to_period("M").unique()
                    )

                    st.metric(
                        f"Forecasted Spending for {next_month_str}",
                        f"{prediction:,.2f} Rs",
                        delta=f"{(prediction - monthly_averages):,.2f} Rs vs Avg",
                        delta_color="inverse",
                    )
                else:
                    st.info(
                        "💡 Need at least **3 months** of expense data to generate a financial forecast."
                    )

                st.markdown("---")

                # --- B. EXPENSE TRACKING (Core Feature) ---

                # Category Creation
                new_category = st.text_input("New Category Name")
                add_button = st.button("Add Category")

                if add_button and new_category:
                    if new_category not in st.session_state.categories:
                        st.session_state.categories[new_category] = []
                        save_categories()
                        st.rerun()

                st.subheader("Your Expenses")

                # Data Editor for manual Categorization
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
                    # Update keywords and session state based on manual edits
                    for idx, row in edited_df.iterrows():
                        new_category = row["Category"]

                        # Only update if the category was actually changed
                        if (
                            new_category
                            != st.session_state.debits_df.at[idx, "Category"]
                        ):
                            details = row["Details"]
                            st.session_state.debits_df.at[idx, "Category"] = (
                                new_category
                            )
                            add_keyword_to_category(
                                new_category, details
                            )  # Auto-learn the rule

                    st.success("Changes saved and categories updated!")
                    st.rerun()  # Refresh the dashboard to show changes

                st.markdown("---")

                # --- C. EXPENSE SUMMARY & VISUALIZATION ---
                st.subheader("Expense Summary")
                category_totals = (
                    st.session_state.debits_df.groupby("Category")["Amount"]
                    .sum()
                    .reset_index()
                )
                category_totals = category_totals.sort_values("Amount", ascending=False)

                # Optional: Personalized Insights (Actionable Recommendations)
                if not category_totals.empty and len(category_totals) > 1:
                    top_category = category_totals.iloc[0]["Category"]
                    top_amount = category_totals.iloc[0]["Amount"]

                    st.info(
                        f"💡 **Personalized Insight:** Your biggest expense is **{top_category}** ({top_amount:,.2f} Rs). Consider setting a goal to reduce spending in this area next month!"
                    )

                st.dataframe(
                    category_totals,
                    column_config={
                        "Amount": st.column_config.NumberColumn(
                            "Amount", format="%.2f Rs"
                        )
                    },
                    use_container_width=True,
                    hide_index=True,
                )

                # Data Visualization: Pie Chart
                fig = p.pie(
                    category_totals,
                    values="Amount",
                    names="Category",
                    title="Expenses by Category",
                )
                st.plotly_chart(fig, use_container_width=True)

            # --- TAB 2: PAYMENTS (CREDITS) ---
            with tab2:
                st.subheader("Income Summary")
                total_payments = credits_df["Amount"].sum()
                st.metric("Total Payments", f"{total_payments:,.2f} Rs")
                st.write(credits_df)


main()
