import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from services import expense_service
import database

from utils.currency import format_currency, convert_currency, get_currency_symbol


# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="Analytics",
    page_icon="📊",
    layout="wide"
)


# =========================================================
# USER CHECK
# =========================================================

user = st.session_state.get("user")

if not user:
    st.error("Please log in to continue.")
    st.stop()


# =========================================================
# USER CURRENCY
# =========================================================

preferences = database.get_user_preferences(user["id"])
display_currency = preferences.get("currency", "INR")
currency_symbol = get_currency_symbol(display_currency)


# =========================================================
# LOAD EXPENSES
# =========================================================

try:
    expenses = expense_service.get_expenses()
except Exception as e:
    st.error(f"Could not load expenses: {e}")
    st.stop()


# =========================================================
# PREPARE DATA
# =========================================================

if expenses:

    df = pd.DataFrame(
        expenses,
        columns=[
            "ID",
            "Date",
            "Category",
            "Amount",
            "Description"
        ]
    )

    df["Date"] = pd.to_datetime(
        df["Date"],
        errors="coerce"
    )

    df["Amount"] = pd.to_numeric(
        df["Amount"],
        errors="coerce"
    ).fillna(0)

    df["Category"] = (
        df["Category"]
        .fillna("Misc")
        .astype(str)
    )

    df["Description"] = (
        df["Description"]
        .fillna("")
        .astype(str)
    )

    df = df.dropna(
        subset=["Date"]
    )

else:

    df = pd.DataFrame(
        columns=[
            "ID",
            "Date",
            "Category",
            "Amount",
            "Description"
        ]
    )


# =========================================================
# DISPLAY CURRENCY DATA
# =========================================================

try:
    display_rate = convert_currency(
        1,
        from_currency="INR",
        to_currency=display_currency
    )
except Exception as e:
    st.warning(
        f"Live exchange rate unavailable. Showing INR values. ({e})"
    )
    display_currency = "INR"
    currency_symbol = get_currency_symbol("INR")
    display_rate = 1


if not df.empty:
    df["DisplayAmount"] = (
        df["Amount"].astype(float) * float(display_rate)
    )


# =========================================================
# HEADER
# =========================================================

st.html(
    """
    <div class="analytics-header">

        <div>
            <div class="analytics-title">
                Analytics
            </div>

            <div class="analytics-subtitle">
                Understand your spending and discover patterns
                in your financial activity.
            </div>
        </div>

        <div class="analytics-badge">
            ✦ Spending Intelligence
        </div>

    </div>
    """
)


# =========================================================
# EMPTY STATE
# =========================================================

if df.empty:

    st.html(
        """
        <div class="empty-analytics">

            <div class="empty-analytics-icon">
                📊
            </div>

            <div class="empty-analytics-title">
                Not enough data yet
            </div>

            <div class="empty-analytics-text">
                Add a few expenses and your spending analytics
                will automatically appear here.
            </div>

        </div>
        """
    )

    st.stop()


# =========================================================
# FILTERS
# =========================================================

st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

with st.container(border=True):

    st.html(
        """
        <div class="filter-heading">
            🔎 Analysis Controls
        </div>

        <div class="filter-description">
            Choose what you want to analyse.
        </div>
        """
    )

    period_col, category_col, info_col = st.columns(
        [1.15, 1.15, 1.7]
    )

    with period_col:

        period = st.selectbox(
            "Period",
            [
                "All Time",
                "Last 7 Days",
                "Last 30 Days",
                "Last 90 Days",
                "This Month",
                "Last Month",
                "This Year",
                "Custom Range"
            ],
            key="analytics_period"
        )

    with category_col:

        category_options = [
            "All Categories"
        ] + sorted(
            df["Category"].unique().tolist()
        )

        selected_category = st.selectbox(
            "Category",
            category_options,
            key="analytics_category"
        )

    with info_col:

        st.html(
            f"""
            <div class="period-info">

                <span>Available data</span>

                <strong>
                    {df["Date"].min().strftime("%d %b %Y")}
                    →
                    {df["Date"].max().strftime("%d %b %Y")}
                </strong>

            </div>
            """
        )

    if period == "Custom Range":

        custom_dates = st.date_input(
            "Custom Date Range",
            value=(
                df["Date"].min().date(),
                df["Date"].max().date()
            ),
            key="analytics_custom_dates"
        )

    else:

        custom_dates = None


# =========================================================
# DATE RANGE
# =========================================================

today = pd.Timestamp.today().normalize()

data_min = df["Date"].min().normalize()
data_max = df["Date"].max().normalize()


if period == "All Time":

    start_date = data_min
    end_date = data_max

elif period == "Last 7 Days":

    start_date = today - pd.Timedelta(days=6)
    end_date = today

elif period == "Last 30 Days":

    start_date = today - pd.Timedelta(days=29)
    end_date = today

elif period == "Last 90 Days":

    start_date = today - pd.Timedelta(days=89)
    end_date = today

elif period == "This Month":

    start_date = today.replace(day=1)
    end_date = today

elif period == "Last Month":

    first_this_month = today.replace(day=1)

    end_date = (
        first_this_month
        - pd.Timedelta(days=1)
    )

    start_date = end_date.replace(day=1)

