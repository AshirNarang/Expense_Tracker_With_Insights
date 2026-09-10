import streamlit as st
import database
from services import supabase_auth


# ============================================================
# AUTH GUARD
# ============================================================
# If the user is logged out but Streamlit is still trying to
# render this page, immediately send them to auth.py.
# ============================================================

if (
    not st.session_state.get("logged_in", False)
    or st.session_state.get("user") is None
):
    st.session_state.just_logged_out = True
    st.rerun()


# ============================================================
# USER SESSION
# ============================================================

user = st.session_state.get("user")

user_id = user["id"]
name = user.get("name", "User")
email = user.get("email", "")


# ============================================================
# ENSURE PREFERENCES EXIST
# ============================================================

database.ensure_user_preferences()

preferences = database.get_user_preferences(user_id)

current_currency = preferences["currency"]
current_date_format = preferences["date_format"]


# ============================================================
# OPTIONS
# ============================================================

CURRENCY_OPTIONS = {
    "INR": "₹ INR",
    "USD": "$ USD",
    "EUR": "€ EUR",
    "GBP": "£ GBP"
}

DATE_FORMAT_OPTIONS = [
    "DD/MM/YYYY",
    "MM/DD/YYYY",
    "YYYY-MM-DD"
]


# ============================================================
# PAGE STYLING
# ============================================================

st.html("""
<style>

.profile-hero {
    display: flex;
    align-items: center;
    gap: 22px;
    padding: 24px;
    margin-bottom: 26px;

    background:
        linear-gradient(
            135deg,
            rgba(139, 92, 246, 0.16),
            rgba(24, 24, 27, 0.72)
        );

    border: 1px solid rgba(139, 92, 246, 0.22);
    border-radius: 20px;
}

.profile-avatar {
    width: 76px;
    height: 76px;

    display: flex;
    align-items: center;
    justify-content: center;

    border-radius: 50%;

    background:
        linear-gradient(
            135deg,
            #8B5CF6,
            #6D28D9
        );

    color: white;
    font-size: 32px;
    font-weight: 800;

    box-shadow:
        0 10px 30px rgba(139, 92, 246, 0.25);
}

.profile-name {
    font-size: 27px;
    font-weight: 800;
}

.profile-email {
    color: #a1a1aa;
    margin-top: 3px;
}

.profile-status {
    color: #86efac;
    font-size: 13px;
    margin-top: 8px;
}

.profile-status span {
    margin-right: 5px;
}

.info-card {
    background: rgba(24, 24, 27, 0.72);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 16px;
    padding: 18px;
}

.info-label {
    color: #71717a;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.08em;
}

.info-value {
    font-size: 20px;
    font-weight: 750;
    margin-top: 5px;
}

.status-green {
    color: #86efac;
}

.section-space {
    height: 12px;
}

.security-note {
    padding: 13px 16px;
    margin-bottom: 18px;

    border-radius: 12px;

    background: rgba(139, 92, 246, 0.08);
    border: 1px solid rgba(139, 92, 246, 0.16);

    color: #c4b5fd;
    font-size: 13px;
}

</style>
""")


# ============================================================
# PAGE HEADER
# ============================================================

st.html("""
<div style="margin-bottom: 20px;">

    <div style="
        font-size:34px;
        font-weight:800;
    ">
        👤 Profile
    </div>

    <div style="
        color:#9ca3af;
        margin-top:4px;
    ">
        Manage your account, preferences and security.
    </div>

</div>
""")


# ============================================================
# PROFILE HERO
# ============================================================

initial = (
    name.strip()[0].upper()
    if name.strip()
    else "U"
)

st.html(f"""
<div class="profile-hero">

    <div class="profile-avatar">
        {initial}
    </div>

    <div>

        <div class="profile-name">
            {name}
        </div>

        <div class="profile-email">
            {email}
        </div>

        <div class="profile-status">
            <span>●</span>
            Active account
        </div>

    </div>

</div>
""")


# ============================================================
# ACCOUNT
# ============================================================

st.subheader("Account")

col1, col2, col3 = st.columns(3)


with col1:

    st.html(f"""
    <div class="info-card">

        <div class="info-label">
            ACCOUNT ID
        </div>

        <div class="info-value">
            #{user_id}
        </div>

    </div>
    """)


with col2:

    st.html("""
    <div class="info-card">

        <div class="info-label">
            STATUS
        </div>

        <div class="info-value status-green">
            Active
        </div>

    </div>
    """)


with col3:

    st.html("""
    <div class="info-card">

        <div class="info-label">
            PLAN
        </div>

        <div class="info-value">
            Free
        </div>

    </div>
    """)


# ============================================================
# PREFERENCES
# ============================================================

st.markdown(
    "<div class='section-space'></div>",
    unsafe_allow_html=True
)

st.subheader("Preferences")

st.caption(
    "These settings are saved to your account and persist "
    "after you log out."
)


pref1, pref2 = st.columns(2)


