import streamlit as st


def page_header(title: str, subtitle: str = "", button_text: str | None = None):
    """
    Creates the main page header.

    Example:
    ---------------------------------------
    Expense Tracker          [+ Add Expense]
    Track your spending smarter.
    ---------------------------------------
    """

    left, right = st.columns([5, 1])

    with left:
        st.title(title)

        if subtitle:
            st.caption(subtitle)

    with right:
        st.write("")
        if button_text:
            st.button(
                button_text,
                use_container_width=True
            )

    st.divider()


def section_header(title: str):
    """
    Creates consistent section headings.
    """

    st.subheader(title)