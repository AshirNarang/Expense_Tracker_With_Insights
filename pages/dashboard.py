import streamlit as st
import pandas as pd
import plotly.express as px

import database

from services import expense_service
from utils.currency import (
    format_currency,
    convert_currency,
    get_currency_symbol,
)

from services.dashboard_service import (
    get_dashboard_stats,
    get_recent_transactions,
    get_monthly_chart_data,
    get_category_chart_data,
    get_dashboard_insights,
)


# =========================================================
# USER
# =========================================================

user = st.session_state.get("user")

if not user:
    st.error("Please log in to continue.")
    st.stop()

user_id = user["id"]
user_name = user.get("name", "there")

preferences = database.get_user_preferences(user_id)

display_currency = preferences.get("currency", "INR")
currency_symbol = get_currency_symbol(display_currency)

# User-specific categories — do NOT use the old global CATEGORIES list.
categories = expense_service.get_categories()


# =========================================================
# DASHBOARD STYLING
# =========================================================

st.html(
    """
    <style>

    /* =====================================================
       GENERAL
       ===================================================== */

    .dashboard-gap {
        height: 18px;
    }

    .card-title {
        color: #f4f5f7;
        font-size: 17px;
        font-weight: 700;
        letter-spacing: -0.01em;
    }

    .card-subtitle {
        color: #777f8f;
        font-size: 12px;
        margin-top: 4px;
    }


    /* =====================================================
       EMPTY STATES
       ===================================================== */

    .empty-chart {
        min-height: 285px;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
        padding: 30px 20px;
    }

    .empty-chart-icon {
        width: 58px;
        height: 58px;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 17px;
        background: rgba(124, 58, 237, 0.10);
        border: 1px solid rgba(124, 58, 237, 0.18);
        font-size: 27px;
        margin-bottom: 15px;
    }

    .empty-chart-title {
        color: #e8eaf0;
        font-size: 15px;
        font-weight: 700;
    }

    .empty-chart-text {
        color: #737b8c;
        font-size: 12px;
        line-height: 1.5;
        max-width: 310px;
        margin-top: 6px;
    }

    .empty-state {
        min-height: 205px;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
        padding: 25px 15px;
    }

    .empty-state-icon {
        width: 48px;
        height: 48px;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 14px;
        background: rgba(124, 58, 237, 0.09);
        border: 1px solid rgba(124, 58, 237, 0.14);
        font-size: 22px;
        margin-bottom: 12px;
    }

    .empty-state-title {
        color: #e8eaf0;
        font-size: 14px;
        font-weight: 650;
    }

    .empty-state-text {
        color: #6f7685;
        font-size: 12px;
        line-height: 1.5;
        max-width: 290px;
        margin-top: 5px;
    }


    /* =====================================================
       FIRST-TIME HERO
       ===================================================== */

    .welcome-panel {
        padding: 24px 26px;
        border-radius: 18px;
        background:
            linear-gradient(
                135deg,
                rgba(99, 102, 241, 0.12),
                rgba(124, 58, 237, 0.05)
            );
        border: 1px solid rgba(129, 140, 248, 0.16);
        margin-bottom: 18px;
    }

    .welcome-kicker {
        color: #a78bfa;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        margin-bottom: 6px;
    }

    .welcome-title {
        color: #f5f5f7;
        font-size: 23px;
        font-weight: 750;
        letter-spacing: -0.025em;
    }

    .welcome-text {
        color: #8a92a3;
        font-size: 13px;
        line-height: 1.55;
        max-width: 680px;
        margin-top: 7px;
    }


    /* =====================================================
       INSIGHTS
       ===================================================== */

    .insight-item {
        display: flex;
        align-items: flex-start;
        gap: 12px;
        padding: 13px 0;
        border-bottom: 1px solid rgba(255,255,255,0.06);
    }

    .insight-item:last-child {
        border-bottom: none;
    }

    .insight-icon {
        width: 37px;
        height: 37px;
        min-width: 37px;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 11px;
        background: rgba(99,102,241,0.10);
        border: 1px solid rgba(129,140,248,0.12);
        font-size: 16px;
    }

    .insight-title {
        color: #e8eaf0;
        font-size: 12px;
        font-weight: 650;
        margin-bottom: 3px;
    }

    .insight-text {
        color: #777f8f;
        font-size: 11px;
        line-height: 1.45;
    }


    /* =====================================================
       QUICK ADD MODAL
       ===================================================== */

    .expense-modal-icon {
        width: 48px;
        height: 48px;
        border-radius: 14px;
        display: flex;
        align-items: center;
        justify-content: center;
        background: linear-gradient(135deg, #6366f1, #7c3aed);
        color: white;
        font-size: 25px;
        font-weight: 600;
        margin-bottom: 12px;
        box-shadow: 0 8px 25px rgba(99,102,241,0.28);
        animation: modalPulse 2s ease-in-out infinite;
    }

    .modal-title {
        color: #f5f5f7;
        font-size: 22px;
        font-weight: 700;
        letter-spacing: -0.025em;
    }

    .modal-subtitle {
        color: #777f8f;
        font-size: 13px;
        margin-top: 3px;
        margin-bottom: 20px;
    }

    @keyframes modalPulse {
        0%, 100% {
            transform: scale(1);
            box-shadow: 0 8px 25px rgba(99,102,241,0.28);
        }
        50% {
            transform: scale(1.04);
            box-shadow: 0 12px 32px rgba(124,58,237,0.40);
        }
    }

    </style>
    """
)


