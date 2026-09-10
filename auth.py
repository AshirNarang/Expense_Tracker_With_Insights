import streamlit as st
import database

from services import supabase_auth


# =========================================================
# AUTH PAGE STYLING
# =========================================================

st.html(
    """
    <style>

    /* =========================================
       REMOVE DEFAULT TOP SPACING
       ========================================= */

    .main .block-container {
        padding-top: 3rem;
        max-width: 1250px;
    }


    /* =========================================
       BRAND
       ========================================= */

    .auth-brand {
        display: flex;
        align-items: center;
        gap: 12px;
        margin-bottom: 5rem;
    }

    .brand-icon {
        width: 46px;
        height: 46px;
        border-radius: 13px;

        display: flex;
        align-items: center;
        justify-content: center;

        background: linear-gradient(
            135deg,
            #6366f1,
            #7c3aed
        );

        font-size: 23px;

        box-shadow:
            0 8px 25px rgba(99,102,241,0.30);
    }

    .brand-name {
        font-size: 21px;
        font-weight: 700;
        color: #f5f5f7;
    }


    /* =========================================
       LEFT SIDE
       ========================================= */

    .hero-eyebrow {
        color: #8b8df7;
        font-size: 12px;
        font-weight: 700;

        letter-spacing: 0.22em;

        margin-bottom: 14px;
    }

    .hero-title {
        font-size: 52px;
        line-height: 1.05;

        font-weight: 750;

        letter-spacing: -0.045em;

        color: #f5f5f7;

        margin-bottom: 22px;
    }

    .hero-gradient {
        background: linear-gradient(
            90deg,
            #818cf8,
            #a855f7
        );

        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    .hero-description {
        font-size: 16px;
        line-height: 1.7;

        color: #9298a7;

        max-width: 500px;

        margin-bottom: 38px;
    }


    /* =========================================
       FEATURES
       ========================================= */

    .feature {
        display: flex;
        align-items: center;

        gap: 15px;

        margin-bottom: 20px;
    }

    .feature-icon {
        width: 43px;
        height: 43px;

        min-width: 43px;

        border-radius: 12px;

        display: flex;
        align-items: center;
        justify-content: center;

        background:
            rgba(99,102,241,0.10);

        border:
            1px solid rgba(129,140,248,0.12);

        font-size: 19px;
    }

    .feature-title {
        color: #f1f2f5;

        font-size: 14px;

        font-weight: 650;
    }

    .feature-description {
        color: #777e8d;

        font-size: 12px;

        margin-top: 2px;
    }


    /* =========================================
       LOGIN CARD
       ========================================= */

    .login-header {
        margin-bottom: 18px;
    }

    .login-title {
        font-size: 27px;

        font-weight: 700;

        color: #f5f5f7;

        letter-spacing: -0.025em;
    }

    .login-subtitle {
        color: #858c9c;

        font-size: 14px;

        margin-top: 5px;
    }


    /* =========================================
       FOOTER
       ========================================= */

    .auth-footer {
        text-align: center;

        color: #555b69;

        font-size: 11px;

        margin-top: 50px;
    }


    /* =========================================
       TABS
       ========================================= */

    button[data-baseweb="tab"] {
        font-size: 14px !important;
        font-weight: 600 !important;
    }

    </style>
    """
)


# =========================================================
# BRAND
# =========================================================

st.html(
    """
    <div class="auth-brand">

        <div class="brand-icon">
            💰
        </div>

        <div class="brand-name">
            Expense Tracker
        </div>

    </div>
    """
)


# =========================================================
# MAIN LAYOUT
# =========================================================

left, right = st.columns(
    [1.15, 0.85],
    gap="large"
)


# =========================================================
# LEFT SIDE
# =========================================================

with left:

    st.html(
        """
        <div class="hero-eyebrow">
            SIMPLE. SMART. YOURS.
        </div>

        <div class="hero-title">
            Take control<br>
            <span class="hero-gradient">
                of your finances.
            </span>
        </div>

        <div class="hero-description">
            Track expenses, understand your spending,
            and build better financial habits — all
            in one simple place.
        </div>


        <div class="feature">

            <div class="feature-icon">
                📊
            </div>

            <div>

                <div class="feature-title">
                    Track your expenses
                </div>

                <div class="feature-description">
                    Log and organize your spending with ease.
                </div>

            </div>

        </div>


        <div class="feature">

            <div class="feature-icon">
                📈
            </div>

            <div>

                <div class="feature-title">
                    Understand your spending
                </div>

                <div class="feature-description">
                    Turn your transactions into useful insights.
                </div>

            </div>

        </div>


        <div class="feature">

            <div class="feature-icon">
                🔒
            </div>

            <div>

                <div class="feature-title">
                    Your data stays yours
                </div>

                <div class="feature-description">
                    Secure accounts with private expense data.
                </div>

            </div>

        </div>
        """
    )


# =========================================================
# RIGHT SIDE — AUTH CARD
# =========================================================

