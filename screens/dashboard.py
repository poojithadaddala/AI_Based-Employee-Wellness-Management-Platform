
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime

from utils.database import fetch_user_history


def show_dashboard():

    if not st.session_state.authenticated:
        st.warning("Please sign in to access your dashboard.")
        st.stop()

    # ---------- PAGE SETUP ----------
    user = st.session_state.user_info
    history = fetch_user_history(user["user_id"])

    now = datetime.now().astimezone()
    hour = now.hour

    if 5 <= hour < 12:
        greeting = "Good morning"
        greeting_emoji = "🌅"
    elif 12 <= hour < 17:
        greeting = "Good afternoon"
        greeting_emoji = "☀️"
    elif 17 <= hour < 21:
        greeting = "Good evening"
        greeting_emoji = "🌆"
    else:
        greeting = "Good night"
        greeting_emoji = "🌙"

    # ---------- CUSTOM STYLING ----------
    st.markdown("""
    <style>
    .welcome-box {
        background: linear-gradient(120deg, #F0EAFE, #FCEEF5);
        padding: 30px;
        border-radius: 20px;
        margin-bottom: 25px;
    }

    .welcome-box h1 {
        color: #49366D;
        font-size: 30px;
        margin-bottom: 8px;
    }

    .welcome-box p {
        color: #76678D;
        font-size: 15px;
        margin-bottom: 0;
    }

    .overview-card {
        background: #FFFFFF;
        border: 1px solid #EEE8F5;
        padding: 20px;
        border-radius: 16px;
        min-height: 120px;
    }

    .overview-label {
        color: #81748F;
        font-size: 14px;
    }

    .overview-value {
        color: #49366D;
        font-size: 27px;
        font-weight: 700;
        margin-top: 10px;
    }

    .section-heading {
        color: #49366D;
        font-size: 21px;
        font-weight: 650;
        margin-top: 15px;
    }
    </style>
    """, unsafe_allow_html=True)

    # ---------- WELCOME SECTION ----------
    st.markdown(
        f"""
        <div class="welcome-box">
            <h1>{greeting} {greeting_emoji}</h1>
            <p>Welcome back, {user['full_name']}!</p>
            <p>Take a moment for yourself. Your thoughts and feelings matter.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # ---------- PERSONAL OVERVIEW ----------
    st.markdown(
        '<div class="section-heading">Your Overview</div>',
        unsafe_allow_html=True
    )

    total_count = len(history)

    emotion_columns = {
        "Anger": "emotion_anger",
        "Fear": "emotion_fear",
        "Joy": "emotion_joy",
        "Love": "emotion_love",
        "Sadness": "emotion_sadness",
        "Surprise": "emotion_surprise"
    }

    emotion_data = []

    for record in history:
        for emotion, column in emotion_columns.items():
            score = record.get(column)

            if score is not None:
                emotion_data.append({
                    "Emotion": emotion,
                    "Score": float(score)
                })

    most_predicted = "Not available"

    if emotion_data:
        emotion_df = pd.DataFrame(emotion_data)
        averages = emotion_df.groupby("Emotion")["Score"].mean()
        most_predicted = averages.idxmax()

    col1, col2 = st.columns(2)

    with col1:
        st.markdown(
            f"""
            <div class="overview-card">
                <div class="overview-label">Total Analyses</div>
                <div class="overview-value">{total_count}</div>
                <div class="overview-label">Texts analysed so far</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            f"""
            <div class="overview-card">
                <div class="overview-label">Most Predicted Emotion</div>
                <div class="overview-value">{most_predicted}</div>
                <div class="overview-label">Based on saved emotion scores</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    # ---------- MODEL PERFORMANCE ----------
    st.markdown(
        '<div class="section-heading">🧠 Model Performance</div>',
        unsafe_allow_html=True
    )

    st.caption(
        "DistilBERT evaluation results on the held-out GoEmotions test dataset."
    )

    metrics = [
        ("Macro F1-Score", "85.21%"),
        ("Precision", "86.72%"),
        ("Recall", "83.83%"),
        ("Micro F1-Score", "86.27%")
    ]

    metric_columns = st.columns(4)

    for column, (label, value) in zip(metric_columns, metrics):
        with column:
            st.metric(label, value)

    # ---------- PER-EMOTION F1 CHART ----------
    st.markdown(
        '<div class="section-heading">Per-Emotion F1 Scores</div>',
        unsafe_allow_html=True
    )

    emotion_f1 = pd.DataFrame({
        "Emotion": [
            "Anger", "Fear", "Joy",
            "Love", "Sadness", "Surprise"
        ],
        "F1 Score": [
            87, 81, 85, 92, 83, 82
        ]
    })

    fig = px.bar(
        emotion_f1,
        x="F1 Score",
        y="Emotion",
        orientation="h",
        text="F1 Score",
        range_x=[0, 100]
    )

    fig.update_traces(
        marker_color="#A78BCA",
        texttemplate="%{text}%",
        textposition="outside"
    )

    fig.update_layout(
        height=330,
        plot_bgcolor="white",
        paper_bgcolor="white",
        xaxis_title="F1 Score (%)",
        yaxis_title="",
        showlegend=False,
        margin=dict(l=10, r=35, t=15, b=10),
        font=dict(color="#655779"),
        xaxis=dict(showgrid=True, gridcolor="#F0ECF5")
    )

    st.plotly_chart(fig, use_container_width=True)

    st.caption(
        "Test samples: 949 | Classification threshold: 0.50"
    )

    # ---------- QUICK ACTION ----------
    st.write("")

    if st.button("✨ Start New Analysis", type="primary"):
        st.session_state.current_page = "Analyze Text"
        st.rerun()
