import streamlit as st


def apply_theme():
    st.markdown(
        """
        <style>

        /* ==============================
           GLOBAL
        ============================== */

        .stApp {
            background:
                radial-gradient(
                    circle at 85% 5%,
                    rgba(99, 102, 241, 0.10),
                    transparent 28%
                ),
                #0b0d12;
        }

        .main .block-container {
            max-width: 1400px;
            padding-top: 2.5rem;
            padding-bottom: 3rem;
            padding-left: 3rem;
            padding-right: 3rem;
        }

        /* ==============================
           TYPOGRAPHY
        ============================== */

        h1 {
            font-size: 2.25rem !important;
            font-weight: 750 !important;
            letter-spacing: -0.035em;
        }

        h2 {
            font-size: 1.45rem !important;
            font-weight: 700 !important;
            letter-spacing: -0.02em;
        }

        h3 {
            font-size: 1.1rem !important;
            font-weight: 650 !important;
        }

        p {
            color: #a7adbb;
        }

        /* ==============================
           SIDEBAR
        ============================== */

        section[data-testid="stSidebar"] {
            background: #0d0f15;
            border-right: 1px solid rgba(255,255,255,0.06);
        }

        section[data-testid="stSidebar"] > div {
            padding-top: 1.5rem;
        }

        section[data-testid="stSidebar"] .stMarkdown {
            padding-left: 0.5rem;
            padding-right: 0.5rem;
        }

        /* Navigation */

        div[data-testid="stSidebarNav"] {
            padding-top: 1rem;
        }

        div[data-testid="stSidebarNav"] span {
            font-size: 0.95rem;
        }

        /* ==============================
           CARDS / CONTAINERS
        ============================== */

        div[data-testid="stVerticalBlockBorderWrapper"] {
            background: rgba(20, 23, 31, 0.72);
            border: 1px solid rgba(255,255,255,0.07);
            border-radius: 18px;
            box-shadow:
                0 10px 35px rgba(0,0,0,0.15);
        }

        /* ==============================
           BUTTONS
        ============================== */

        .stButton > button {
            border-radius: 10px;
            border: 1px solid rgba(255,255,255,0.09);
            background: #171a23;
            color: #f4f5f7;
            font-weight: 600;
            min-height: 42px;
            transition: all 0.18s ease;
        }

        .stButton > button:hover {
            border-color: rgba(129, 140, 248, 0.55);
            background: #1d2030;
            transform: translateY(-1px);
        }

        .stButton > button[kind="primary"] {
            background: linear-gradient(
                135deg,
                #6366f1,
                #7c3aed
            );
            border: none;
            color: white;
            box-shadow:
                0 8px 20px rgba(99,102,241,0.22);
        }

        .stButton > button[kind="primary"]:hover {
            background: linear-gradient(
                135deg,
                #7073f5,
                #8b5cf6
            );
            box-shadow:
                0 10px 25px rgba(99,102,241,0.30);
        }

        /* ==============================
           INPUTS
        ============================== */

        div[data-baseweb="input"],
        div[data-baseweb="select"],
        div[data-baseweb="textarea"] {
            border-radius: 10px;
        }

        div[data-baseweb="input"] > div,
        div[data-baseweb="select"] > div,
        div[data-baseweb="textarea"] {
            background: #13161e;
            border-color: rgba(255,255,255,0.08);
        }

        input,
        textarea {
            color: #f4f5f7 !important;
        }

        /* ==============================
           METRICS
        ============================== */

        div[data-testid="stMetric"] {
            background: rgba(20, 23, 31, 0.72);
            border: 1px solid rgba(255,255,255,0.07);
            padding: 1.2rem 1.3rem;
            border-radius: 16px;
        }

        div[data-testid="stMetricLabel"] {
            color: #8f96a6;
        }

        div[data-testid="stMetricValue"] {
            font-weight: 700;
        }

        /* ==============================
           DIVIDERS
        ============================== */

        hr {
            border-color: rgba(255,255,255,0.07);
            margin: 1.8rem 0;
        }

        /* ==============================
           ALERTS
        ============================== */

        div[data-testid="stAlert"] {
            border-radius: 12px;
        }

        /* ==============================
           TABS
        ============================== */

        button[data-baseweb="tab"] {
            font-weight: 600;
        }

        button[data-baseweb="tab"][aria-selected="true"] {
            color: #818cf8;
        }

        /* ==============================
           DATAFRAMES
        ============================== */

        div[data-testid="stDataFrame"] {
            border-radius: 14px;
            overflow: hidden;
            border: 1px solid rgba(255,255,255,0.07);
        }

        /* ==============================
           SCROLLBAR
        ============================== */

        ::-webkit-scrollbar {
            width: 7px;
            height: 7px;
        }

        ::-webkit-scrollbar-track {
            background: #0b0d12;
        }

        ::-webkit-scrollbar-thumb {
            background: #292d3a;
            border-radius: 10px;
        }

        ::-webkit-scrollbar-thumb:hover {
            background: #3a3f50;
        }

        </style>
        """,
        unsafe_allow_html=True
    )