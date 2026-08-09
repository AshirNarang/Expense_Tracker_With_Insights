import streamlit as st


def metric_row(stats):

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            "💸 Total Expense",
            f"₹{stats['total_expense']:,.2f}"
        )

    with col2:

        st.metric(
            "📅 This Month",
            f"₹{stats['monthly_expense']:,.2f}"
        )

    with col3:

        st.metric(
            "🧾 Transactions",
            stats["transaction_count"]
        )

    with col4:

        st.metric(
            "📊 Average",
            f"₹{stats['average_expense']:,.2f}"
        )