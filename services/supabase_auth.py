import time

import streamlit as st
from supabase import create_client
from streamlit_cookies_controller import CookieController


# ============================================================
# COOKIE NAMES
# ============================================================

COOKIE_ACCESS_TOKEN = "expense_tracker_access_token"
COOKIE_REFRESH_TOKEN = "expense_tracker_refresh_token"


# ============================================================
# SUPABASE CLIENT
# ============================================================

def get_supabase_client():
    return create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )


# ============================================================
# COOKIE CONTROLLER
# ============================================================

def get_cookie_controller():
    return CookieController()


# ============================================================
# SIGN UP
# ============================================================

def sign_up(name, email, password):

    supabase = get_supabase_client()

    response = supabase.auth.sign_up(
        {
            "email": email.strip().lower(),
            "password": password,
            "options": {
                "data": {
                    "name": name.strip()
                }
            }
        }
    )

    return response


# ============================================================
# SIGN IN
# ============================================================

def sign_in(email, password):

    supabase = get_supabase_client()

    response = supabase.auth.sign_in_with_password(
        {
            "email": email.strip().lower(),
            "password": password
        }
    )

    if response.session:

        save_session(
            response.session.access_token,
            response.session.refresh_token
        )

    return response


# ============================================================
# SAVE SESSION
# ============================================================

def save_session(access_token, refresh_token):

    cookies = get_cookie_controller()

    cookies.set(
        COOKIE_ACCESS_TOKEN,
        access_token,
        max_age=60 * 60 * 24 * 30
    )

    cookies.set(
        COOKIE_REFRESH_TOKEN,
        refresh_token,
        max_age=60 * 60 * 24 * 30
    )


# ============================================================
# RESTORE SESSION
# ============================================================

def restore_session():

    cookies = get_cookie_controller()

    access_token = cookies.get(
        COOKIE_ACCESS_TOKEN
    )

    refresh_token = cookies.get(
        COOKIE_REFRESH_TOKEN
    )

    if not access_token or not refresh_token:
        return None

    supabase = get_supabase_client()

    try:

        response = supabase.auth.set_session(
            access_token,
            refresh_token
        )

        if not response.session:

            clear_session()

            return None

        # ----------------------------------------------------
        # Verify user server-side
        # ----------------------------------------------------

        user_response = supabase.auth.get_user()

        if not user_response.user:

            clear_session()

            return None

        # ----------------------------------------------------
        # Save potentially refreshed tokens
        # ----------------------------------------------------

        save_session(
            response.session.access_token,
            response.session.refresh_token
        )

        return user_response.user

    except Exception:

        clear_session()

        return None


# ============================================================
# CLEAR SESSION
# ============================================================

def clear_session():

    cookies = get_cookie_controller()

    # --------------------------------------------------------
    # Remove cookies through CookieController
    # --------------------------------------------------------

    try:
        cookies.remove(COOKIE_ACCESS_TOKEN)
    except Exception:
        pass

    try:
        cookies.remove(COOKIE_REFRESH_TOKEN)
    except Exception:
        pass

    # --------------------------------------------------------
    # Also overwrite them with an immediate expiration.
    #
    # This is the important extra protection.
    # --------------------------------------------------------

    try:

        cookies.set(
            COOKIE_ACCESS_TOKEN,
            "",
            max_age=0
        )

    except Exception:
        pass

    try:

        cookies.set(
            COOKIE_REFRESH_TOKEN,
            "",
            max_age=0
        )

    except Exception:
        pass


# ============================================================
# SIGN OUT
# ============================================================

def sign_out():

    # --------------------------------------------------------
    # Tell Supabase to sign out
    # --------------------------------------------------------

    try:

        supabase = get_supabase_client()

        supabase.auth.sign_out()

    except Exception:

        # Even if the network request fails,
        # we MUST still remove the local cookies.
        pass


    # --------------------------------------------------------
    # Delete persistent browser session
    # --------------------------------------------------------

    clear_session()


    # --------------------------------------------------------
    # Clear Streamlit auth state
    # --------------------------------------------------------

    for key in [
        "user",
        "supabase_user",
        "authenticated"
    ]:

        st.session_state.pop(
            key,
            None
        )


    # --------------------------------------------------------
    # Give CookieController time to send the deletion
    # to the browser before Streamlit reruns.
    # --------------------------------------------------------

    time.sleep(0.5)