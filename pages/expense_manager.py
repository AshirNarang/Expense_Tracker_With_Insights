import streamlit as st
import pandas as pd
from io import BytesIO
from datetime import date

import database

from services import expense_service
from utils.currency import (
    format_currency,
    convert_currency,
    get_currency_symbol,
)


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="Manage | Expense Tracker",
    page_icon="⚙️",
    layout="wide"
)


# ============================================================
# CATEGORIES
# ============================================================

# Categories are stored per-user in PostgreSQL.
CATEGORIES = expense_service.get_categories()


# ============================================================
# USER / CURRENCY
# ============================================================

user_id = st.session_state.user["id"]

preferences = database.get_user_preferences(
    user_id
)

display_currency = preferences.get(
    "currency",
    "INR"
)

currency_symbol = get_currency_symbol(
    display_currency
)


# ============================================================
# STYLING
# ============================================================

st.html("""
<style>

.manage-hero {
    padding: 10px 0 24px 0;
}

.manage-title {
    font-size: 34px;
    font-weight: 800;
    margin-bottom: 4px;
}

.manage-subtitle {
    color: #9ca3af;
    font-size: 15px;
    margin-bottom: 20px;
}

.manage-card {
    background: linear-gradient(
        145deg,
        rgba(139, 92, 246, 0.13),
        rgba(24, 24, 27, 0.75)
    );
    border: 1px solid rgba(139, 92, 246, 0.22);
    border-radius: 18px;
    padding: 22px;
    margin-bottom: 18px;
}

.manage-card h3 {
    margin: 0 0 7px 0;
    font-size: 20px;
}

.manage-card p {
    color: #a1a1aa;
    margin: 0;
    line-height: 1.5;
}

.stat-card {
    background: rgba(24, 24, 27, 0.72);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 16px;
    padding: 18px;
}

.stat-label {
    color: #a1a1aa;
    font-size: 13px;
}

.stat-value {
    font-size: 25px;
    font-weight: 750;
    margin-top: 4px;
}

.upload-info {
    padding: 14px 16px;
    border-radius: 12px;
    background: rgba(139, 92, 246, 0.08);
    border: 1px solid rgba(139, 92, 246, 0.16);
    color: #c4b5fd;
    margin: 12px 0 18px 0;
}

</style>
""")


# ============================================================
# HELPERS
# ============================================================

def create_excel(df):
    """
    Convert a DataFrame into an Excel file in memory.
    """

    output = BytesIO()

    with pd.ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:

        df.to_excel(
            writer,
            index=False,
            sheet_name="Expenses"
        )

    output.seek(0)

    return output.getvalue()


def normalize_import_columns(df):
    """
    Makes common CSV column names compatible
    with the application.
    """

    rename_map = {}

    for column in df.columns:

        clean = (
            str(column)
            .strip()
            .lower()
            .replace("_", " ")
        )

        if clean in [
            "date",
            "expense date"
        ]:

            rename_map[column] = "Date"

        elif clean in [
            "category",
            "expense category"
        ]:

            rename_map[column] = "Category"

        elif clean in [
            "amount",
            "expense amount",
            "price",
            "cost"
        ]:

            rename_map[column] = "Amount"

        elif clean in [
            "description",
            "details",
            "note",
            "notes"
        ]:

            rename_map[column] = "Description"

    return df.rename(
        columns=rename_map
    )


