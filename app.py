"""Electricity Forecast analytics dashboard.

Run with:

    /opt/miniconda3/bin/python -m streamlit run app.py --server.port 8502
"""

from __future__ import annotations

from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent
PAGES_DIR = ROOT / "pages"

st.set_page_config(
    page_title="Electricity Forecast Analytics",
    page_icon=":bolt:",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Paint the light background before page modules finish loading, so section
# switches do not briefly reveal a dark app shell.
st.html(
    """
    <style>
    html, body, .stApp, [data-testid="stAppViewContainer"]{
      background:#FFFFFF !important;
    }
    [data-testid="stSidebar"]{
      background:#F4F6F5 !important;
    }
    </style>
    """
)

pg = st.navigation(
    [
        st.Page(
            str(PAGES_DIR / "1_Overview.py"),
            title="Overview",
            icon=":material/dashboard:",
            default=True,
        ),
        st.Page(
            str(PAGES_DIR / "2_Demand_Patterns.py"),
            title="Demand Patterns",
            icon=":material/show_chart:",
        ),
        st.Page(
            str(PAGES_DIR / "3_Load_Signals.py"),
            title="Load Signals",
            icon=":material/insights:",
        ),
        st.Page(
            str(PAGES_DIR / "4_Model_Review.py"),
            title="Model Review",
            icon=":material/model_training:",
        ),
        st.Page(
            str(PAGES_DIR / "5_ML_Testing.py"),
            title="ML Testing",
            icon=":material/science:",
        ),
    ],
    position="sidebar",
)
pg.run()
