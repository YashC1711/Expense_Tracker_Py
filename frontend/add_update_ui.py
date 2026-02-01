import streamlit as st
from datetime import date
import requests

API_URL = "http://localhost:8000"


def add_update_tab():

    # ----------------------------------
    # 1. Date input (force rerun on change)
    # ----------------------------------
    selected_date = st.date_input(
        "Enter Date",
        date(2024, 8, 2),
        label_visibility="collapsed",
    )

    date_str = selected_date.strftime("%Y-%m-%d")

    # ----------------------------------
    # 2. Fetch existing expenses
    # ----------------------------------
    response = requests.get(f"{API_URL}/expenses/{date_str}")

    if response.status_code == 200:
        existing_expenses = response.json()
    else:
        existing_expenses = []
        st.error("Failed to retrieve expenses")

    # ----------------------------------
    # 3. Categories
    # ----------------------------------
    categories = ["Rent", "Food", "Shopping", "Entertainment", "Other"]

    # ----------------------------------
    # 4. Expense Form
    # ----------------------------------
    with st.form(key=f"expense_form_{date_str}"):

        col1, col2, col3 = st.columns(3)
        col1.markdown("**Amount**")
        col2.markdown("**Category**")
        col3.markdown("**Notes**")

        expenses = []

        for i in range(5):

            if i < len(existing_expenses):
                amount = float(existing_expenses[i].get("amount", 0.0))
                category = existing_expenses[i].get("category", "Other")
                notes = existing_expenses[i].get("notes", "")

                if category not in categories:
                    category = "Other"
            else:
                amount = 0.0
                category = "Other"
                notes = ""

            col1, col2, col3 = st.columns(3)

            with col1:
                amount_input = st.number_input(
                    label="Amount",
                    min_value=0.0,
                    step=1.0,
                    value=amount,
                    key=f"{date_str}_amount_{i}",
                    label_visibility="collapsed"
                )

            with col2:
                category_input = st.selectbox(
                    label="Category",
                    options=categories,
                    index=categories.index(category),
                    key=f"{date_str}_category_{i}",
                    label_visibility="collapsed"
                )

            with col3:
                notes_input = st.text_input(
                    label="Notes",
                    value=notes,
                    key=f"{date_str}_notes_{i}",
                    label_visibility="collapsed"
                )

            expenses.append({
                "amount": amount_input,
                "category": category_input,
                "notes": notes_input
            })

        # ----------------------------------
        # 5. Submit
        # ----------------------------------
        submitted = st.form_submit_button("Submit")

        if submitted:
            filtered_expenses = [
                e for e in expenses if e["amount"] > 0
            ]

            response = requests.post(
                f"{API_URL}/expenses/{date_str}",
                json=filtered_expenses
            )

            if response.status_code == 200:
                st.success("Expenses updated successfully!")
                st.rerun()
            else:
                st.error("Failed to update expenses")