elif period == "This Year":

    start_date = today.replace(
        month=1,
        day=1
    )

    end_date = today

else:

    if custom_dates and len(custom_dates) == 2:

        start_date = pd.Timestamp(
            custom_dates[0]
        )

        end_date = pd.Timestamp(
            custom_dates[1]
        )

    else:

        start_date = data_min
        end_date = data_max


# =========================================================
# APPLY FILTERS
# =========================================================

filtered_df = df[
    (df["Date"] >= start_date)
    &
    (df["Date"] < end_date + pd.Timedelta(days=1))
].copy()


if selected_category != "All Categories":

    filtered_df = filtered_df[
        filtered_df["Category"]
        == selected_category
    ]


# =========================================================
# FILTERED EMPTY STATE
# =========================================================

if filtered_df.empty:

    st.html(
        """
        <div class="empty-analytics">

            <div class="empty-analytics-icon">
                🔎
            </div>

            <div class="empty-analytics-title">
                No expenses found
            </div>

            <div class="empty-analytics-text">
                There are no expenses matching your current
                filters. Try a different period or category.
            </div>

        </div>
        """
    )

    st.stop()


# =========================================================
# CORE METRICS
# =========================================================

total_spent = float(
    filtered_df["Amount"].sum()
)

transaction_count = len(
    filtered_df
)

average_expense = (
    total_spent / transaction_count
    if transaction_count
    else 0
)

highest_expense = float(
    filtered_df["Amount"].max()
)

lowest_expense = float(
    filtered_df["Amount"].min()
)

highest_expense_row = filtered_df.loc[
    filtered_df["Amount"].idxmax()
]

highest_category = (
    filtered_df
    .groupby("Category")["Amount"]
    .sum()
    .idxmax()
)


# =========================================================
# METRIC CARDS
# =========================================================

st.markdown(
    "<div style='height:14px'></div>",
    unsafe_allow_html=True
)

m1, m2, m3, m4 = st.columns(4)


with m1:

    st.html(
        f"""
        <div class="metric-card">

            <div class="metric-label">
                Total Spent
            </div>

            <div class="metric-value">
                {format_currency(total_spent, display_currency, "INR")}
            </div>

            <div class="metric-note">
                Selected period
            </div>

        </div>
        """
    )


with m2:

    st.html(
        f"""
        <div class="metric-card">

            <div class="metric-label">
                Transactions
            </div>

            <div class="metric-value">
                {transaction_count:,}
            </div>

            <div class="metric-note">
                Recorded expenses
            </div>

        </div>
        """
    )


with m3:

    st.html(
        f"""
        <div class="metric-card">

            <div class="metric-label">
                Average Expense
            </div>

            <div class="metric-value">
                {format_currency(average_expense, display_currency, "INR")}
            </div>

            <div class="metric-note">
                Per transaction
            </div>

        </div>
        """
    )


with m4:

    st.html(
        f"""
        <div class="metric-card">

            <div class="metric-label">
                Largest Expense
            </div>

            <div class="metric-value">
                {format_currency(highest_expense, display_currency, "INR")}
            </div>

            <div class="metric-note">
                {highest_expense_row["Category"]}
            </div>

        </div>
        """
    )


# =========================================================
# PREVIOUS PERIOD
# =========================================================

period_days = max(
    (end_date - start_date).days + 1,
    1
)

previous_end = start_date - pd.Timedelta(days=1)

previous_start = (
    previous_end
    - pd.Timedelta(days=period_days - 1)
)


previous_df = df[
    (df["Date"] >= previous_start)
    &
    (df["Date"] < start_date)
].copy()


if selected_category != "All Categories":

    previous_df = previous_df[
        previous_df["Category"]
        == selected_category
    ]


previous_total = float(
    previous_df["Amount"].sum()
)

previous_count = len(
    previous_df
)

previous_average = (
    previous_total / previous_count
    if previous_count
    else 0
)


if previous_total > 0:

    spending_change = (
        (total_spent - previous_total)
        / previous_total
    ) * 100

else:

    spending_change = None


if previous_average > 0:

    average_change = (
        (average_expense - previous_average)
        / previous_average
    ) * 100

else:

    average_change = None


# =========================================================
# PERIOD COMPARISON
# =========================================================

if spending_change is not None:

    if spending_change > 0:

        comparison_icon = "↑"
        comparison_class = "negative"

        comparison_text = (
            f"You spent {spending_change:.1f}% more "
            f"than the previous period."
        )

    elif spending_change < 0:

        comparison_icon = "↓"
        comparison_class = "positive"

        comparison_text = (
            f"You spent {abs(spending_change):.1f}% less "
            f"than the previous period."
        )

    else:

        comparison_icon = "→"
        comparison_class = "neutral"

        comparison_text = (
            "Your spending is unchanged from "
            "the previous period."
        )

    st.html(
        f"""
        <div class="comparison-card">

            <div class="comparison-icon {comparison_class}">
                {comparison_icon}
            </div>

            <div>

                <div class="comparison-title">
                    Spending compared with previous period
                </div>

                <div class="comparison-text">
                    {comparison_text}
                </div>

            </div>

            <div class="comparison-amount">

                {format_currency(previous_total, display_currency, "INR")}

                <span>
                    previous period
                </span>

            </div>

        </div>
        """
    )


