
import streamlit as st


def show_home():

    st.markdown("""
        <div style="
            background: linear-gradient(120deg, #F0EAFB 0%, #FCECF2 55%, #FFF6E9 100%);
            padding: 45px 38px;
            border-radius: 25px;
            border: 1px solid #E9DFF3;
            margin-bottom: 30px;
            position: relative;
            overflow: hidden;
        ">
            <div style="font-size: 15px; color: #88749F;
                        letter-spacing: 2px; margin-bottom: 12px;">
                A SPACE FOR YOU ✿
            </div>
            <h1 style="color: #51416F; font-size: 38px;
                       margin-bottom: 12px;">
                A little space for your thoughts.
            </h1>
            <p style="color: #75688C; font-size: 17px;
                      line-height: 1.8; max-width: 650px;">
                Your thoughts matter. Take a moment, express yourself,
                and understand the feelings behind your words.
            </p>
            <div style="color: #B49ACB; font-size: 20px;
                        margin-top: 15px;">
                ✿ &nbsp; ✧ &nbsp; ❀ &nbsp; ✧
            </div>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("""
        <div style="text-align:center; padding: 12px 10px 22px;">
            <h2 style="color:#51416F; font-size:27px;">
                A space to express. A moment to understand.
            </h2>
            <p style="color:#887C9F; font-size:15px;">
                Explore your thoughts, reflect on your emotions,
                and discover patterns in the words you share.
            </p>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("""
        <h3 style="color:#51416F; margin-bottom:18px;">
            What you can do with MoodMentor
        </h3>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
            <div style="
                background:linear-gradient(145deg,#FCECF2,#FFF5F7);
                padding:23px 18px;
                border-radius:18px;
                min-height:175px;
                border:1px solid #F4DDE8;
            ">
                <div style="font-size:30px;">💬</div>
                <h3 style="color:#79536D;">Express</h3>
                <p style="color:#887C9F;">
                    Write down your thoughts freely.
                    Give your feelings a space to be heard.
                </p>
            </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
            <div style="
                background:linear-gradient(145deg,#FDF3DF,#FFF9ED);
                padding:23px 18px;
                border-radius:18px;
                min-height:175px;
                border:1px solid #F1E3C8;
            ">
                <div style="font-size:30px;">🌷</div>
                <h3 style="color:#806744;">Understand</h3>
                <p style="color:#887C9F;">
                    Explore the emotions and tone
                    reflected in your words.
                </p>
            </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
            <div style="
                background:linear-gradient(145deg,#E8F4ED,#F3FAF5);
                padding:23px 18px;
                border-radius:18px;
                min-height:175px;
                border:1px solid #D8EBDD;
            ">
                <div style="font-size:30px;">📖</div>
                <h3 style="color:#527763;">Reflect</h3>
                <p style="color:#887C9F;">
                    Look back at your thoughts
                    and notice patterns over time.
                </p>
            </div>
        """, unsafe_allow_html=True)

    st.markdown("""
        <div style="
            text-align:center;
            padding:28px 10px 12px;
            color:#887C9F;
            font-size:14px;
        ">
            ✧ Your thoughts are personal. Your journey is your own. ✧
        </div>
    """, unsafe_allow_html=True)