def validate_import(df):
    """
    Validate uploaded expense data.

    Current import format assumes amounts are INR,
    because the existing database uses INR as its base currency.

    Returns:
        valid_df
        rejected_df
    """

    required_columns = [
        "Date",
        "Category",
        "Amount"
    ]

    missing = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing:

        return None, pd.DataFrame({
            "Error": [
                f"Missing required column: "
                f"{', '.join(missing)}"
            ]
        })

    working = df.copy()

    if "Description" not in working.columns:

        working["Description"] = ""

    valid_rows = []
    rejected_rows = []

    for index, row in working.iterrows():

        errors = []

        # ----------------------------------------------------
        # DATE
        # ----------------------------------------------------

        try:

            parsed_date = pd.to_datetime(
                row["Date"],
                errors="raise"
            ).date()

        except Exception:

            parsed_date = None

            errors.append(
                "Invalid date"
            )


        # ----------------------------------------------------
        # CATEGORY
        # ----------------------------------------------------

        category = str(
            row["Category"]
        ).strip()

        if category not in CATEGORIES:

            errors.append(
                f"Invalid category: {category}"
            )


        # ----------------------------------------------------
        # AMOUNT
        # ----------------------------------------------------

        try:

            amount = float(
                row["Amount"]
            )

            if amount <= 0:

                errors.append(
                    "Amount must be greater than 0"
                )

        except Exception:

            amount = None

            errors.append(
                "Invalid amount"
            )


        # ----------------------------------------------------
        # DESCRIPTION
        # ----------------------------------------------------

        description = row.get(
            "Description",
            ""
        )

        if pd.isna(description):

            description = ""

        description = str(
            description
        ).strip()

        if len(description) > 255:

            errors.append(
                "Description is longer than "
                "255 characters"
            )


        # ----------------------------------------------------
        # RESULT
        # ----------------------------------------------------

        if errors:

            rejected_row = row.to_dict()

            rejected_row["Error"] = (
                "; ".join(errors)
            )

            rejected_rows.append(
                rejected_row
            )

        else:

            valid_rows.append({
                "Date": parsed_date,
                "Category": category,
                "Amount": amount,
                "Description": description
            })


    valid_df = pd.DataFrame(
        valid_rows,
        columns=[
            "Date",
            "Category",
            "Amount",
            "Description"
        ]
    )

    rejected_df = pd.DataFrame(
        rejected_rows
    )

    return valid_df, rejected_df


# ============================================================
# HEADER
# ============================================================

st.html("""
<div class="manage-hero">

    <div class="manage-title">
        ⚙️ Manage
    </div>

    <div class="manage-subtitle">
        Add, import and export your expenses from one place.
    </div>

</div>
""")


# ============================================================
# QUICK STATS
# ============================================================

expenses = expense_service.get_expenses()

if expenses:

    df_stats = pd.DataFrame(
        expenses,
        columns=[
            "ID",
            "Date",
            "Category",
            "Amount",
            "Description"
        ]
    )

    total_expenses = len(
        df_stats
    )

    total_spent = (
        df_stats["Amount"]
        .astype(float)
        .sum()
    )

else:

    df_stats = pd.DataFrame(
        columns=[
            "ID",
            "Date",
            "Category",
            "Amount",
            "Description"
        ]
    )

    total_expenses = 0
    total_spent = 0


available_categories = (
    df_stats["Category"]
    .dropna()
    .nunique()
    if not df_stats.empty
    else len(CATEGORIES)
)


col1, col2, col3 = st.columns(3)


with col1:

    st.html(f"""
    <div class="stat-card">

        <div class="stat-label">
            Total Transactions
        </div>

        <div class="stat-value">
            {total_expenses}
        </div>

    </div>
    """)


with col2:

    st.html(f"""
    <div class="stat-card">

        <div class="stat-label">
            Total Spending
        </div>

        <div class="stat-value">
            {format_currency(
                total_spent,
                display_currency,
                "INR"
            )}
        </div>

    </div>
    """)


with col3:

    st.html(f"""
    <div class="stat-card">

        <div class="stat-label">
            Available Categories
        </div>

        <div class="stat-value">
            {available_categories}
        </div>

    </div>
    """)


st.write("")


# ============================================================
# TABS
# ============================================================

tab_add, tab_import, tab_export, tab_categories = st.tabs([
    "➕ Add Expense",
    "📥 Import Data",
    "📤 Export Data",
    "🏷️ Categories"
])


# ============================================================
# ADD EXPENSE
# ============================================================

