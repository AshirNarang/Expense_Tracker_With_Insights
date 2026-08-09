import plotly.express as px
import streamlit as st


def monthly_spending_chart(monthly_df):

    if monthly_df.empty:
        st.info("No expense data available.")
        return

    fig = px.line(
        monthly_df,
        x="Date",
        y="Amount",
        markers=True
    )

    print(fig.data)

    fig.update_traces(
        line=dict(width=3),
        marker=dict(size=8),
        hovertemplate="₹%{y:,.2f}<extra></extra>"
    )

    fig.update_layout(
        showlegend=False,
        title=None,
        xaxis_title="",
        yaxis_title="",
        height=350,
        margin=dict(l=10, r=10, t=20, b=20)
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False},
    )


def category_chart(category_df):

    if category_df.empty:
        st.info("No expense data available.")
        return

    fig = px.pie(
        category_df,
        values="Amount",
        names="Category",
        hole=0.65,
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent",
        hovertemplate="%{label}<br>₹%{value:,.2f}<extra></extra>"
    )

    fig.update_layout(
        showlegend=True,
        legend_title_text="",
        title=None,
        height=350,
        margin=dict(l=10, r=10, t=20, b=20),
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False},
    )