# =========================================================
# QUICK ADD EXPENSE MODAL
# =========================================================

@st.dialog("Add Expense", width="small")
def add_expense_dialog():

    st.html(
        """
        <div class="expense-modal-icon">＋</div>
        <div class="modal-title">Add a new expense</div>
        <div class="modal-subtitle">
            Quickly record what you spent.
        </div>
        """
    )

    date = st.date_input(
        "Date",
        key="dashboard_add_date"
    )

    category = st.selectbox(
        "Category",
        categories,
        key="dashboard_add_category"
    )

    amount = st.number_input(
        f"Amount ({display_currency})",
        min_value=0.0,
        step=10.0,
        format="%.2f",
        key="dashboard_add_amount"
    )

    description = st.text_input(
        "Description",
        placeholder="What was this expense for?",
        key="dashboard_add_description"
    )

    if st.button(
        "Save Expense",
        type="primary",
        width="stretch"
    ):

        if amount <= 0:
            st.error("Please enter an amount greater than 0.")
            return

        amount_inr = convert_currency(
            amount,
            from_currency=display_currency,
            to_currency="INR"
        )

        expense_service.add_expense(
            user_id,
            date,
            category,
            amount_inr,
            description.strip()
        )

        st.success("Expense added successfully!")
        st.rerun()


# =========================================================
# PAGE HEADER
# =========================================================

header_col, action_col = st.columns([5, 1])

with header_col:

    st.title(
        f"Good evening, {user_name} 👋"
    )

    st.caption(
        "Here's your spending overview and financial activity."
    )

with action_col:

    st.write("")

    if st.button(
        "＋ Add Expense",
        type="primary",
        width="stretch"
    ):
        add_expense_dialog()


# =========================================================
# LOAD DASHBOARD DATA
# =========================================================

stats = get_dashboard_stats()
recent = get_recent_transactions()
monthly = get_monthly_chart_data()
category = get_category_chart_data()
insights = get_dashboard_insights()

# Normalize date columns returned by PostgreSQL/Supabase.
for frame in (recent, monthly):
    if not frame.empty and "Date" in frame.columns:
        frame["Date"] = pd.to_datetime(
            frame["Date"],
            errors="coerce"
        )


# =========================================================
# FIRST-TIME USER HERO
# =========================================================

has_no_expenses = stats["transaction_count"] == 0

if has_no_expenses:

    st.html(
        """
        <div class="welcome-panel">

            <div class="welcome-kicker">
                Your dashboard is ready
            </div>

            <div class="welcome-title">
                Start tracking your spending
            </div>

            <div class="welcome-text">
                Add your first expense and this dashboard will
                turn into a live view of your spending, categories,
                transactions and personalized insights.
            </div>

        </div>
        """
    )