with right:

    with st.container(border=True):

        st.html(
            """
            <div class="login-header">

                <div class="login-title">
                    Welcome back
                </div>

                <div class="login-subtitle">
                    Sign in to continue to your account.
                </div>

            </div>
            """
        )


        # =================================================
        # TABS
        # =================================================

        login_tab, signup_tab = st.tabs(
            ["🔐 Login", "✦ Create Account"]
        )


        # =================================================
        # LOGIN
        # =================================================

        with login_tab:

            email = st.text_input(
                "Email",
                placeholder="Enter your email",
                key="login_email"
            )

            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password",
                key="login_password"
            )


            st.markdown(
                "<div style='height:8px'></div>",
                unsafe_allow_html=True
            )


            if st.button(
                "Login  →",
                type="primary",
                width="stretch"
            ):

                if not email or not password:

                    st.error(
                        "Please enter your email and password."
                    )

                else:

                    try:

                        # ---------------------------------
                        # SUPABASE LOGIN
                        # ---------------------------------

                        response = supabase_auth.sign_in(
                            email.strip(),
                            password
                        )


                        # ---------------------------------
                        # SUCCESSFUL LOGIN
                        # ---------------------------------

                        if response.user and response.session:

                            supabase_user = response.user

                            metadata = (
                                supabase_user.user_metadata
                                or {}
                            )


                            name = (
                                metadata.get("name")
                                or supabase_user.email
                                or "User"
                            )


                            # ---------------------------------
                            # CREATE / FIND LOCAL USER PROFILE
                            # ---------------------------------

                            user = database.get_or_create_supabase_user(
                                str(supabase_user.id),
                                name,
                                supabase_user.email
                            )


                            # ---------------------------------
                            # STREAMLIT SESSION
                            # ---------------------------------

                            st.session_state.logged_in = True

                            st.session_state.user = user

                            st.session_state.supabase_user = {
                                "id": str(supabase_user.id),
                                "email": supabase_user.email,
                            }

                            st.session_state.just_logged_out = False
                            
                            st.rerun()


                        else:

                            st.error(
                                "Login failed: Supabase returned no session."
                            )


                    except Exception as e:

                        # TEMPORARY DEBUG MESSAGE
                        # We will remove this after fixing login.

                        st.error(
                            f"LOGIN DEBUG ERROR: {e}"
                        )


            st.html(
                """
                <div style="
                    text-align:center;
                    color:#666d7c;
                    font-size:12px;
                    margin-top:20px;
                ">
                    Your financial data is private and
                    protected by your account.
                </div>
                """
            )


        # =================================================
        # SIGN UP
        # =================================================

        with signup_tab:

            name = st.text_input(
                "Name",
                placeholder="Your name",
                key="signup_name"
            )

            email = st.text_input(
                "Email",
                placeholder="you@example.com",
                key="signup_email"
            )

            password = st.text_input(
                "Password",
                type="password",
                placeholder="At least 8 characters",
                key="signup_password"
            )

            confirm_password = st.text_input(
                "Confirm Password",
                type="password",
                placeholder="Repeat your password",
                key="signup_confirm_password"
            )


            st.markdown(
                "<div style='height:8px'></div>",
                unsafe_allow_html=True
            )


            if st.button(
                "Create Account  →",
                type="primary",
                width="stretch"
            ):

                if not name or not email or not password:

                    st.error(
                        "Please fill in all fields."
                    )


                elif password != confirm_password:

                    st.error(
                        "Passwords do not match."
                    )


                elif len(password) < 8:

                    st.error(
                        "Password must be at least 8 characters."
                    )


                else:

                    try:

                        # ---------------------------------
                        # SUPABASE SIGNUP
                        # ---------------------------------

                        response = supabase_auth.sign_up(
                            name.strip(),
                            email.strip().lower(),
                            password
                        )


                        # ---------------------------------
                        # IF SUPABASE RETURNS A SESSION
                        # ---------------------------------

                        if response.user and response.session:

                            supabase_user = response.user

                            metadata = (
                                supabase_user.user_metadata
                                or {}
                            )


                            user_name = (
                                metadata.get("name")
                                or supabase_user.email
                                or name.strip()
                            )


                            user = database.get_or_create_supabase_user(
                                str(supabase_user.id),
                                user_name,
                                supabase_user.email
                            )


                            st.session_state.logged_in = True

                            st.session_state.user = user

                            st.session_state.supabase_user = {
                                "id": str(supabase_user.id),
                                "email": supabase_user.email,
                            }

                            st.session_state.just_logged_out = False

                            st.rerun()


                        # ---------------------------------
                        # EMAIL CONFIRMATION REQUIRED
                        # ---------------------------------

                        elif response.user:

                            st.success(
                                "Account created successfully!"
                            )

                            st.info(
                                "Please check your email and "
                                "verify your account before logging in."
                            )


                        else:

                            st.error(
                                "Could not create account. "
                                "Please try again."
                            )


                    except Exception as e:

                        error_text = str(e).lower()


                        if "already registered" in error_text:

                            st.error(
                                "An account with this email already exists."
                            )

                        elif "already exists" in error_text:

                            st.error(
                                "An account with this email already exists."
                            )

                        elif "unique" in error_text:

                            st.error(
                                "An account with this email already exists."
                            )

                        else:

                            st.error(
                                f"SIGNUP DEBUG ERROR: {e}"
                            )


# =========================================================
# FOOTER
# =========================================================

st.html(
    """
    <div class="auth-footer">
        Expense Tracker · Simple finances. Better habits.
    </div>
    """
)