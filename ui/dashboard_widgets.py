import streamlit as st


def recent_transactions_widget(df):

    st.dataframe(

        df[
            [
                "Date",
                "Category",
                "Amount"
            ]
        ],

        use_container_width=True,

        hide_index=True

    )


def insights_widget(insights):

    for title,value in insights.items():

        st.metric(

            title,

            value

        )