with tab_add:

    st.html("""
    <div class="manage-card">

        <h3>➕ Add a new expense</h3>

        <p>
            Record a new transaction and keep your
            spending history up to date.
        </p>

    </div>
    """)

    with st.form(
        "manage_add_expense_form"
    ):

        col1, col2 = st.columns(2)

        with col1:

            expense_date = st.date_input(
                "Date",
                value=date.today()
            )

            category = st.selectbox(
                "Category",
                CATEGORIES
            )

        with col2:

            amount = st.number_input(
                f"Amount ({display_currency})",
                min_value=0.0,
                step=10.0,
                format="%.2f"
            )

            description = st.text_input(
                "Description",
                max_chars=255,
                placeholder="What was this expense for?"
            )

        st.write("")

        submitted = st.form_submit_button(
            "💾 Save Expense",
            width="stretch"
        )

        if submitted:

            if amount <= 0:

                st.error(
                    f"Please enter an amount greater "
                    f"than {currency_symbol}0."
                )

            else:

                try:

                    # User enters the expense in their
                    # selected display currency.
                    #
                    # Database currently stores INR.
                    #
                    # Therefore:
                    #
                    # USD → INR
                    # EUR → INR
                    # GBP → INR
                    # INR → INR

                    amount_inr = convert_currency(
                        amount,
                        from_currency=display_currency,
                        to_currency="INR"
                    )

                    expense_service.add_expense(
                        user_id,
                        expense_date,
                        category,
                        float(amount_inr),
                        description.strip()
                    )

                    st.success(
                        "Expense added successfully!"
                    )

                    st.rerun()

                except Exception as e:

                    st.error(
                        f"Could not save expense: {e}"
                    )


# ============================================================
# IMPORT
# ============================================================

with tab_import:

    st.html("""
    <div class="manage-card">

        <h3>📥 Import expenses</h3>

        <p>
            Import multiple transactions from a CSV file.
            Your imported expenses will automatically belong
            to your account.
        </p>

    </div>

    <div class="upload-info">

        <b>Required columns:</b>
        Date, Category, Amount

        <br><br>

        <b>Optional column:</b>
        Description

        <br><br>

        <b>Note:</b>
        Imported amounts are currently treated as INR.

    </div>
    """)

    uploaded_file = st.file_uploader(
        "Upload CSV",
        type=["csv"],
        help="Upload a CSV containing your expense data."
    )

    if uploaded_file is not None:

        try:

            imported_df = pd.read_csv(
                uploaded_file
            )

            imported_df = normalize_import_columns(
                imported_df
            )

            st.subheader(
                "Preview"
            )

            st.dataframe(
                imported_df.head(10),
                width="stretch",
                hide_index=True
            )

            st.caption(
                f"Found {len(imported_df)} rows."
            )

            st.divider()

            if st.button(
                "🔍 Validate Import",
                width="stretch"
            ):

                valid_df, rejected_df = (
                    validate_import(
                        imported_df
                    )
                )

                st.session_state.import_valid_df = (
                    valid_df
                )

                st.session_state.import_rejected_df = (
                    rejected_df
                )

                st.session_state.import_validated = (
                    True
                )


        except Exception as e:

            st.error(
                f"Could not read the CSV file: {e}"
            )


    # --------------------------------------------------------
    # VALIDATION RESULTS
    # --------------------------------------------------------

    if st.session_state.get(
        "import_validated",
        False
    ):

        valid_df = st.session_state.get(
            "import_valid_df",
            pd.DataFrame()
        )

        rejected_df = st.session_state.get(
            "import_rejected_df",
            pd.DataFrame()
        )

        st.divider()

        col1, col2 = st.columns(2)

        with col1:

            st.metric(
                "✅ Valid rows",
                len(valid_df)
            )

        with col2:

            st.metric(
                "❌ Rejected rows",
                len(rejected_df)
            )


        if not rejected_df.empty:

            st.warning(
                "Some rows could not be imported."
            )

            st.dataframe(
                rejected_df,
                width="stretch",
                hide_index=True
            )

            rejected_csv = (
                rejected_df
                .to_csv(index=False)
                .encode("utf-8")
            )

            st.download_button(
                "⬇️ Download Rejected Rows",
                data=rejected_csv,
                file_name="rejected_expenses.csv",
                mime="text/csv",
                width="stretch"
            )


        if not valid_df.empty:

            st.divider()

            st.subheader(
                "Ready to import"
            )

            st.dataframe(
                valid_df,
                width="stretch",
                hide_index=True
            )

            st.write("")

            if st.button(
                f"🚀 Import {len(valid_df)} Expenses",
                type="primary",
                width="stretch"
            ):

                try:

                    progress = st.progress(
                        0
                    )

                    total = len(
                        valid_df
                    )

                    for index, row in (
                        valid_df.iterrows()
                    ):

                        expense_service.add_expense(
                            user_id,
                            row["Date"],
                            row["Category"],
                            float(row["Amount"]),
                            row["Description"]
                        )

                        progress.progress(
                            (index + 1) / total
                        )

                    st.success(
                        f"Successfully imported "
                        f"{total} expenses!"
                    )

                    st.session_state.import_validated = (
                        False
                    )

                    st.session_state.import_valid_df = (
                        pd.DataFrame()
                    )

                    st.session_state.import_rejected_df = (
                        pd.DataFrame()
                    )

                    st.rerun()


                except Exception as e:

                    st.error(
                        f"Import failed: {e}"
                    )


