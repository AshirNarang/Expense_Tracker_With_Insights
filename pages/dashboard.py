import streamlit as st

from ui.components.headers import page_header, section_header
from ui.components.metrics import metric_row
from services.dashboard_service import get_dashboard_stats
from ui.report_charts import (monthly_spending_chart,category_chart)
from services.expense_service import get_expenses
from services.dashboard_service import (get_dashboard_stats,get_recent_transactions,get_monthly_chart_data,get_category_chart_data,get_dashboard_insights)
from ui.dashboard_widgets import (recent_transactions_widget,insights_widget)

page_header(
    "💰 Expense Tracker",
    "Track your spending smarter.",
    "➕ Add Expense"
)

stats = get_dashboard_stats()

monthly = get_monthly_chart_data()

category = get_category_chart_data()

recent = get_recent_transactions()

insights = get_dashboard_insights()

metric_row(stats)

left, right = st.columns([3, 2])

with left:

    with st.container(border=True):

        section_header("📈 Monthly Spending")

        monthly_spending_chart(monthly)

with right:

    with st.container(border=True):

        section_header("🥧 Expense Categories")

        category_chart(category)

st.write("")

left, right = st.columns([3, 2])

with left:

    with st.container(border=True):

        section_header("🧾 Recent Transactions")

        st.info("Latest transactions will appear here.")

with right:

    with st.container(border=True):

        section_header("🧠 Insights")

        st.info("Smart insights will appear here.")