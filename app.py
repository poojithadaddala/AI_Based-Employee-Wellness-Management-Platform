import streamlit as st

from screens.home import show_home
from screens.login import show_login
from screens.register import show_register
from screens.dashboard import show_dashboard
from screens.analyze import show_analyze
from screens.history import show_history
from screens.profile import show_profile
from screens.admin import show_admin

st.set_page_config(
    page_title="MoodMentor — Tone Analyzer",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
.stApp {
    background-color: #FBF9FF;
    color: #373047;
    font-family: 'Segoe UI', sans-serif;
}
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}
section[data-testid="stSidebar"] {
    background-color: #F0EAFB;
    border-right: 1px solid #E5DCF5;
}
h1, h2, h3 {
    color: #51416F;
    font-weight: 650;
}
.metric-card {
    background-color: #FFFFFF;
    border: 1px solid #E8DFF5;
    border-radius: 18px;
    padding: 20px;
    text-align: center;
    box-shadow: 0 4px 14px rgba(91, 67, 125, 0.06);
}
.support-box {
    background-color: #F0F8F3;
    border-left: 4px solid #8BBFA5;
    padding: 16px 20px;
    border-radius: 12px;
    margin-top: 15px;
    margin-bottom: 15px;
}
.stButton > button {
    background-color: #8D75B5;
    color: white;
    border: none;
    border-radius: 12px;
    padding: 10px 20px;
    font-weight: 600;
    transition: 0.2s ease;
}
.stButton > button:hover {
    background-color: #735B9C;
    color: white;
    border: none;
}
.stTextInput input,
.stTextArea textarea {
    border-radius: 10px;
    border: 1px solid #DED3EF;
    background-color: #FFFFFF;
}
hr {
    border-color: #E8DFF5;
}
</style>
""", unsafe_allow_html=True)


if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "user_info" not in st.session_state:
    st.session_state.user_info = None
if "current_page" not in st.session_state:
    st.session_state.current_page = "Home"

with st.sidebar:
    st.markdown("""
        <div style="text-align:center; padding:18px 5px 25px 5px;">
            <div style="font-size:42px;">🦋</div>
            <h2 style="color:#51416F; margin-bottom:0;">MoodMentor</h2>
            <p style="color:#887C9F; font-size:12px;">
                Your space to understand emotions
            </p>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    if st.session_state.authenticated and st.session_state.user_info:
        st.markdown(f"""
            <div style="
                background:#FFFFFF;
                padding:14px;
                border-radius:14px;
                margin-bottom:18px;
                border:1px solid #E8DFF5;">
                <p style="color:#887C9F; font-size:12px; margin:0;">
                    WELCOME BACK
                </p>
                <p style="color:#51416F; font-size:16px;
                          font-weight:600; margin:5px 0 0 0;">
                    {st.session_state.user_info['full_name']}
                </p>
            </div>
        """, unsafe_allow_html=True)

        if st.session_state.user_info.get("role") == "admin":
            nav_options = ["Admin Portal", "Sign Out"]
        else:
            nav_options = [
                "Dashboard", "Analyze Text", "My History",
                "My Profile", "Sign Out"
            ]
    else:
        nav_options = ["Home", "Register", "Login"]

    st.markdown("**MENU**")

    selected_page = st.radio(
        "Navigation",
        nav_options,
        index=(
            nav_options.index(st.session_state.current_page)
            if st.session_state.current_page in nav_options else 0
        ),
        label_visibility="collapsed"
    )
def clear_analysis_when_leaving():
    keys_to_clear = [
        "latest_manual_analysis",
        "latest_txt_analysis",
        "latest_recommendations",
        "latest_recommendation_ids",
        "manual_text_input",
        "txt_file_upload",
    ]

    for key in keys_to_clear:
        st.session_state.pop(key, None)

    for key in list(st.session_state.keys()):
        if key.startswith("feedback_status_") or key.startswith("comment_"):
            st.session_state.pop(key, None)


if selected_page != st.session_state.current_page:

    if st.session_state.current_page == "Analyze Text":
        clear_analysis_when_leaving()

    st.session_state.current_page = selected_page
    st.rerun()

if st.session_state.current_page == "Home":
    show_home()
elif st.session_state.current_page == "Register":
    show_register()
elif st.session_state.current_page == "Login":
    show_login()
elif st.session_state.current_page == "Dashboard":
    show_dashboard()
elif st.session_state.current_page == "Analyze Text":
    show_analyze()
elif st.session_state.current_page == "My History":
    show_history()
elif st.session_state.current_page == "My Profile":
    show_profile()
elif st.session_state.current_page == "Admin Portal":
    show_admin()
elif st.session_state.current_page == "Sign Out":
    st.session_state.authenticated = False
    st.session_state.user_info = None
    st.session_state.current_page = "Home"
    st.success("You have been signed out.")
    st.rerun()
