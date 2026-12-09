
import streamlit as st

from database.db import initialize_database

from services.weekly_planner import generate_weekly_plan

from services.profile_service import (
    save_profile,
    load_profile
)

from frontend.auth import show_auth, logout
from frontend.questionnaire import show_questionnaire
from frontend.dashboard import show_dashboard

from frontend.journal import (
    show_daily_journal,
    show_user_history
)
from services.plan_service import (
    save_weekly_plan,
    load_weekly_plan
)

st.set_page_config(
    page_title="AI Diet Assistant",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="collapsed"
)

initialize_database()


# CUSTOM DESIGN

st.markdown("""
<style>

    .stApp {
        background-color: #F5F8F6;
    }

    .block-container {
        max-width: 1100px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    h1, h2, h3 {
        color: #174D3B !important;
        letter-spacing: -0.5px;
    }

    .hero {
        background: linear-gradient(
            120deg, #123D30, #247A5B
        );
        padding: 36px;
        border-radius: 20px;
        margin-bottom: 30px;
        color: white;
    }

    .hero h1 {
        color: white !important;
        font-size: 36px;
        margin-bottom: 8px;
    }

    .hero p {
        color: #D4E9DF;
        font-size: 16px;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: white;
        border-radius: 16px;
    }

    .stButton > button {
        min-height: 46px;
        border-radius: 10px;
        font-weight: 600;
    }

    .stTextInput input,
    .stNumberInput input,
    .stTextArea textarea {
        border-radius: 9px;
    }

</style>
""", unsafe_allow_html=True)


# HERO SECTION

st.markdown("""
<div class="hero">
    <h1>🌿 AI Diet Assistant</h1>
    <p>Personalized recommendations. Smarter planning.
    Designed around your lifestyle.</p>
</div>
""", unsafe_allow_html=True)


# AUTHENTICATION

if not st.session_state.get("authenticated", False):

    show_auth()

    st.stop()


# AUTHENTICATED USER

user_id = st.session_state["user_id"]

username = st.session_state["username"]


# ACCOUNT HEADER

col1, col2 = st.columns([5, 1])

with col1:

    st.subheader(f"Welcome, {username}")

with col2:

    if st.button("Logout", use_container_width=True):

        logout()


st.divider()



# LOAD EXISTING PROFILE AND WEEKLY PLAN

if "profile_loaded" not in st.session_state:

    saved_profile = load_profile(user_id)

    saved_plan = load_weekly_plan(user_id)

    st.session_state["profile_loaded"] = True

    if saved_profile is not None:

        st.session_state["user_profile"] = saved_profile

        st.session_state["answers"] = saved_profile.copy()

        st.session_state["step"] = 3

        st.session_state["returning_user"] = True

        if saved_plan is not None:

            st.session_state["weekly_result"] = saved_plan

    else:

        st.session_state["answers"] = {}

        st.session_state["step"] = 1

        st.session_state["returning_user"] = False



# QUESTIONNAIRE

if "weekly_result" not in st.session_state:

    if st.session_state.get("returning_user"):

        st.info(
            "Your saved profile has been loaded. "
            "Review your weekly schedule or go back "
            "to update your personal information."
        )

    user_data = show_questionnaire()

    if user_data is not None:

        with st.spinner(
            "Preparing your personalized weekly plan..."
        ):

            try:

                result = generate_weekly_plan(user_data)

                if not save_profile(user_id, user_data):

                    raise RuntimeError(
                        "Profile could not be saved."
                    )

                plan_id = save_weekly_plan(
                    user_id, result
                )

                print(
                    f"Weekly plan saved! Plan ID: {plan_id}"
                )

                st.session_state["user_profile"] = user_data

                st.session_state["weekly_result"] = result

                st.session_state["returning_user"] = True

                st.rerun()

            except Exception as e:

                st.error(f"Error: {e}")



# USER DASHBOARD

else:

    profile = st.session_state["user_profile"]

    journal_enabled = profile.get(
        "enable_journal", True
    )

    if journal_enabled:

        weekly_tab, journal_tab, history_tab = st.tabs([
            "Weekly Plan",
            "Daily Journal",
            "User History"
        ])

        with weekly_tab:

            show_dashboard(
                st.session_state["weekly_result"]
            )

        with journal_tab:

            show_daily_journal(user_id)

        with history_tab:

            show_user_history(user_id)

    else:

        weekly_tab, history_tab = st.tabs([
            "Weekly Plan",
            "User History"
        ])

        with weekly_tab:

            show_dashboard(
                st.session_state["weekly_result"]
            )

        with history_tab:

            show_user_history(user_id)


    st.divider()

    col1, col2 = st.columns(2)

    with col1:

        if st.button(
            "Create New Weekly Plan",
            use_container_width=True
        ):

            saved_profile = load_profile(user_id)

            st.session_state.pop("weekly_result", None)

            st.session_state["answers"] = (
                saved_profile or {}
            ).copy()

            st.session_state["step"] = 3

            st.rerun()

    with col2:

        if st.button(
            "Edit Profile",
            use_container_width=True
        ):

            saved_profile = load_profile(user_id)

            st.session_state.pop("weekly_result", None)

            st.session_state["answers"] = (
                saved_profile or {}
            ).copy()

            st.session_state["step"] = 1

            st.rerun()


st.divider()

st.caption(
    "AI Diet Assistant | "
    "Personalized Weekly Recommendation System"
)