# =========================================================
# CHARTS — TREND + CATEGORY
# =========================================================

st.markdown(
    "<div style='height:18px'></div>",
    unsafe_allow_html=True
)

trend_col, donut_col = st.columns(
    [1.65, 1]
)


# =========================================================
# SPENDING TREND
# =========================================================

with trend_col:

    with st.container(border=True):

        range_days = (
            end_date - start_date
        ).days + 1

        trend_df = filtered_df.copy()

        if range_days <= 31:

            trend_df["Period"] = (
                trend_df["Date"].dt.floor("D")
            )

            trend_title = "Daily Spending"

        elif range_days <= 120:

            trend_df["Period"] = (
                trend_df["Date"]
                .dt.to_period("W")
                .dt.start_time
            )

            trend_title = "Weekly Spending"

        else:

            trend_df["Period"] = (
                trend_df["Date"]
                .dt.to_period("M")
                .dt.start_time
            )

            trend_title = "Monthly Spending"

        trend = (
            trend_df
            .groupby("Period", as_index=False)["DisplayAmount"]
            .sum()
        )

        st.html(
            f"""
            <div class="chart-heading">
                {trend_title}
            </div>

            <div class="chart-description">
                How your spending changed over time.
            </div>
            """
        )

        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=trend["Period"],
                y=trend["DisplayAmount"],
                mode="lines+markers",
                line=dict(
                    color="#7c3aed",
                    width=3
                ),
                marker=dict(
                    size=7
                ),
                fill="tozeroy",
                fillcolor="rgba(124,58,237,0.10)",
                hovertemplate=(
                    "%{x|%d %b %Y}"
                    "<br>"
                    f"{currency_symbol}%{{y:,.2f}}"
                    "<extra></extra>"
                )
            )
        )

        fig.update_layout(
            height=360,
            margin=dict(
                l=10,
                r=10,
                t=10,
                b=10
            ),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(
                color="#aab0bf"
            ),
            xaxis=dict(
                showgrid=False
            ),
            yaxis=dict(
                showgrid=True,
                gridcolor="rgba(255,255,255,0.06)",
                tickprefix=currency_symbol
            ),
            showlegend=False
        )

        st.plotly_chart(
            fig,
            width="stretch",
            config={
                "displayModeBar": False
            }
        )


# =========================================================
# CATEGORY DONUT
# =========================================================

