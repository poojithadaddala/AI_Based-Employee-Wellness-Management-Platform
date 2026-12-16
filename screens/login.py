
import streamlit as st
from utils.database import authenticate_user


def show_login():
    st.title("Sign In")

    with st.form("login_form"):
        email = st.text_input("Email Address")
        password = st.text_input("Password", type="password")
        submit = st.form_submit_button("Sign In")

        if submit:
            if not email or not password:
                st.error("Please enter both email and password.")
            else:
                user, msg = authenticate_user(email, password)

                if user:
                    st.session_state.authenticated = True
                    st.session_state.user_info = user

                    if user.get("role") == "admin":
                        st.session_state.current_page = "Admin Portal"
                    else:
                        st.session_state.current_page = "Dashboard"

                    st.rerun()
                else:
                    st.error(msg)