# ============================================================
# EXPORT
# ============================================================

with tab_export:

    st.html("""
    <div class="manage-card">

        <h3>📤 Export your data</h3>

        <p>
            Download your expense history for backups,
            analysis or use in other applications.
        </p>

    </div>
    """)

    expenses = expense_service.get_expenses()

    if not expenses:

        st.info(
            "You don't have any expenses to export yet."
        )

    else:

        export_df = pd.DataFrame(
            expenses,
            columns=[
                "ID",
                "Date",
                "Category",
                "Amount",
                "Description"
            ]
        )

        # ----------------------------------------------------
        # ORIGINAL DATABASE AMOUNT
        # ----------------------------------------------------

        export_df[
            "Original Amount (INR)"
        ] = (
            export_df["Amount"]
            .astype(float)
        )


        # ----------------------------------------------------
        # CONVERT TO USER CURRENCY
        # ----------------------------------------------------

        converted_column = (
            f"Converted Amount "
            f"({display_currency})"
        )

        export_df[
            converted_column
        ] = (
            export_df["Amount"]
            .astype(float)
            .apply(
                lambda amount:
                float(
                    convert_currency(
                        amount,
                        from_currency="INR",
                        to_currency=display_currency
                    )
                )
            )
        )


        # ----------------------------------------------------
        # CURRENCY COLUMN
        # ----------------------------------------------------

        export_df["Currency"] = (
            display_currency
        )


        # ----------------------------------------------------
        # FINAL EXPORT COLUMNS
        # ----------------------------------------------------

        export_df = export_df[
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


        # ----------------------------------------------------
        # PREVIEW
        # ----------------------------------------------------

        st.subheader(
            "Export Preview"
        )

        st.caption(
            f"Amounts are shown in INR and converted "
            f"to your selected currency ({display_currency})."
        )

        st.dataframe(
            export_df.head(10),
            width="stretch",
            hide_index=True
        )

        st.caption(
            f"{len(export_df)} transactions available."
        )

        st.divider()


        # ----------------------------------------------------
        # CSV
        # ----------------------------------------------------

        csv_data = (
            export_df
            .to_csv(index=False)
            .encode("utf-8")
        )


        # ----------------------------------------------------
        # EXCEL
        # ----------------------------------------------------

        excel_data = create_excel(
            export_df
        )


        # ----------------------------------------------------
        # DOWNLOAD BUTTONS
        # ----------------------------------------------------

        col1, col2 = st.columns(2)

        with col1:

            st.download_button(
                "⬇️ Download CSV",
                data=csv_data,
                file_name="expense_tracker_export.csv",
                mime="text/csv",
                width="stretch"
            )

        with col2:

            st.download_button(
                "📊 Download Excel",
                data=excel_data,
                file_name="expense_tracker_export.xlsx",
                mime=(
                    "application/vnd.openxmlformats-"
                    "officedocument.spreadsheetml.sheet"
                ),
                width="stretch"
            )

# ============================================================
# CATEGORIES
# ============================================================

with tab_categories:

    st.html("""
    <div class="manage-card">

        <h3>🏷️ Manage categories</h3>

        <p>
            Create your own expense categories. These categories
            belong only to your account and will appear across
            the expense tracker.
        </p>

    </div>
    """)

    st.subheader("➕ Add a category")

    with st.form("add_category_form", clear_on_submit=True):

        new_category = st.text_input(
            "Category name",
            max_chars=50,
            placeholder="e.g. Gaming, Subscriptions, College"
        )

        add_category_submitted = st.form_submit_button(
            "➕ Add Category",
            type="primary",
            width="stretch"
        )

        if add_category_submitted:

            category_name = new_category.strip()

            if not category_name:
                st.error("Please enter a category name.")

            else:
                success, message = expense_service.add_category(
                    category_name
                )

                if success:
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)

    st.divider()

    st.subheader("📋 Your categories")

    current_categories = expense_service.get_categories()

    if current_categories:

        st.caption(
            f"{len(current_categories)} categories available across your account."
        )

        # --------------------------------------------------------
        # DELETE CONFIRMATION
        # --------------------------------------------------------

        category_to_delete = st.session_state.get(
            "confirm_delete_category"
        )

        if category_to_delete:

            st.warning(
                f'Are you sure you want to delete "{category_to_delete}"? '
                "This cannot be undone."
            )

            confirm_col, cancel_col = st.columns(2)

            with confirm_col:

                if st.button(
                    "🗑️ Yes, delete it",
                    type="primary",
                    width="stretch",
                    key="confirm_category_delete"
                ):

                    success, message = (
                        expense_service.delete_category(
                            category_to_delete
                        )
                    )

                    if success:
                        st.session_state.pop(
                            "confirm_delete_category",
                            None
                        )
                        st.success(message)
                        st.rerun()

                    else:
                        st.error(message)

            with cancel_col:

                if st.button(
                    "Cancel",
                    width="stretch",
                    key="cancel_category_delete"
                ):

                    st.session_state.pop(
                        "confirm_delete_category",
                        None
                    )
                    st.rerun()

            st.divider()

        # --------------------------------------------------------
        # CATEGORY CARDS
        # --------------------------------------------------------

        for start in range(0, len(current_categories), 3):

            cols = st.columns(3)

            row_categories = current_categories[
                start:start + 3
            ]

            for index, category_name in enumerate(row_categories):

                with cols[index]:

                    st.html(f"""
                    <div style="
                        background: rgba(139, 92, 246, 0.10);
                        border: 1px solid rgba(139, 92, 246, 0.20);
                        border-radius: 14px;
                        padding: 13px 14px;
                        margin-bottom: 8px;
                    ">
                        <div style="
                            display: flex;
                            align-items: center;
                            gap: 8px;
                            font-size: 14px;
                            font-weight: 650;
                        ">
                            🏷️ {category_name}
                        </div>
                    </div>
                    """)

                    if st.button(
                        "🗑️ Delete",
                        width="stretch",
                        key=f"delete_category_{category_name}"
                    ):

                        st.session_state[
                            "confirm_delete_category"
                        ] = category_name

                        st.rerun()

        st.info(
            "💡 You can only delete a category when it is not used "
            "by any existing expense."
        )

    else:

        st.info("You don't have any categories yet.")