with donut_col:

    with st.container(border=True):

        st.html(
            """
            <div class="chart-heading">
                Spending by Category
            </div>

            <div class="chart-description">
                Where most of your money is going.
            </div>
            """
        )

        category_data = (
            filtered_df
            .groupby("Category")["DisplayAmount"]
            .sum()
            .sort_values(ascending=False)
            .reset_index()
        )

        fig = px.pie(
            category_data,
            names="Category",
            values="DisplayAmount",
            hole=0.68
        )

        fig.update_traces(
            textposition="inside",
            textinfo="percent",
            hovertemplate=(
                "%{label}"
                "<br>"
                f"{currency_symbol}%{{value:,.2f}}"
                "<br>"
                "%{percent}"
                "<extra></extra>"
            ),
            marker=dict(
                line=dict(
                    color="#0b0c10",
                    width=3
                )
            )
        )

        fig.update_layout(
            height=360,
            margin=dict(
                l=5,
                r=5,
                t=10,
                b=5
            ),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=-0.08,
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
# CATEGORY RANKING
# =========================================================

st.markdown(
    "<div style='height:18px'></div>",
    unsafe_allow_html=True
)

ranking_col, weekday_col = st.columns(
    [1, 1.65]
)


with ranking_col:

    with st.container(border=True):

        st.html(
            """
            <div class="chart-heading">
                Category Ranking
            </div>

            <div class="chart-description">
                Your biggest spending areas.
            </div>
            """
        )

        ranking = (
            filtered_df
            .groupby("Category")["DisplayAmount"]
            .sum()
            .sort_values()
            .reset_index()
        )

        fig = px.bar(
            ranking,
            x="DisplayAmount",
            y="Category",
            orientation="h"
        )

        fig.update_traces(
            marker_color="#7c3aed",
            hovertemplate=(
                "%{y}"
                "<br>"
                f"{currency_symbol}%{{x:,.2f}}"
                "<extra></extra>"
            )
        )

        fig.update_layout(
            height=330,
            margin=dict(
                l=5,
                r=10,
                t=10,
                b=10
            ),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(
                showgrid=True,
                gridcolor="rgba(255,255,255,0.06)",
                tickprefix=currency_symbol
            ),
            yaxis=dict(
                showgrid=False
            ),
            showlegend=False
        )

        st.plotly_chart(
            fig,
            width="stretch",
            config={
                "displayModeBar": False
            }
        )


# =========================================================
# WEEKDAY ANALYSIS
# =========================================================

with weekday_col:

    with st.container(border=True):

        st.html(
            """
            <div class="chart-heading">
                Spending by Day
            </div>

            <div class="chart-description">
                Which days tend to cost you the most.
            </div>
            """
        )

        weekday_order = [
            "Monday",
            "Tuesday",
            "Wednesday",
            "Thursday",
            "Friday",
            "Saturday",
            "Sunday"
        ]

        weekday_df = filtered_df.copy()

        weekday_df["Weekday"] = (
            weekday_df["Date"]
            .dt.day_name()
        )

        weekday_data = (
            weekday_df
            .groupby("Weekday")["DisplayAmount"]
            .sum()
            .reindex(
                weekday_order,
                fill_value=0
            )
            .reset_index()
        )

        fig = px.bar(
            weekday_data,
            x="Weekday",
            y="DisplayAmount"
        )

        fig.update_traces(
            marker_color="#6366f1",
            hovertemplate=(
                "%{x}"
                "<br>"
                f"{currency_symbol}%{{y:,.2f}}"
                "<extra></extra>"
            )
        )

        fig.update_layout(
            height=330,
            margin=dict(
                l=10,
                r=10,
                t=10,
                b=10
            ),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(
                showgrid=False
            ),
            yaxis=dict(
                showgrid=True,
                gridcolor="rgba(255,255,255,0.06)",
                tickprefix=currency_symbol
            ),
            showlegend=False
        )

        st.plotly_chart(
            fig,
            width="stretch",
            config={
                "displayModeBar": False
            }
        )


# =========================================================
# SMART INSIGHTS HEADER
# =========================================================

st.markdown(
    "<div style='height:20px'></div>",
    unsafe_allow_html=True
)

st.html(
    """
    <div class="section-heading">
        🧠 Smart Insights
    </div>

    <div class="section-description">
        Automatically generated from your spending behaviour.
    </div>
    """
)


# =========================================================
# INSIGHT DATA
# =========================================================

category_totals = (
    filtered_df
    .groupby("Category")["Amount"]
    .sum()
    .sort_values(ascending=False)
)

category_counts = (
    filtered_df
    .groupby("Category")
    .size()
    .sort_values(ascending=False)
)


# ---------------------------------------------------------
# TOP CATEGORY
# ---------------------------------------------------------

top_category = category_totals.index[0]

top_category_amount = float(
    category_totals.iloc[0]
)

top_category_percentage = (
    top_category_amount
    / total_spent
) * 100


# ---------------------------------------------------------
# SECOND CATEGORY
# ---------------------------------------------------------

if len(category_totals) > 1:

    second_category = category_totals.index[1]

    second_category_amount = float(
        category_totals.iloc[1]
    )

else:

    second_category = None
    second_category_amount = 0


# ---------------------------------------------------------
# HIGHEST SPENDING DAY
# ---------------------------------------------------------

daily_totals = (
    filtered_df
    .assign(
        SpendingDay=filtered_df["Date"].dt.date
    )
    .groupby("SpendingDay")["Amount"]
    .sum()
)

highest_day = daily_totals.idxmax()

highest_day_amount = float(
    daily_totals.max()
)


# ---------------------------------------------------------
# WEEKDAY / WEEKEND
# ---------------------------------------------------------

weekday_numbers = (
    filtered_df["Date"].dt.weekday
)

weekend_spending = float(
    filtered_df[
        weekday_numbers >= 5
    ]["Amount"].sum()
)

weekday_spending = float(
    filtered_df[
        weekday_numbers < 5
    ]["Amount"].sum()
)


# ---------------------------------------------------------
# SPENDING FREQUENCY
# ---------------------------------------------------------

days_in_period = max(
    (end_date - start_date).days + 1,
    1
)

transactions_per_day = (
    transaction_count
    / days_in_period
)

daily_spending_rate = (
    total_spent
    / days_in_period
)


# ---------------------------------------------------------
# SMALL EXPENSES
# ---------------------------------------------------------

small_expenses = filtered_df[
    filtered_df["Amount"] < 200
]

small_expense_count = len(
    small_expenses
)

small_expense_total = float(
    small_expenses["Amount"].sum()
)

small_expense_percentage = (
    small_expense_total / total_spent * 100
    if total_spent > 0
    else 0
)


# ---------------------------------------------------------
# UNUSUAL EXPENSE
# ---------------------------------------------------------

historical_category_average = {}

for category in filtered_df["Category"].unique():

    category_history = df[
        df["Category"] == category
    ]

    if len(category_history) > 0:

        historical_category_average[
            category
        ] = float(
            category_history["Amount"].mean()
        )


filtered_df["CategoryAverage"] = (
    filtered_df["Category"]
    .map(historical_category_average)
)

filtered_df["UnusualRatio"] = (
    filtered_df["Amount"]
    /
    filtered_df["CategoryAverage"].replace(
        0,
        pd.NA
    )
)

unusual_candidates = filtered_df[
    filtered_df["UnusualRatio"] >= 2
].copy()


if not unusual_candidates.empty:

    unusual_row = unusual_candidates.loc[
        unusual_candidates["UnusualRatio"].idxmax()
    ]

    unusual_found = True

else:

    unusual_found = False


# ---------------------------------------------------------
# HIGHEST SPENDING WEEKDAY
# ---------------------------------------------------------

weekday_spending_data = (
    filtered_df
    .assign(
        Weekday=filtered_df["Date"].dt.day_name()
    )
    .groupby("Weekday")["Amount"]
    .sum()
    .reindex(
        [
            "Monday",
            "Tuesday",
            "Wednesday",
            "Thursday",
            "Friday",
            "Saturday",
            "Sunday"
        ],
        fill_value=0
    )
)

highest_weekday = (
    weekday_spending_data.idxmax()
)

highest_weekday_amount = float(
    weekday_spending_data.max()
)


# =========================================================
# INSIGHT CARD HELPER
# =========================================================

def insight_card(
    icon,
    icon_class,
    label,
    title,
    text
):

    st.html(
        f"""
        <div class="insight-card">

            <div class="insight-icon {icon_class}">
                {icon}
            </div>

            <div class="insight-content">

                <div class="insight-label">
                    {label}
                </div>

                <div class="insight-title">
                    {title}
                </div>

                <div class="insight-text">
                    {text}
                </div>

            </div>

        </div>
        """
    )


# =========================================================
# ROW 1 — TOP CATEGORY + TREND
# =========================================================

c1, c2 = st.columns(2)


with c1:

    insight_card(
        "🏆",
        "purple",
        "Top spending category",
        top_category,
        f"""
        You spent
        <strong>{format_currency(top_category_amount, display_currency, "INR")}</strong>
        on {top_category}, accounting for
        <strong>{top_category_percentage:.1f}%</strong>
        of your spending.
        """
    )


with c2:

    if spending_change is not None:

        if spending_change > 0:

            trend_title = "Spending is increasing"

            trend_text = (
                f"Your spending is "
                f"<strong>{spending_change:.1f}% higher</strong> "
                f"than the previous period."
            )

            trend_icon = "📈"

        elif spending_change < 0:

            trend_title = "Spending is decreasing"

            trend_text = (
                f"Your spending is "
                f"<strong>{abs(spending_change):.1f}% lower</strong> "
                f"than the previous period."
            )

            trend_icon = "📉"

        else:

            trend_title = "Spending is stable"

            trend_text = (
                "Your spending is almost identical "
                "to the previous period."
            )

            trend_icon = "→"

    else:

        trend_title = "Not enough comparison data"

        trend_text = (
            "Add more historical expenses to compare "
            "your spending across periods."
        )

        trend_icon = "📊"


    insight_card(
        trend_icon,
        "blue",
        "Spending trend",
        trend_title,
        trend_text
    )


# =========================================================
# ROW 2 — UNUSUAL + BIGGEST EXPENSE
# =========================================================

c1, c2 = st.columns(2)


with c1:

    if unusual_found:

        unusual_amount = float(
            unusual_row["Amount"]
        )

        unusual_category = (
            unusual_row["Category"]
        )

        unusual_ratio = float(
            unusual_row["UnusualRatio"]
        )

        unusual_date = (
            unusual_row["Date"]
            .strftime("%d %b %Y")
        )

        unusual_text = (
            f"{format_currency(unusual_amount, display_currency, 'INR')} in "
            f"{unusual_category} is "
            f"<strong>{unusual_ratio:.1f}×</strong> "
            f"your usual {unusual_category} expense. "
            f"Recorded on {unusual_date}."
        )

        insight_card(
            "🚨",
            "red",
            "Unusual expense",
            "Spending spike detected",
            unusual_text
        )

    else:

        insight_card(
            "✅",
            "green",
            "Unusual spending",
            "Nothing unusual detected",
            "Your expenses currently look relatively "
            "consistent with your historical spending."
        )


with c2:

    biggest_category = (
        highest_expense_row["Category"]
    )

    biggest_date = (
        highest_expense_row["Date"]
        .strftime("%d %b %Y")
    )

    insight_card(
        "💸",
        "orange",
        "Biggest expense",
        format_currency(highest_expense, display_currency, "INR"),
        f"""
        Your largest transaction was in
        <strong>{biggest_category}</strong>
        on {biggest_date}.
        """
    )


# =========================================================
# ROW 3 — WEEKEND + FREQUENCY
# =========================================================

c1, c2 = st.columns(2)


with c1:

    if weekend_spending > weekday_spending:

        difference = (
            weekend_spending
            - weekday_spending
        )

        weekend_text = (
            f"You spend more on weekends. "
            f"Weekend spending is "
            f"<strong>{format_currency(weekend_spending, display_currency, 'INR')}</strong> "
            f"versus {format_currency(weekday_spending, display_currency, 'INR')} "
            f"on weekdays — a difference of "
            f"<strong>{format_currency(difference, display_currency, 'INR')}</strong>."
        )

        weekend_title = "Weekend spender"

    elif weekday_spending > weekend_spending:

        difference = (
            weekday_spending
            - weekend_spending
        )

        weekend_text = (
            f"You spend more during weekdays. "
            f"Weekday spending is "
            f"<strong>{format_currency(weekday_spending, display_currency, 'INR')}</strong> "
            f"versus {format_currency(weekend_spending, display_currency, 'INR')} "
            f"on weekends — a difference of "
            f"<strong>{format_currency(difference, display_currency, 'INR')}</strong>."
        )

        weekend_title = "Weekday spender"

    else:

        weekend_text = (
            "Your weekday and weekend spending "
            "is currently balanced."
        )

        weekend_title = "Balanced schedule"


    insight_card(
        "📅",
        "green",
        "Spending pattern",
        weekend_title,
        weekend_text
    )


with c2:

    insight_card(
        "🔥",
        "orange",
        "Spending frequency",
        f"{transactions_per_day:.1f} expenses/day",
        f"""
        You made <strong>{transaction_count}</strong>
        transactions across {days_in_period} days,
        spending an average of
        <strong>{format_currency(daily_spending_rate, display_currency, "INR")}</strong>
        per day.
        """
    )


# =========================================================
# ROW 4 — SMALL EXPENSES + WEEKDAY
# =========================================================

c1, c2 = st.columns(2)


with c1:

    if small_expense_count > 0:

        small_title = (
            "Small expenses add up"
        )

        small_text = (
            f"You made "
            f"<strong>{small_expense_count}</strong> "
            f"purchases under {format_currency(200, display_currency, "INR")}, adding up to "
            f"<strong>{format_currency(small_expense_total, display_currency, 'INR')}</strong> "
            f"({small_expense_percentage:.1f}% of spending)."
        )

    else:

        small_title = (
            "No small-expense pattern"
        )

        small_text = (
            f"You currently have no transactions "
            f"under {format_currency(200, display_currency, 'INR')} in this period."
        )


    insight_card(
        "🧾",
        "purple",
        "Small purchases",
        small_title,
        small_text
    )


with c2:

    insight_card(
        "📆",
        "blue",
        "Most expensive day",
        highest_weekday,
        f"""
        {highest_weekday} is currently your highest-spending
        weekday with <strong>{format_currency(highest_weekday_amount, display_currency, 'INR')}</strong>
        spent.
        """
    )


# =========================================================
# ROW 5 — AVERAGE + CATEGORY CONCENTRATION
# =========================================================

c1, c2 = st.columns(2)


with c1:

    if average_change is not None:

        if average_change > 0:

            avg_title = "Your purchases are getting larger"

            avg_text = (
                f"Your average expense increased from "
                f"<strong>{format_currency(previous_average, display_currency, 'INR')}</strong> "
                f"to <strong>{format_currency(average_expense, display_currency, 'INR')}</strong> "
                f"({average_change:.1f}% increase)."
            )

            avg_icon = "📈"

        elif average_change < 0:

            avg_title = "Your purchases are getting smaller"

            avg_text = (
                f"Your average expense dropped from "
                f"<strong>{format_currency(previous_average, display_currency, 'INR')}</strong> "
                f"to <strong>{format_currency(average_expense, display_currency, 'INR')}</strong> "
                f"({abs(average_change):.1f}% decrease)."
            )

            avg_icon = "📉"

        else:

            avg_title = "Average expense is stable"

            avg_text = (
                f"Your average transaction remains around "
                f"<strong>{format_currency(average_expense, display_currency, 'INR')}</strong>."
            )

            avg_icon = "→"

    else:

        avg_title = "Average expense"

        avg_text = (
            f"Your average transaction is "
            f"<strong>{format_currency(average_expense, display_currency, 'INR')}</strong>."
        )

        avg_icon = "💳"


    insight_card(
        avg_icon,
        "blue",
        "Transaction size",
        avg_title,
        avg_text
    )


with c2:

    if second_category:

        category_gap = (
            top_category_amount
            - second_category_amount
        )

        concentration_text = (
            f"{top_category} is your largest spending category "
            f"at <strong>{top_category_percentage:.1f}%</strong>. "
            f"That's <strong>{format_currency(category_gap, display_currency, 'INR')}</strong> more "
            f"than {second_category}."
        )

    else:

        concentration_text = (
            f"{top_category} represents "
            f"<strong>{top_category_percentage:.1f}%</strong> "
            f"of your spending because it is currently "
            f"your only category."
        )


    insight_card(
        "🎯",
        "purple",
        "Category dependency",
        f"{top_category} dominates",
        concentration_text
    )


# =========================================================
# ROW 6 — CATEGORY FREQUENCY + DAILY RATE
# =========================================================

c1, c2 = st.columns(2)


with c1:

    most_frequent_category = (
        category_counts.index[0]
    )

    most_frequent_count = int(
        category_counts.iloc[0]
    )

    insight_card(
        "🔢",
        "green",
        "Transaction frequency",
        most_frequent_category,
        f"""
        {most_frequent_category} appears in
        <strong>{most_frequent_count}</strong>
        of your {transaction_count} transactions.
        """
    )


with c2:

    insight_card(
        "💰",
        "orange",
        "Daily spending rate",
        f"{format_currency(daily_spending_rate, display_currency, "INR")}/day",
        f"""
        Based on this period, you're spending around
        <strong>{format_currency(daily_spending_rate, display_currency, "INR")}</strong>
        per day on average.
        """
    )


# =========================================================
# FORECAST
# =========================================================

st.markdown(
    "<div style='height:20px'></div>",
    unsafe_allow_html=True
)

st.html(
    """
    <div class="section-heading">
        🔮 Spending Forecast
    </div>

    <div class="section-description">
        A simple projection based on your current spending rate.
    </div>
    """
)


# =========================================================
# MONTHLY FORECAST
# =========================================================

current_month_start = today.replace(day=1)

days_elapsed = today.day

days_in_current_month = (
    today.days_in_month
)

current_month_df = df[
    (df["Date"] >= current_month_start)
    &
    (df["Date"] <= today)
].copy()

current_month_spending = float(
    current_month_df["Amount"].sum()
)

if days_elapsed > 0:

    projected_month_spending = (
        current_month_spending
        / days_elapsed
        * days_in_current_month
    )

else:

    projected_month_spending = 0


forecast_col1, forecast_col2, forecast_col3 = st.columns(3)


with forecast_col1:

    st.html(
        f"""
        <div class="forecast-card">

            <div class="forecast-label">
                This Month
            </div>

            <div class="forecast-value">
                {format_currency(current_month_spending, display_currency, "INR")}
            </div>

            <div class="forecast-note">
                Spent so far
            </div>

        </div>
        """
    )


with forecast_col2:

    st.html(
        f"""
        <div class="forecast-card">

            <div class="forecast-label">
                Daily Rate
            </div>

            <div class="forecast-value">
                {format_currency(
                    current_month_spending / days_elapsed
                    if days_elapsed
                    else 0,
                    display_currency,
                    "INR"
                )}
            </div>

            <div class="forecast-note">
                Current average
            </div>

        </div>
        """
    )


with forecast_col3:

    st.html(
        f"""
        <div class="forecast-card highlight">

            <div class="forecast-label">
                Projected Month
            </div>

            <div class="forecast-value">
                {format_currency(projected_month_spending, display_currency, "INR")}
            </div>

            <div class="forecast-note">
                If current pace continues
            </div>

        </div>
        """
    )


# =========================================================
# CATEGORY TABLE
# =========================================================

st.markdown(
    "<div style='height:20px'></div>",
    unsafe_allow_html=True
)

with st.container(border=True):

    st.html(
        """
        <div class="chart-heading">
            📋 Category Breakdown
        </div>

        <div class="chart-description">
            Detailed breakdown of your spending categories.
        </div>
        """
    )

    category_breakdown = (
        filtered_df
        .groupby("Category")
        .agg(
            Amount=("Amount", "sum"),
            Transactions=("Amount", "count"),
            Average=("Amount", "mean")
        )
        .sort_values(
            "Amount",
            ascending=False
        )
        .reset_index()
    )

    category_breakdown["Share"] = (
        category_breakdown["Amount"]
        / total_spent
        * 100
    )

    display_df = category_breakdown.copy()

    display_df["Amount"] = (
        display_df["Amount"]
        .map(lambda x: format_currency(x, display_currency, "INR"))
    )

    display_df["Average"] = (
        display_df["Average"]
        .map(lambda x: format_currency(x, display_currency, "INR"))
    )

    display_df["Share"] = (
        display_df["Share"]
        .map(lambda x: f"{x:.1f}%")
    )

    display_df.columns = [
        "Category",
        "Total Spent",
        "Transactions",
        "Average",
        "Share"
    ]

    st.dataframe(
        display_df,
        width="stretch",
        hide_index=True
    )


# =========================================================
# CSS
# =========================================================

st.html(
    """
    <style>

    /* ==============================
       HEADER
       ============================== */

    .analytics-header {

        display: flex;

        justify-content: space-between;

        align-items: flex-start;

        gap: 20px;

    }


    .analytics-title {

        font-size: 32px;

        font-weight: 750;

        color: #f4f5f7;

        letter-spacing: -0.035em;

    }


    .analytics-subtitle {

        margin-top: 7px;

        color: #777f8f;

        font-size: 13px;

    }


    .analytics-badge {

        padding: 9px 13px;

        border-radius: 999px;

        background:
            rgba(124,58,237,0.10);

        border:
            1px solid
            rgba(124,58,237,0.18);

        color: #a78bfa;

        font-size: 11px;

        font-weight: 600;

        white-space: nowrap;

    }


    /* ==============================
       FILTER
       ============================== */

    .filter-heading {

        color: #f4f5f7;

        font-size: 15px;

        font-weight: 700;

    }


    .filter-description {

        color: #777f8f;

        font-size: 11px;

        margin-top: 3px;

        margin-bottom: 16px;

    }


    .period-info {

        height: 67px;

        display: flex;

        flex-direction: column;

        justify-content: center;

        padding: 0 14px;

        border-radius: 9px;

        background:
            rgba(255,255,255,0.025);

        border:
            1px solid
            rgba(255,255,255,0.06);

    }


    .period-info span {

        color: #777f8f;

        font-size: 10px;

    }


    .period-info strong {

        color: #e8eaf0;

        font-size: 12px;

        margin-top: 4px;

    }


    /* ==============================
       METRICS
       ============================== */

    .metric-card {

        min-height: 112px;

        padding: 19px;

        border-radius: 14px;

        background:
            linear-gradient(
                145deg,
                rgba(255,255,255,0.035),
                rgba(255,255,255,0.015)
            );

        border:
            1px solid
            rgba(255,255,255,0.08);

    }


    .metric-label {

        color: #8b93a5;

        font-size: 11px;

    }


    .metric-value {

        color: #e9ebf1;

        font-size: 25px;

        font-weight: 750;

        margin-top: 8px;

        letter-spacing: -0.02em;

    }


    .metric-note {

        color: #656c7b;

        font-size: 10px;

        margin-top: 5px;

    }


    /* ==============================
       COMPARISON
       ============================== */

    .comparison-card {

        display: flex;

        align-items: center;

        gap: 13px;

        padding: 14px 17px;

        border-radius: 13px;

        background:
            rgba(255,255,255,0.02);

        border:
            1px solid
            rgba(255,255,255,0.07);

    }


    .comparison-icon {

        width: 36px;

        height: 36px;

        min-width: 36px;

        border-radius: 10px;

        display: flex;

        align-items: center;

        justify-content: center;

        font-size: 18px;

        font-weight: 700;

    }


    .comparison-icon.positive {

        color: #34d399;

        background:
            rgba(52,211,153,0.10);

    }


    .comparison-icon.negative {

        color: #fb7185;

        background:
            rgba(251,113,133,0.10);

    }


    .comparison-icon.neutral {

        color: #a78bfa;

        background:
            rgba(167,139,250,0.10);

    }


    .comparison-title {

        color: #dfe2e9;

        font-size: 12px;

        font-weight: 600;

    }


    .comparison-text {

        color: #777f8f;

        font-size: 11px;

        margin-top: 3px;

    }


    .comparison-amount {

        margin-left: auto;

        color: #dfe2e9;

        font-size: 13px;

        font-weight: 650;

        text-align: right;

    }


    .comparison-amount span {

        display: block;

        color: #656c7b;

        font-size: 9px;

        font-weight: 400;

        margin-top: 2px;

    }


    /* ==============================
       CHARTS
       ============================== */

    .chart-heading {

        color: #f1f2f5;

        font-size: 15px;

        font-weight: 700;

    }


    .chart-description {

        color: #6f7685;

        font-size: 10px;

        margin-top: 3px;

        margin-bottom: 8px;

    }


    /* ==============================
       SECTIONS
       ============================== */

    .section-heading {

        color: #f1f2f5;

        font-size: 17px;

        font-weight: 700;

    }


    .section-description {

        color: #6f7685;

        font-size: 11px;

        margin-top: 3px;

        margin-bottom: 13px;

    }


    /* ==============================
       INSIGHTS
       ============================== */

    .insight-card {

        min-height: 120px;

        display: flex;

        gap: 14px;

        padding: 17px;

        border-radius: 14px;

        background:
            linear-gradient(
                145deg,
                rgba(255,255,255,0.035),
                rgba(255,255,255,0.015)
            );

        border:
            1px solid
            rgba(255,255,255,0.07);

        margin-bottom: 10px;

    }


    .insight-icon {

        width: 40px;

        height: 40px;

        min-width: 40px;

        border-radius: 11px;

        display: flex;

        align-items: center;

        justify-content: center;

        font-size: 19px;

    }


    .insight-icon.purple {

        background:
            rgba(124,58,237,0.12);

    }


    .insight-icon.blue {

        background:
            rgba(59,130,246,0.12);

    }


    .insight-icon.green {

        background:
            rgba(34,197,94,0.12);

    }


    .insight-icon.orange {

        background:
            rgba(249,115,22,0.12);

    }


    .insight-icon.red {

        background:
            rgba(239,68,68,0.12);

    }


    .insight-label {

        color: #737b8b;

        font-size: 10px;

        font-weight: 600;

        text-transform: uppercase;

        letter-spacing: 0.05em;

    }


    .insight-title {

        color: #eceef2;

        font-size: 15px;

        font-weight: 700;

        margin-top: 3px;

    }


    .insight-text {

        color: #7c8494;

        font-size: 11px;

        line-height: 1.6;

        margin-top: 4px;

    }


    .insight-text strong {

        color: #c6c9d1;

    }


    /* ==============================
       FORECAST
       ============================== */

    .forecast-card {

        min-height: 115px;

        padding: 19px;

        border-radius: 14px;

        background:
            rgba(255,255,255,0.025);

        border:
            1px solid
            rgba(255,255,255,0.07);

    }


    .forecast-card.highlight {

        background:
            linear-gradient(
                135deg,
                rgba(99,102,241,0.12),
                rgba(124,58,237,0.08)
            );

        border:
            1px solid
            rgba(124,58,237,0.25);

    }


    .forecast-label {

        color: #777f8f;

        font-size: 10px;

        text-transform: uppercase;

        letter-spacing: 0.05em;

    }


    .forecast-value {

        color: #eceef2;

        font-size: 22px;

        font-weight: 750;

        margin-top: 9px;

    }


    .forecast-note {

        color: #656c7b;

        font-size: 10px;

        margin-top: 4px;

    }


    /* ==============================
       EMPTY
       ============================== */

    .empty-analytics {

        padding: 90px 25px;

        text-align: center;

        border-radius: 16px;

        border:
            1px solid
            rgba(255,255,255,0.07);

        background:
            rgba(255,255,255,0.015);

        margin-top: 20px;

    }


    .empty-analytics-icon {

        font-size: 42px;

        margin-bottom: 15px;

    }


    .empty-analytics-title {

        color: #eceef2;

        font-size: 18px;

        font-weight: 700;

    }


    .empty-analytics-text {

        max-width: 450px;

        margin: 7px auto 0;

        color: #6f7685;

        font-size: 12px;

        line-height: 1.6;

    }

    </style>
    """
)