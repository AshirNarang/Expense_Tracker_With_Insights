import pandas as pd

from services.expense_service import get_expenses


# =========================================================
# HELPER
# =========================================================

def _get_dataframe():

    expenses = get_expenses()

    if not expenses:
        return pd.DataFrame(
            columns=[
                "ID",
                "Date",
                "Category",
                "Amount",
                "Description"
            ]
        )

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

    df["Date"] = pd.to_datetime(df["Date"])

    df["Amount"] = pd.to_numeric(
        df["Amount"],
        errors="coerce"
    )

    df["Amount"] = df["Amount"].fillna(0)

    return df


# =========================================================
# DASHBOARD STATS
# =========================================================

def get_dashboard_stats():

    df = _get_dataframe()

    if df.empty:

        return {
            "total_expense": 0,
            "transaction_count": 0,
            "average_expense": 0,
            "monthly_expense": 0,
            "highest_expense": 0,
            "top_category": "None",
            "previous_month_expense": 0,
            "monthly_change": None,
            "top_category_percentage": 0,
            "largest_expense_description": "",
            "largest_expense_date": None,
            "most_expensive_day": None,
            "daily_average": 0
        }


    # -----------------------------------------------------
    # BASIC STATS
    # -----------------------------------------------------

    total_expense = float(
        df["Amount"].sum()
    )

    transaction_count = len(df)

    average_expense = float(
        df["Amount"].mean()
    )

    highest_expense = float(
        df["Amount"].max()
    )


    # -----------------------------------------------------
    # CURRENT MONTH
    # -----------------------------------------------------

    today = pd.Timestamp.today()

    current_month = today.month

    current_year = today.year

    current_month_df = df[
        (df["Date"].dt.month == current_month)
        &
        (df["Date"].dt.year == current_year)
    ]

    monthly_expense = float(
        current_month_df["Amount"].sum()
    )


    # -----------------------------------------------------
    # PREVIOUS MONTH
    # -----------------------------------------------------

    previous_month_date = today - pd.DateOffset(
        months=1
    )

    previous_month = previous_month_date.month

    previous_year = previous_month_date.year

    previous_month_df = df[
        (df["Date"].dt.month == previous_month)
        &
        (df["Date"].dt.year == previous_year)
    ]

    previous_month_expense = float(
        previous_month_df["Amount"].sum()
    )


    if previous_month_expense > 0:

        monthly_change = (
            (
                monthly_expense
                - previous_month_expense
            )
            / previous_month_expense
        ) * 100

    else:

        monthly_change = None


    # -----------------------------------------------------
    # TOP CATEGORY
    # -----------------------------------------------------

    category_totals = (
        df.groupby("Category")["Amount"]
        .sum()
        .sort_values(ascending=False)
    )

    top_category = category_totals.index[0]

    top_category_amount = float(
        category_totals.iloc[0]
    )

    top_category_percentage = (
        top_category_amount
        / total_expense
    ) * 100 if total_expense else 0


    # -----------------------------------------------------
    # LARGEST EXPENSE
    # -----------------------------------------------------

    largest_row = df.loc[
        df["Amount"].idxmax()
    ]

    largest_expense_description = (
        str(largest_row["Description"])
        if pd.notna(largest_row["Description"])
        and str(largest_row["Description"]).strip()
        else str(largest_row["Category"])
    )

    largest_expense_date = largest_row["Date"]


    # -----------------------------------------------------
    # MOST EXPENSIVE DAY
    # -----------------------------------------------------

    daily_totals = (
        df.groupby("Date")["Amount"]
        .sum()
        .sort_values(ascending=False)
    )

    most_expensive_day = daily_totals.index[0]


    # -----------------------------------------------------
    # DAILY AVERAGE
    # -----------------------------------------------------

    date_range = (
        df["Date"].max()
        - df["Date"].min()
    ).days + 1

    daily_average = (
        total_expense / date_range
        if date_range > 0
        else total_expense
    )


    return {

        "total_expense": total_expense,

        "transaction_count": transaction_count,

        "average_expense": average_expense,

        "monthly_expense": monthly_expense,

        "highest_expense": highest_expense,

        "top_category": top_category,

        "previous_month_expense":
            previous_month_expense,

        "monthly_change":
            monthly_change,

        "top_category_percentage":
            top_category_percentage,

        "largest_expense_description":
            largest_expense_description,

        "largest_expense_date":
            largest_expense_date,

        "most_expensive_day":
            most_expensive_day,

        "daily_average":
            daily_average
    }


