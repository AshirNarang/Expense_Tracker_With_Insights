import streamlit as st
from ui.theme import apply_theme

import database
from services import supabase_auth


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Expense Tracker",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_theme()


# ============================================================
# INITIALIZE SESSION STATE
# ============================================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user" not in st.session_state:
    st.session_state.user = None

if "supabase_user" not in st.session_state:
    st.session_state.supabase_user = None

# Used to prevent a session from being restored immediately
# after the user explicitly logs out.
if "just_logged_out" not in st.session_state:
    st.session_state.just_logged_out = False


# ============================================================
# HANDLE EXPLICIT LOGOUT
# ============================================================
#
# Streamlit can remember the currently selected page.
# For example:
#
#     Profile -> Logout
#
# Without this redirect, Streamlit may remain on:
#
#     /settings
#
# even though the user is no longer authenticated.
#
# We explicitly send the user to auth.py.
#
# IMPORTANT:
# We keep just_logged_out = True so restore_session()
# cannot restore an old browser cookie on the next rerun.
# ============================================================

if st.session_state.just_logged_out:

    st.session_state.logged_in = False
    st.session_state.user = None
    st.session_state.supabase_user = None


# ============================================================
# RESTORE PERSISTENT SUPABASE SESSION
# ============================================================
#
# This runs only when:
#
# - the user is not already logged in
# - there is no user in Streamlit state
# - the user did NOT just explicitly log out
#
# This allows:
#
#     Browser refresh -> stay logged in
#
# while preventing:
#
#     Logout -> immediate automatic login
# ============================================================

if (
    not st.session_state.logged_in
    and st.session_state.user is None
    and not st.session_state.just_logged_out
):

    try:

        supabase_user = supabase_auth.restore_session()

        if supabase_user:

            # ------------------------------------------------
            # Get name from Supabase Auth metadata
            # ------------------------------------------------

            metadata = (
                supabase_user.user_metadata
                or {}
            )

            name = (
                metadata.get("name")
                or supabase_user.email
                or "User"
            )

            # ------------------------------------------------
            # Find the application user linked to Supabase
            # ------------------------------------------------

            user = database.get_user_by_auth_id(
                str(supabase_user.id)
            )

            # ------------------------------------------------
            # Create application profile if missing
            # ------------------------------------------------

            if user is None:

                user = database.get_or_create_supabase_user(
                    str(supabase_user.id),
                    name,
                    supabase_user.email
                )

            # ------------------------------------------------
            # Store authenticated session
            # ------------------------------------------------

            st.session_state.logged_in = True

            st.session_state.user = user

            st.session_state.supabase_user = {
                "id": str(supabase_user.id),
                "email": supabase_user.email,
            }

    except Exception:

        # ----------------------------------------------------
        # Invalid/expired session
        # ----------------------------------------------------

        st.session_state.logged_in = False
        st.session_state.user = None
        st.session_state.supabase_user = None


# ============================================================
# AUTHENTICATION / LOGIN PAGE
# ============================================================

if not st.session_state.logged_in:

    # --------------------------------------------------------
    # Only expose the authentication page when logged out.
    # --------------------------------------------------------

    auth_page = st.Page(
        "auth.py",
        title="Login",
        icon="🔐"
    )

    pg = st.navigation([
        auth_page
    ])

    pg.run()


# ============================================================
# MAIN APPLICATION
# ============================================================

else:

    # --------------------------------------------------------
    # DASHBOARD
    # --------------------------------------------------------

    dashboard = st.Page(
        "pages/dashboard.py",
        title="Dashboard",
        icon="🏠"
    )


    # --------------------------------------------------------
    # EXPENSE MANAGER
    # --------------------------------------------------------

    expense_manager = st.Page(
        "pages/expense_manager.py",
        title="Manage",
        icon="⚙️"
    )


    # --------------------------------------------------------
    # TRANSACTIONS
    # --------------------------------------------------------

    transactions = st.Page(
        "pages/transactions.py",
        title="Transactions",
        icon="🧾"
    )


    # --------------------------------------------------------
    # ANALYTICS
    # --------------------------------------------------------

    analytics = st.Page(
        "pages/analytics.py",
        title="Analytics",
        icon="📊"
    )


    # --------------------------------------------------------
    # REPORTS
    # --------------------------------------------------------

    reports = st.Page(
        "pages/reports.py",
        title="Reports",
        icon="📈"
    )


    # --------------------------------------------------------
    # PROFILE / SETTINGS
    # --------------------------------------------------------

    profile = st.Page(
        "pages/settings.py",
        title="Profile",
        icon="👤"
    )


    # --------------------------------------------------------
    # APPLICATION NAVIGATION
    # --------------------------------------------------------

    pg = st.navigation([
        dashboard,
        expense_manager,
        transactions,
        analytics,
        reports,
        profile
    ])


    # --------------------------------------------------------
    # RUN CURRENT PAGE
    # --------------------------------------------------------

    pg.run()