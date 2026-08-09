import pandas as pd

from services.expense_service import get_expenses


def get_dashboard_stats():

    expenses = get_expenses()

    # Empty database
    if not expenses:

        return {
            "total_expense": 0,
            "transaction_count": 0,
            "average_expense": 0,
            "monthly_expense": 0,
            "highest_expense": 0,
            "top_category": "None"
        }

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

    total_expense = float(df["Amount"].sum())

    transaction_count = len(df)

    average_expense = float(df["Amount"].mean())

    current_month = pd.Timestamp.today().month
    current_year = pd.Timestamp.today().year

    monthly_df = df[
        (df["Date"].dt.month == current_month)
        &
        (df["Date"].dt.year == current_year)
    ]

    monthly_expense = float(monthly_df["Amount"].sum())

    highest_expense = float(df["Amount"].max())

    top_category = (
        df.groupby("Category")["Amount"]
        .sum()
        .idxmax()
    )

    return {

        "total_expense": total_expense,

        "transaction_count": transaction_count,

        "average_expense": average_expense,

        "monthly_expense": monthly_expense,

        "highest_expense": highest_expense,

        "top_category": top_category

    }

def get_recent_transactions(limit=5):

    expenses = get_expenses()

    if not expenses:
        return pd.DataFrame()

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

    df = df.sort_values(
        "Date",
        ascending=False
    )

    return df.head(limit)

def get_monthly_chart_data():

    expenses = get_expenses()

    if not expenses:
        return pd.DataFrame()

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

    monthly = (
        df.groupby(
            pd.Grouper(
                key="Date",
                freq="ME"
            )
        )["Amount"]
        .sum()
        .reset_index()
    )

    return monthly

def get_category_chart_data():

    expenses = get_expenses()

    if not expenses:
        return pd.DataFrame()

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

    category = (
        df.groupby("Category")["Amount"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )

    return category

def get_dashboard_insights():

    stats = get_dashboard_stats()

    return {

        "Highest Expense":
            f"₹{stats['highest_expense']:,.2f}",

        "Top Category":
            stats["top_category"],

        "Average":
            f"₹{stats['average_expense']:,.2f}",

        "Transactions":
            stats["transaction_count"]

    }