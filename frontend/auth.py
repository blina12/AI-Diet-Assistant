
import streamlit as st

from services.auth_service import (
    register_user,
    login_user
)


def show_auth():

    st.header("Welcome to AI Diet Assistant")

    st.write(
        "Sign in or create an account to access "
        "your personalized weekly plan."
    )

    login_tab, register_tab = st.tabs([
        "Sign In",
        "Create Account"
    ])

    # LOGIN
    with login_tab:

        with st.form("login_form"):

            username = st.text_input(
                "Username"
            )

            password = st.text_input(
                "Password",
                type="password"
            )

            submitted = st.form_submit_button(
                "Sign In",
                use_container_width=True,
                type="primary"
            )

            if submitted:

                user = login_user(
                    username,
                    password
                )

                if user is not None:

                    st.session_state.clear()

                    st.session_state["authenticated"] = True

                    st.session_state["user_id"] = user["user_id"]

                    st.session_state["username"] = user["username"]

                    st.rerun()

                else:

                    st.error(
                        "Invalid username or password."
                    )

    # REGISTER
    with register_tab:

        with st.form("register_form"):

            new_username = st.text_input(
                "Choose a username"
            )

            new_password = st.text_input(
                "Create password",
                type="password"
            )

            confirm_password = st.text_input(
                "Confirm password",
                type="password"
            )

            submitted = st.form_submit_button(
                "Create Account",
                use_container_width=True,
                type="primary"
            )

            if submitted:

                if new_password != confirm_password:

                    st.error(
                        "Passwords do not match."
                    )

                else:

                    success, message = register_user(
                        new_username,
                        new_password
                    )

                    if success:

                        st.success(message)

                        st.info(
                            "You can now sign in "
                            "using your account."
                        )

                    else:

                        st.error(message)


def logout():

    st.session_state.clear()

    st.rerun()
