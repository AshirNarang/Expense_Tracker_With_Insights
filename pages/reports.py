import streamlit as st
import pandas as pd
import plotly.express as px
from io import BytesIO

from services import expense_service
import database
from utils.currency import format_currency, convert_currency, get_currency_symbol


# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="Reports",
    page_icon="📑",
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
# LOAD DATA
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
# HEADER
# =========================================================

st.html(
    """
    <div class="reports-header">

        <div>

            <div class="reports-title">
                Reports
            </div>

            <div class="reports-subtitle">
                Generate a detailed overview of your spending
                and export it whenever you need.
            </div>

        </div>

        <div class="reports-badge">
            📑 Financial Report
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
        <div class="empty-report">

            <div class="empty-report-icon">
                📑
            </div>

            <div class="empty-report-title">
                No data to report yet
            </div>

            <div class="empty-report-text">
                Add some expenses first and your financial
                reports will appear here.
            </div>

        </div>
        """
    )

    st.stop()


# =========================================================
# REPORT CONTROLS
# =========================================================

st.markdown(
    "<div style='height:12px'></div>",
    unsafe_allow_html=True
)

with st.container(border=True):

    st.html(
        """
        <div class="control-heading">
            ⚙️ Report Settings
        </div>

        <div class="control-description">
            Select the period and categories you want included.
        </div>
        """
    )

    period_col, category_col, format_col = st.columns(
        [1.2, 1.2, 1.2]
    )


    with period_col:

        report_period = st.selectbox(
            "Report Period",
            [
                "This Month",
                "Last Month",
                "Last 3 Months",
                "This Year",
                "All Time",
                "Custom Range"
            ],
            key="report_period"
        )


    with category_col:

        report_categories = st.multiselect(
            "Categories",
            sorted(
                df["Category"].unique().tolist()
            ),
            placeholder="All categories",
            key="report_categories"
        )


    with format_col:

        export_format = st.selectbox(
            "Export Format",
            [
                "CSV",
                "Excel"
            ],
            key="report_export_format"
        )


    if report_period == "Custom Range":

        custom_range = st.date_input(
            "Custom Date Range",
            value=(
                df["Date"].min().date(),
                df["Date"].max().date()
            ),
            key="report_custom_range"
        )

    else:

        custom_range = None


# =========================================================
# CALCULATE REPORT PERIOD
# =========================================================

today = pd.Timestamp.today().normalize()


if report_period == "This Month":

    report_start = today.replace(day=1)
    report_end = today


elif report_period == "Last Month":

    first_this_month = today.replace(day=1)

    report_end = (
        first_this_month
        - pd.Timedelta(days=1)
    )

    report_start = report_end.replace(day=1)


elif report_period == "Last 3 Months":

    report_end = today

    report_start = (
        today
        - pd.DateOffset(months=3)
    ).normalize()


elif report_period == "This Year":

    report_start = today.replace(
        month=1,
        day=1
    )

    report_end = today


elif report_period == "All Time":

    report_start = df["Date"].min().normalize()
    report_end = df["Date"].max().normalize()


else:

    if custom_range and len(custom_range) == 2:

        report_start = pd.Timestamp(
            custom_range[0]
        )

        report_end = pd.Timestamp(
            custom_range[1]
        )

    else:

        report_start = df["Date"].min().normalize()
        report_end = df["Date"].max().normalize()


# =========================================================
# FILTER REPORT DATA
# =========================================================

report_df = df[
    (df["Date"] >= report_start)
    &
    (df["Date"] < report_end + pd.Timedelta(days=1))
].copy()


if report_categories:

    report_df = report_df[
        report_df["Category"].isin(
            report_categories
        )
    ]


# =========================================================
# EMPTY REPORT
# =========================================================

if report_df.empty:

    st.html(
        """
        <div class="empty-report">

            <div class="empty-report-icon">
                🔎
            </div>

            <div class="empty-report-title">
                No expenses found
            </div>

            <div class="empty-report-text">
                There are no transactions matching the
                selected report settings.
            </div>

        </div>
        """
    )

    st.stop()


# Convert the stored INR amounts to the user's selected
# display currency using the live exchange-rate API.
report_df["DisplayAmount"] = (
    report_df["Amount"]
    .apply(
        lambda amount: float(
            convert_currency(
                amount,
                from_currency="INR",
                to_currency=display_currency
            )
        )
    )
)