# =========================================================
# SUMMARY METRICS
# =========================================================

col1, col2, col3, col4 = st.columns(4)

with col1:

    st.metric(
        "Total Spent",
        format_currency(
            stats["total_expense"],
            display_currency,
            "INR"
        )
    )

with col2:

    change = stats["monthly_change"]

    if change is not None:
        delta_text = f"{change:+.1f}% vs last month"
    else:
        delta_text = "Start tracking"

    st.metric(
        "This Month",
        format_currency(
            stats["monthly_expense"],
            display_currency,
            "INR"
        ),
        delta=delta_text,
        delta_color="inverse"
    )

with col3:

    st.metric(
        "Transactions",
        f"{stats['transaction_count']:,}"
    )

with col4:

    st.metric(
        "Average Expense",
        format_currency(
            stats["average_expense"],
            display_currency,
            "INR"
        )
    )


# =========================================================
# SPENDING CHARTS
# =========================================================

st.markdown(
    "<div class='dashboard-gap'></div>",
    unsafe_allow_html=True
)

left, right = st.columns([3, 2])


# =========================================================
# SPENDING OVERVIEW
# =========================================================

with left:

    with st.container(border=True):

        st.html(
            """
            <div class="card-title">
                Spending Overview
            </div>

            <div class="card-subtitle">
                How your spending has changed over time
            </div>
            """
        )

        if monthly.empty:

            st.html(
                """
                <div class="empty-chart">

                    <div class="empty-chart-icon">
                        📊
                    </div>

                    <div class="empty-chart-title">
                        Your spending timeline is empty
                    </div>

                    <div class="empty-chart-text">
                        Once you add an expense, monthly spending
                        trends will appear here automatically.
                    </div>

                </div>
                """
            )

        else:

            chart_data = monthly.copy()

            chart_data["Date"] = pd.to_datetime(
                chart_data["Date"],
                errors="coerce"
            )

            chart_data = chart_data.dropna(
                subset=["Date"]
            )

            chart_data["Month"] = chart_data["Date"].dt.strftime(
                "%b %Y"
            )

            if len(chart_data) == 1:

                fig = px.bar(
                    chart_data,
                    x="Month",
                    y="Amount"
                )

                fig.update_traces(
                    marker_color="#7c3aed",
                    hovertemplate=(
                        "<b>%{x}</b><br>"
                        f"Spent: {currency_symbol}%{{y:,.2f}}"
                        "<extra></extra>"
                    )
                )

            else:

                fig = px.area(
                    chart_data,
                    x="Month",
                    y="Amount"
                )

                fig.update_traces(
                    line=dict(
                        color="#7c3aed",
                        width=3
                    ),
                    fillcolor="rgba(124,58,237,0.12)",
                    hovertemplate=(
                        "<b>%{x}</b><br>"
                        f"Spent: {currency_symbol}%{{y:,.2f}}"
                        "<extra></extra>"
                    )
                )

            fig.update_layout(
                height=330,
                margin=dict(
                    l=5,
                    r=5,
                    t=15,
                    b=5
                ),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(
                    color="#9ca3af"
                ),
                xaxis=dict(
                    title=None,
                    showgrid=False,
                    type="category"
                ),
                yaxis=dict(
                    title=None,
                    gridcolor="rgba(255,255,255,0.06)",
                    tickprefix=currency_symbol
                ),
                hoverlabel=dict(
                    bgcolor="#171a23",
                    font_color="#ffffff"
                )
            )

            st.plotly_chart(
                fig,
                width="stretch",
                config={
                    "displayModeBar": False
                }
            )


# =========================================================
# CATEGORY BREAKDOWN
# =========================================================