# =========================================================
# RECENT TRANSACTIONS
# =========================================================

def get_recent_transactions(limit=5):

    df = _get_dataframe()

    if df.empty:
        return df

    return (
        df.sort_values(
            "Date",
            ascending=False
        )
        .head(limit)
    )


# =========================================================
# MONTHLY CHART
# =========================================================

def get_monthly_chart_data():

    df = _get_dataframe()

    if df.empty:
        return pd.DataFrame(
            columns=["Date", "Amount"]
        )

    monthly = (
        df.assign(
            Month=df["Date"].dt.to_period("M")
        )
        .groupby("Month", as_index=False)["Amount"]
        .sum()
    )

    monthly["Date"] = monthly["Month"].dt.to_timestamp()

    monthly = monthly[
        ["Date", "Amount"]
    ]

    return monthly

# =========================================================
# CATEGORY CHART
# =========================================================

def get_category_chart_data():

    df = _get_dataframe()

    if df.empty:
        return pd.DataFrame()

    category = (
        df.groupby("Category")["Amount"]
        .sum()
        .sort_values(
            ascending=False
        )
        .reset_index()
    )

    return category


# =========================================================
# SMART INSIGHTS
# =========================================================

def get_dashboard_insights():

    stats = get_dashboard_stats()

    if stats["transaction_count"] == 0:

        return []


    insights = []


    # -----------------------------------------------------
    # TOP CATEGORY
    # -----------------------------------------------------

    insights.append({
        "icon": "🏷️",
        "title": "Top spending category",
        "text": (
            f"{stats['top_category']} accounts for "
            f"{stats['top_category_percentage']:.0f}% "
            f"of your total spending."
        )
    })


    # -----------------------------------------------------
    # MONTHLY CHANGE
    # -----------------------------------------------------

    change = stats["monthly_change"]

    if change is not None:

        if change > 0:

            insights.append({
                "icon": "📈",
                "title": "Spending is up",
                "text": (
                    f"You've spent {abs(change):.0f}% more "
                    f"this month than last month."
                )
            })

        elif change < 0:

            insights.append({
                "icon": "📉",
                "title": "Nice progress",
                "text": (
                    f"You've spent {abs(change):.0f}% less "
                    f"this month than last month."
                )
            })

        else:

            insights.append({
                "icon": "➡️",
                "title": "Spending is steady",
                "text": (
                    "Your spending is roughly the same "
                    "as last month."
                )
            })

    else:

        insights.append({
            "icon": "📅",
            "title": "Monthly tracking",
            "text": (
                "Keep recording expenses to compare "
                "your spending month over month."
            )
        })


    # -----------------------------------------------------
    # LARGEST EXPENSE
    # -----------------------------------------------------

    largest_date = stats[
        "largest_expense_date"
    ]

    date_text = (
        largest_date.strftime("%d %b %Y")
        if largest_date is not None
        else ""
    )

    insights.append({
        "icon": "💸",
        "title": "Largest expense",
        "text": (
            f"Your largest transaction was "
            f"₹{stats['highest_expense']:,.2f} "
            f"on {date_text}."
        )
    })


    # -----------------------------------------------------
    # DAILY AVERAGE
    # -----------------------------------------------------

    insights.append({
        "icon": "📊",
        "title": "Daily spending average",
        "text": (
            f"You're averaging approximately "
            f"₹{stats['daily_average']:,.2f} "
            f"per day across your recorded history."
        )
    })


    # -----------------------------------------------------
    # TRANSACTION ACTIVITY
    # -----------------------------------------------------

    insights.append({
        "icon": "🧾",
        "title": "Transaction activity",
        "text": (
            f"You've recorded "
            f"{stats['transaction_count']} "
            f"transactions so far."
        )
    })


    return insights