# =========================================================
# REPORT SUMMARY
# =========================================================

total_spent = float(
    report_df["DisplayAmount"].sum()
)

transaction_count = len(
    report_df
)

average_expense = (
    total_spent / transaction_count
    if transaction_count
    else 0
)

largest_expense = float(
    report_df["DisplayAmount"].max()
)

largest_row = report_df.loc[
    report_df["DisplayAmount"].idxmax()
]

top_category = (
    report_df
    .groupby("Category")["DisplayAmount"]
    .sum()
    .idxmax()
)


# =========================================================
# REPORT DOCUMENT HEADER
# =========================================================

st.markdown(
    "<div style='height:18px'></div>",
    unsafe_allow_html=True
)

st.html(
    f"""
    <div class="report-document">

        <div class="document-top">

            <div>

                <div class="document-brand">
                    💰 EXPENSE TRACKER
                </div>

                <div class="document-title">
                    Spending Report
                </div>

                <div class="document-period">
                    {report_start.strftime("%d %b %Y")}
                    →
                    {report_end.strftime("%d %b %Y")}
                </div>

            </div>

            <div class="document-meta">

                <div>
                    Prepared for
                </div>

                <strong>
                    {user.get("name", "User")}
                </strong>

                <div class="generated">
                    Generated {today.strftime("%d %b %Y")}
                </div>

            </div>

        </div>

    </div>
    """
)


# =========================================================
# SUMMARY CARDS
# =========================================================

st.markdown(
    "<div style='height:12px'></div>",
    unsafe_allow_html=True
)

c1, c2, c3, c4 = st.columns(4)


with c1:

    st.html(
        f"""
        <div class="summary-card">

            <div class="summary-label">
                Total Spending
            </div>

            <div class="summary-value">
                {format_currency(total_spent, display_currency, display_currency)}
            </div>

        </div>
        """
    )


with c2:

    st.html(
        f"""
        <div class="summary-card">

            <div class="summary-label">
                Transactions
            </div>

            <div class="summary-value">
                {transaction_count:,}
            </div>

        </div>
        """
    )


with c3:

    st.html(
        f"""
        <div class="summary-card">

            <div class="summary-label">
                Average Expense
            </div>

            <div class="summary-value">
                {format_currency(average_expense, display_currency, display_currency)}
            </div>

        </div>
        """
    )


with c4:

    st.html(
        f"""
        <div class="summary-card">

            <div class="summary-label">
                Top Category
            </div>

            <div class="summary-value category-value">
                {top_category}
            </div>

        </div>
        """
    )


# =========================================================
# CHARTS
# =========================================================

st.markdown(
    "<div style='height:18px'></div>",
    unsafe_allow_html=True
)

chart_col1, chart_col2 = st.columns(
    [1.35, 1]
)


# =========================================================
# SPENDING TREND
# =========================================================