with right:

    with st.container(border=True):

        st.html(
            """
            <div class="card-title">
                Spending by Category
            </div>

            <div class="card-subtitle">
                Where your money is going
            </div>
            """
        )

        if category.empty:

            st.html(
                """
                <div class="empty-chart">

                    <div class="empty-chart-icon">
                        ◔
                    </div>

                    <div class="empty-chart-title">
                        No category breakdown yet
                    </div>

                    <div class="empty-chart-text">
                        Add expenses to see exactly where your
                        money is going.
                    </div>

                </div>
                """
            )

        else:

            fig = px.pie(
                category,
                values="Amount",
                names="Category",
                hole=0.70
            )

            fig.update_traces(
                textposition="inside",
                textinfo="percent",
                hovertemplate=(
                    "<b>%{label}</b><br>"
                    f"{currency_symbol}%{{value:,.2f}}"
                    "<extra></extra>"
                )
            )

            fig.update_layout(
                height=330,
                margin=dict(
                    l=5,
                    r=5,
                    t=15,
                    b=10
                ),
                paper_bgcolor="rgba(0,0,0,0)",
                font=dict(
                    color="#9ca3af"
                ),
                showlegend=True,
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=-0.10,
                    xanchor="center",
                    x=0.5
                )
            )

            st.plotly_chart(
                fig,
                width="stretch",
                config={
                    "displayModeBar": False
                }
            )


# =========================================================
# LOWER SECTION
# =========================================================

st.markdown(
    "<div class='dashboard-gap'></div>",
    unsafe_allow_html=True
)

left, right = st.columns([3, 2])


# =========================================================
# RECENT TRANSACTIONS
# =========================================================

with left:

    with st.container(border=True):

        title_col, button_col = st.columns([4, 1])

        with title_col:

            st.html(
                """
                <div class="card-title">
                    Recent Transactions
                </div>

                <div class="card-subtitle">
                    Your latest spending activity
                </div>
                """
            )

        with button_col:

            st.write("")

            if st.button(
                "View all",
                key="dashboard_view_all"
            ):
                st.switch_page(
                    "pages/transactions.py"
                )

        st.markdown(
            "<div style='height:10px'></div>",
            unsafe_allow_html=True
        )

        if recent.empty:

            st.html(
                """
                <div class="empty-state">

                    <div class="empty-state-icon">
                        🧾
                    </div>

                    <div class="empty-state-title">
                        No transactions yet
                    </div>

                    <div class="empty-state-text">
                        Your latest expenses will appear here
                        as soon as you start tracking.
                    </div>

                </div>
                """
            )

        else:

            display_df = recent[
                [
                    "Date",
                    "Category",
                    "Amount",
                    "Description"
                ]
            ].copy()

            display_df["Date"] = pd.to_datetime(
                display_df["Date"],
                errors="coerce"
            ).dt.strftime("%d %b %Y")

            display_df["Amount"] = display_df["Amount"].apply(
                lambda x: format_currency(
                    x,
                    display_currency,
                    "INR"
                )
            )

            display_df["Description"] = (
                display_df["Description"]
                .fillna("")
            )

            st.dataframe(
                display_df,
                width="stretch",
                hide_index=True,
                height=245
            )


# =========================================================
# SMART INSIGHTS
# =========================================================

with right:

    with st.container(border=True):

        st.html(
            """
            <div class="card-title">
                Smart Insights
            </div>

            <div class="card-subtitle">
                What your spending tells us
            </div>
            """
        )

        st.markdown(
            "<div style='height:8px'></div>",
            unsafe_allow_html=True
        )

        if not insights:

            st.html(
                """
                <div class="empty-state">

                    <div class="empty-state-icon">
                        ✦
                    </div>

                    <div class="empty-state-title">
                        Insights are waiting
                    </div>

                    <div class="empty-state-text">
                        Add a few expenses and we'll start
                        analyzing your spending patterns.
                    </div>

                </div>
                """
            )

        else:

            for insight in insights[:5]:

                st.html(
                    f"""
                    <div class="insight-item">

                        <div class="insight-icon">
                            {insight["icon"]}
                        </div>

                        <div class="insight-content">

                            <div class="insight-title">
                                {insight["title"]}
                            </div>

                            <div class="insight-text">
                                {insight["text"]}
                            </div>

                        </div>

                    </div>
                    """
                )
