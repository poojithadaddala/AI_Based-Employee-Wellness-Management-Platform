
import streamlit as st
from utils.database import register_user


def show_register():
    st.title("Create an Account")

    with st.form("register_form"):
        full_name = st.text_input("Full Name")
        email = st.text_input("Email Address")
        password = st.text_input("Password", type="password")
        confirm_password = st.text_input(
            "Confirm Password",
            type="password"
        )
        submit = st.form_submit_button("Register")

        if submit:
            if not full_name or not email or not password:
                st.error("Please fill in all required fields.")
            elif password != confirm_password:
                st.error("Passwords do not match.")
            elif len(password) < 6:
                st.error("Password must be at least 6 characters long.")
            else:
                ok, msg = register_user(full_name, email, password)

                if ok:
                    st.success(msg)
                    st.info(
                        "Click 'Login' in the sidebar to access your account."
                    )
                else:
                    st.error(msg)
