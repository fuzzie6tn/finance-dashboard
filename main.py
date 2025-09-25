import streamlit as st
import pandas as pd
import plotly.express as p
import json
import os

st.set_page_config(page_title="Finance App", page_icon="💰", layout="centered")

category_file = "categories.json"

if category_file not in st.session_state:
    st.session_state.categories = {"Uncategorized": []}

if os.path.exists(category_file):  # checking if file exists using json
    with open(category_file, "r") as f:
        st.session_state.categories = json.load(f)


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
        df = load_transaction(uploaded_file)  # this will load the uploaded file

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
                    ]
                )
            with tab2:
                st.write(credits_df)


main()
