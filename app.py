import streamlit as st

st.set_page_config(
    page_title="Expense Tracker",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

dashboard = st.Page("pages/dashboard.py", title="Dashboard", icon="🏠")
transactions = st.Page("pages/transactions.py", title="Transactions", icon="💳")
analytics = st.Page("pages/analytics.py", title="Analytics", icon="📊")
reports = st.Page("pages/reports.py", title="Reports", icon="📈")
settings = st.Page("pages/settings.py", title="Settings", icon="⚙️")

pg = st.navigation([
    dashboard,
    transactions,
    analytics,
    reports,
    settings
])

pg.run()