with chart_col1:

    with st.container(border=True):

        st.html(
            """
            <div class="chart-heading">
                📈 Spending Trend
            </div>

            <div class="chart-description">
                Spending throughout the selected report period.
            </div>
            """
        )

        range_days = (
            report_end - report_start
        ).days + 1

        trend_df = report_df.copy()

        if range_days <= 31:

            trend_df["Period"] = (
                trend_df["Date"].dt.date
            )

        elif range_days <= 120:

            trend_df["Period"] = (
                trend_df["Date"]
                .dt.to_period("W")
                .dt.start_time
            )

        else:

            trend_df["Period"] = (
                trend_df["Date"]
                .dt.to_period("M")
                .dt.start_time
            )

        trend_data = (
            trend_df
            .groupby("Period")["DisplayAmount"]
            .sum()
            .reset_index()
        )

        fig = px.line(
            trend_data,
            x="Period",
            y="DisplayAmount",
            markers=True
        )

        fig.update_traces(
            line=dict(
                color="#7c3aed",
                width=3
            ),
            marker=dict(
                size=7
            ),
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
# CATEGORY CHART
# =========================================================

with chart_col2:

    with st.container(border=True):

        st.html(
            """
            <div class="chart-heading">
                🍔 Category Breakdown
            </div>

            <div class="chart-description">
                How your total spending is distributed.
            </div>
            """
        )

        category_data = (
            report_df
            .groupby("Category")["DisplayAmount"]
            .sum()
            .sort_values(
                ascending=False
            )
            .reset_index()
        )

        fig = px.pie(
            category_data,
            names="Category",
            values="DisplayAmount",
            hole=0.65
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
            height=330,
            margin=dict(
                l=5,
                r=5,
                t=5,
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
# CATEGORY BREAKDOWN TABLE
# =========================================================

st.markdown(
    "<div style='height:18px'></div>",
    unsafe_allow_html=True
)

with st.container(border=True):

    st.html(
        """
        <div class="chart-heading">
            📊 Category Summary
        </div>

        <div class="chart-description">
            Detailed breakdown of spending by category.
        </div>
        """
    )

    category_summary = (
        report_df
        .groupby("Category")
        .agg(
            Total=("DisplayAmount", "sum"),
            Transactions=("DisplayAmount", "count"),
            Average=("DisplayAmount", "mean")
        )
        .sort_values(
            "Total",
            ascending=False
        )
        .reset_index()
    )

    category_summary["Share"] = (
        category_summary["Total"]
        / total_spent
        * 100
    )

    display_category = category_summary.copy()

    display_category["Total"] = (
        display_category["Total"]
        .map(lambda x: format_currency(x, display_currency, display_currency))
    )

    display_category["Average"] = (
        display_category["Average"]
        .map(lambda x: format_currency(x, display_currency, display_currency))
    )

    display_category["Share"] = (
        display_category["Share"]
        .map(lambda x: f"{x:.1f}%")
    )

    display_category.columns = [
        "Category",
        "Total Spent",
        "Transactions",
        "Average",
        "Share"
    ]

    st.dataframe(
        display_category,
        width="stretch",
        hide_index=True
    )


# =========================================================
# HIGHLIGHTS
# =========================================================

st.markdown(
    "<div style='height:18px'></div>",
    unsafe_allow_html=True
)

st.html(
    """
    <div class="section-heading">
        ✦ Report Highlights
    </div>

    <div class="section-description">
        Key takeaways from this report.
    </div>
    """
)


h1, h2, h3 = st.columns(3)


with h1:

    st.html(
        f"""
        <div class="highlight-card">

            <div class="highlight-icon">
                🏆
            </div>

            <div class="highlight-label">
                Biggest Category
            </div>

            <div class="highlight-title">
                {top_category}
            </div>

            <div class="highlight-text">
                {format_currency(
                    float(category_data.iloc[0]["DisplayAmount"]),
                    display_currency,
                    display_currency
                )} spent in this category.
            </div>

        </div>
        """
    )


with h2:

    st.html(
        f"""
        <div class="highlight-card">

            <div class="highlight-icon">
                💸
            </div>

            <div class="highlight-label">
                Largest Transaction
            </div>

            <div class="highlight-title">
                {format_currency(largest_expense, display_currency, display_currency)}
            </div>

            <div class="highlight-text">
                {largest_row["Category"]} ·
                {largest_row["Date"].strftime("%d %b %Y")}
            </div>

        </div>
        """
    )


with h3:

    report_days = max(
        (report_end - report_start).days + 1,
        1
    )

    daily_average = (
        total_spent / report_days
    )

    st.html(
        f"""
        <div class="highlight-card">

            <div class="highlight-icon">
                📅
            </div>

            <div class="highlight-label">
                Daily Average
            </div>

            <div class="highlight-title">
                {format_currency(daily_average, display_currency, display_currency)}
            </div>

            <div class="highlight-text">
                Average spending per day during
                this report period.
            </div>

        </div>
        """
    )


# =========================================================
# TRANSACTION DETAILS
# =========================================================

st.markdown(
    "<div style='height:18px'></div>",
    unsafe_allow_html=True
)

with st.container(border=True):

    st.html(
        """
        <div class="chart-heading">
            🧾 Transaction Details
        </div>

        <div class="chart-description">
            Every transaction included in this report.
        </div>
        """
    )

    transaction_display = report_df.copy()

    transaction_display["Date"] = (
        transaction_display["Date"]
        .dt.strftime("%d %b %Y")
    )

    # Display the converted amount, not the raw INR amount.
    transaction_display["Amount"] = (
        transaction_display["DisplayAmount"]
        .map(
            lambda x: format_currency(
                x,
                display_currency,
                display_currency
            )
        )
    )

    transaction_display = transaction_display[
        [
            "ID",
            "Date",
            "Category",
            "Amount",
            "Description"
        ]
    ]

    st.dataframe(
        transaction_display,
        width="stretch",
        hide_index=True,
        height=400
    )


# =========================================================
# EXPORT FUNCTIONS
# =========================================================

def prepare_export_dataframe(dataframe):
    """Prepare report data for CSV/Excel export."""

    export_df = dataframe.copy()

    export_df["Date"] = (
        pd.to_datetime(export_df["Date"], errors="coerce")
        .dt.strftime("%Y-%m-%d")
    )

    export_df["Original Amount (INR)"] = (
        export_df["Amount"].astype(float)
    )

    converted_column = f"Converted Amount ({display_currency})"

    export_df[converted_column] = (
        export_df["Amount"]
        .astype(float)
        .apply(
            lambda amount: float(
                convert_currency(
                    amount,
                    from_currency="INR",
                    to_currency=display_currency
                )
            )
        )
    )

    export_df["Currency"] = display_currency

    return export_df[
        [
            "ID",
            "Date",
            "Category",
            "Original Amount (INR)",
            converted_column,
            "Currency",
            "Description"
        ]
    ]


def create_excel(dataframe):

    output = BytesIO()

    export_df = prepare_export_dataframe(dataframe)

    with pd.ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:

        export_df.to_excel(
            writer,
            index=False,
            sheet_name="Transactions"
        )

        converted_column = f"Converted Amount ({display_currency})"

        category_export = (
            export_df
            .groupby("Category")
            .agg(
                Total_Spent=(converted_column, "sum"),
                Transactions=(converted_column, "count"),
                Average=(converted_column, "mean")
            )
            .reset_index()
        )

        category_export.to_excel(
            writer,
            index=False,
            sheet_name="Category Summary"
        )

    output.seek(0)

    return output


def create_csv(dataframe):

    export_df = prepare_export_dataframe(dataframe)

    return export_df.to_csv(
        index=False
    ).encode("utf-8")


# =========================================================
# EXPORT SECTION
# =========================================================

st.markdown(
    "<div style='height:20px'></div>",
    unsafe_allow_html=True
)

with st.container(border=True):

    st.html(
        """
        <div class="export-heading">
            📥 Export Report
        </div>

        <div class="export-description">
            Download the transactions included in this report.
        </div>
        """
    )

    export_col1, export_col2, export_col3 = st.columns(
        [1, 1, 2]
    )


    with export_col1:

        csv_data = create_csv(
            report_df
        )

        st.download_button(
            "⬇️ Download CSV",
            data=csv_data,
            file_name=(
                f"expense_report_"
                f"{report_start.strftime('%Y%m%d')}_"
                f"{report_end.strftime('%Y%m%d')}.csv"
            ),
            mime="text/csv",
            width="stretch"
        )


    with export_col2:

        excel_data = create_excel(
            report_df
        )

        st.download_button(
            "⬇️ Download Excel",
            data=excel_data,
            file_name=(
                f"expense_report_"
                f"{report_start.strftime('%Y%m%d')}_"
                f"{report_end.strftime('%Y%m%d')}.xlsx"
            ),
            mime=(
                "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            ),
            width="stretch"
        )


    with export_col3:

        st.html(
            """
            <div class="export-note">
                💡 <strong>Tip:</strong>
                Use CSV for quick data analysis and Excel
                when you want a structured report with
                category summaries.
            </div>
            """
        )


# =========================================================
# CSS
# =========================================================

st.html(
    """
    <style>

    /* =========================================
       HEADER
       ========================================= */

    .reports-header {

        display: flex;

        justify-content: space-between;

        align-items: flex-start;

        gap: 20px;
    }


    .reports-title {

        font-size: 32px;

        font-weight: 750;

        color: #f4f5f7;

        letter-spacing: -0.035em;
    }


    .reports-subtitle {

        margin-top: 7px;

        color: #777f8f;

        font-size: 13px;
    }


    .reports-badge {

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


    /* =========================================
       CONTROLS
       ========================================= */

    .control-heading {

        color: #f4f5f7;

        font-size: 15px;

        font-weight: 700;
    }


    .control-description {

        color: #777f8f;

        font-size: 11px;

        margin-top: 3px;

        margin-bottom: 16px;
    }


    /* =========================================
       REPORT DOCUMENT
       ========================================= */

    .report-document {

        padding: 23px;

        border-radius: 16px;

        background:
            linear-gradient(
                135deg,
                rgba(124,58,237,0.10),
                rgba(255,255,255,0.025)
            );

        border:
            1px solid
            rgba(124,58,237,0.18);
    }


    .document-top {

        display: flex;

        justify-content: space-between;

        align-items: flex-start;
    }


    .document-brand {

        color: #a78bfa;

        font-size: 10px;

        font-weight: 750;

        letter-spacing: 0.08em;
    }


    .document-title {

        color: #f4f5f7;

        font-size: 24px;

        font-weight: 750;

        margin-top: 7px;
    }


    .document-period {

        color: #777f8f;

        font-size: 12px;

        margin-top: 4px;
    }


    .document-meta {

        text-align: right;

        color: #777f8f;

        font-size: 10px;

        line-height: 1.7;
    }


    .document-meta strong {

        display: block;

        color: #e8eaf0;

        font-size: 12px;
    }


    .generated {

        margin-top: 3px;

        color: #656c7b;
    }


    /* =========================================
       SUMMARY
       ========================================= */

    .summary-card {

        min-height: 105px;

        padding: 18px;

        border-radius: 13px;

        background:
            rgba(255,255,255,0.025);

        border:
            1px solid
            rgba(255,255,255,0.07);
    }


    .summary-label {

        color: #777f8f;

        font-size: 10px;

        text-transform: uppercase;

        letter-spacing: 0.04em;
    }


    .summary-value {

        color: #eceef2;

        font-size: 23px;

        font-weight: 750;

        margin-top: 9px;
    }


    .category-value {

        font-size: 18px;

        padding-top: 3px;
    }


    /* =========================================
       CHARTS
       ========================================= */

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


    /* =========================================
       HIGHLIGHTS
       ========================================= */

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


    .highlight-card {

        min-height: 145px;

        padding: 18px;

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
    }


    .highlight-icon {

        font-size: 20px;

        margin-bottom: 9px;
    }


    .highlight-label {

        color: #737b8b;

        font-size: 9px;

        text-transform: uppercase;

        letter-spacing: 0.05em;

        font-weight: 650;
    }


    .highlight-title {

        color: #eceef2;

        font-size: 16px;

        font-weight: 700;

        margin-top: 4px;
    }


    .highlight-text {

        color: #777f8f;

        font-size: 11px;

        line-height: 1.5;

        margin-top: 5px;
    }


    /* =========================================
       EXPORT
       ========================================= */

    .export-heading {

        color: #f4f5f7;

        font-size: 15px;

        font-weight: 700;
    }


    .export-description {

        color: #777f8f;

        font-size: 11px;

        margin-top: 3px;

        margin-bottom: 15px;
    }


    .export-note {

        padding: 10px 13px;

        border-radius: 9px;

        background:
            rgba(124,58,237,0.07);

        border:
            1px solid
            rgba(124,58,237,0.12);

        color: #777f8f;

        font-size: 10px;

        line-height: 1.5;
    }


    .export-note strong {

        color: #c4b5fd;
    }


    /* =========================================
       EMPTY
       ========================================= */

    .empty-report {

        padding: 85px 25px;

        text-align: center;

        border-radius: 16px;

        border:
            1px solid
            rgba(255,255,255,0.07);

        background:
            rgba(255,255,255,0.015);

        margin-top: 20px;
    }


    .empty-report-icon {

        font-size: 42px;

        margin-bottom: 14px;
    }


    .empty-report-title {

        color: #eceef2;

        font-size: 18px;

        font-weight: 700;
    }


    .empty-report-text {

        max-width: 460px;

        margin: 7px auto 0;

        color: #6f7685;

        font-size: 12px;

        line-height: 1.6;
    }

    </style>
    """
)