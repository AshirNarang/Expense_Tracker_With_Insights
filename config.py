import os

import streamlit as st


def _get_setting(name, default=None):
    """Read a setting from Streamlit secrets first, then environment."""
    try:
        value = st.secrets.get(name)
        if value is not None:
            return value
    except Exception:
        pass

    return os.getenv(name, default)


DB_HOST = _get_setting("DB_HOST", "localhost")
DB_PORT = int(_get_setting("DB_PORT", 5432))
DB_USER = _get_setting("DB_USER", "postgres")
DB_PASSWORD = _get_setting("DB_PASSWORD", "")
DB_DATABASE = _get_setting("DB_DATABASE", "expense_tracker")