# ============================================================
# CURRENCY
# ============================================================

with pref1:

    with st.container(border=True):

        st.markdown("### 💰 Currency")

        st.caption(
            "Choose the currency used for your expenses."
        )

        currency_keys = list(
            CURRENCY_OPTIONS.keys()
        )

        currency_index = (
            currency_keys.index(current_currency)
            if current_currency in currency_keys
            else 0
        )

        selected_currency = st.selectbox(
            "Currency",
            options=currency_keys,
            index=currency_index,
            format_func=lambda x: CURRENCY_OPTIONS[x],
            label_visibility="collapsed",
            key="profile_currency"
        )


# ============================================================
# DATE FORMAT
# ============================================================

with pref2:

    with st.container(border=True):

        st.markdown("### 📅 Date Format")

        st.caption(
            "Choose how dates are displayed throughout the app."
        )

        date_index = (
            DATE_FORMAT_OPTIONS.index(
                current_date_format
            )
            if current_date_format in DATE_FORMAT_OPTIONS
            else 0
        )

        selected_date_format = st.selectbox(
            "Date format",
            options=DATE_FORMAT_OPTIONS,
            index=date_index,
            label_visibility="collapsed",
            key="profile_date_format"
        )


st.write("")


# ============================================================
# SAVE PREFERENCES
# ============================================================

if st.button(
    "💾 Save Preferences",
    type="primary",
    width="stretch"
):

    try:

        database.update_user_preferences(
            user_id,
            selected_currency,
            selected_date_format
        )

        st.session_state.user["currency"] = (
            selected_currency
        )

        st.session_state.user["date_format"] = (
            selected_date_format
        )

        st.success(
            "Preferences saved successfully."
        )

        st.rerun()

    except Exception as e:

        st.error(
            f"Could not save preferences: {e}"
        )


# ============================================================
# SECURITY
# ============================================================

st.markdown(
    "<div class='section-space'></div>",
    unsafe_allow_html=True
)

st.subheader("Security")


with st.container(border=True):

    st.markdown("### 🔐 Change Password")

    st.caption(
        "Use a strong password to keep your account secure."
    )

    st.html("""
    <div class="security-note">

        Password requirements:
        <b>8+ characters</b>,
        at least one <b>uppercase</b>,
        one <b>lowercase</b>,
        and one <b>number</b>.

    </div>
    """)

    password_col1, password_col2 = st.columns(2)


    with password_col1:

        current_password = st.text_input(
            "Current Password",
            type="password",
            placeholder="Enter current password",
            key="current_password"
        )


    with password_col2:

        new_password = st.text_input(
            "New Password",
            type="password",
            placeholder="Enter new password",
            key="new_password"
        )


    confirm_password = st.text_input(
        "Confirm New Password",
        type="password",
        placeholder="Re-enter new password",
        key="confirm_password"
    )


    # ========================================================
    # UPDATE PASSWORD
    # ========================================================

    if st.button(
        "🔒 Update Password",
        type="primary",
        width="stretch"
    ):

        if not current_password:

            st.warning(
                "Please enter your current password."
            )

        elif not new_password:

            st.warning(
                "Please enter a new password."
            )

        elif not confirm_password:

            st.warning(
                "Please confirm your new password."
            )

        elif new_password != confirm_password:

            st.error(
                "New passwords do not match."
            )

        else:

            try:

                success, message = database.change_password(
                    user_id,
                    current_password,
                    new_password
                )

                if success:

                    st.success(message)

                    st.rerun()

                else:

                    st.error(message)

            except Exception as e:

                st.error(
                    f"Could not update password: {e}"
                )


# ============================================================
# SIGN OUT
# ============================================================

st.markdown(
    "<div class='section-space'></div>",
    unsafe_allow_html=True
)

st.subheader("Session")


with st.container(border=True):

    st.markdown("### 🚪 Sign Out")

    st.caption(
        "End your current session on this device."
    )


    # ========================================================
    # LOGOUT BUTTON
    # ========================================================

    if st.button(
        "🚪 Logout",
        width="stretch"
    ):

        # ----------------------------------------------------
        # Sign out from Supabase
        # ----------------------------------------------------

        supabase_auth.sign_out()


        # ----------------------------------------------------
        # Clear Streamlit authentication state
        # ----------------------------------------------------

        st.session_state.logged_in = False
        st.session_state.user = None
        st.session_state.supabase_user = None


        # ----------------------------------------------------
        # Clear temporary session values
        # ----------------------------------------------------

        for key in [
            "current_password",
            "new_password",
            "confirm_password",
            "profile_currency",
            "profile_date_format",
            "transaction_selected_ids",
        ]:

            st.session_state.pop(
                key,
                None
            )


        # ----------------------------------------------------
        # Prevent automatic session restoration
        # ----------------------------------------------------

        st.session_state.just_logged_out = True


        # ----------------------------------------------------
        # Force login page
        # ----------------------------------------------------

        st.rerun()