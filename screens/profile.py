
import streamlit as st


def show_profile():

    if not st.session_state.authenticated:
        st.warning("Please sign in to view your profile.")
        st.stop()

    user = st.session_state.user_info

    st.title("My Profile")
    st.caption("Your personal account information in one place.")

    st.divider()

    st.subheader("Account Details")

    st.markdown(
        f"""
        <div style="
            background: linear-gradient(135deg, #F3EFFF, #FFF0F5);
            padding: 25px;
            border-radius: 15px;
            margin-bottom: 15px;
        ">
            <h2 style="color: #514477; margin-bottom: 5px;">
                {user['full_name']}
            </h2>
            <p style="color: #766B91; margin: 0;">
                MoodMentor Member
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Full Name**")
        st.write(user["full_name"])

    with col2:
        st.markdown("**Email Address**")
        st.write(user["email"])

    st.markdown("**Account ID**")
    st.code(f"#{user['user_id']}")

    st.divider()

    st.subheader("Account Security")
    st.success(
        "Your account is authenticated using PostgreSQL "
        "and bcrypt password hashing."
    )
