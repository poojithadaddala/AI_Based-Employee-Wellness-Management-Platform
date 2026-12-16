import streamlit as st
import pandas as pd
import plotly.express as px

from utils.sentiment import (
    preprocess_text,
    analyze_sentiment,
    get_supportive_message
)
from utils.emotion_model import analyze_emotions
from utils.database import (
    save_analysis,
    save_recommendations,
    save_recommendation_feedback
)
from utils.recommendations import generate_recommendations


EMOTION_COLORS = [
    "#8067BC", "#9A83CC", "#B39DDB",
    "#C8B8E8", "#D8CCEF", "#E7DFF5"
]
DONUT_THRESHOLD = 0.10


def show_sentiment_scores(scores):
    st.subheader("Sentiment Scores")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Compound", f"{scores['compound']:.4f}")
    col2.metric("Positive", f"{scores['pos']:.4f}")
    col3.metric("Neutral", f"{scores['neu']:.4f}")
    col4.metric("Negative", f"{scores['neg']:.4f}")


def show_emotion_charts(emotion_scores):
    st.subheader("Emotion Analysis")

    emotion_df = pd.DataFrame({
        "Emotion": [name.capitalize() for name in emotion_scores],
        "Score": [float(value) * 100 for value in emotion_scores.values()]
    }).sort_values("Score", ascending=False)

    bar_fig = px.bar(
        emotion_df,
        x="Emotion",
        y="Score",
        text=emotion_df["Score"].map(lambda value: f"{value:.2f}%"),
        color_discrete_sequence=["#8067BC"]
    )
    bar_fig.update_traces(textposition="outside", cliponaxis=False)
    bar_fig.update_layout(
        height=380,
        yaxis_title="Model score (%)",
        xaxis_title="",
        showlegend=False,
        yaxis_range=[0, max(5, emotion_df["Score"].max() * 1.25)]
    )
    st.plotly_chart(bar_fig, use_container_width=True)

    st.write("**Emotion Distribution**")
    main_emotions = emotion_df[emotion_df["Score"] >= DONUT_THRESHOLD * 100]
    other_emotions = emotion_df[emotion_df["Score"] < DONUT_THRESHOLD * 100]

    donut_rows = []
    for _, row in main_emotions.iterrows():
        donut_rows.append({
            "Emotion": row["Emotion"],
            "Score": row["Score"]
        })

    if not other_emotions.empty:
        donut_rows.append({
            "Emotion": "Other Emotions",
            "Score": other_emotions["Score"].sum()
        })

    if not donut_rows:
        donut_rows = [{"Emotion": "Other Emotions", "Score": 1}]

    donut_df = pd.DataFrame(donut_rows)
    donut_fig = px.pie(
        donut_df,
        names="Emotion",
        values="Score",
        hole=0.58,
        color_discrete_sequence=EMOTION_COLORS
    )
    donut_fig.update_traces(textposition="inside", textinfo="label+percent")
    donut_fig.update_layout(height=350, showlegend=True)
    st.plotly_chart(donut_fig, use_container_width=True)
    st.caption(
        "The donut shows the relative share of the model scores. "
        "The six emotion scores are independent and do not have to add up to 100%."
    )


def show_preprocessing(nlp_result, sample=False):
    with st.expander("Show NLP Preprocessing Pipeline"):
        limit = 50 if sample else None
        st.write("**Tokens:**", nlp_result["tokens"][:limit])
        st.write("**Filtered Tokens:**", nlp_result["filtered"][:limit])
        st.write("**Lemmatized Words:**", nlp_result["lemmatized"][:limit])


def show_analysis_overview(result):
    st.subheader("Analysis Overview")
    st.write(f"**Sentiment:** {result['sentiment']}")
    message = get_supportive_message(result["sentiment"])
    st.markdown(
        f'<div class="support-box">💡 <b>Supportive Note:</b> {message}</div>',
        unsafe_allow_html=True
    )
    show_sentiment_scores(result["scores"])
    show_emotion_charts(result["emotion_scores"])
    show_preprocessing(result["nlp"])

def clear_analysis_state():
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

def show_recommendation_cards():
    recommendations = st.session_state.get("latest_recommendations", [])
    recommendation_ids = st.session_state.get("latest_recommendation_ids", [])
    user_id = st.session_state.user_info["user_id"]

    if not recommendations:
        return

    st.subheader("🌿 Recommendations for You")

    for index, recommendation in enumerate(recommendations):
        if index >= len(recommendation_ids):
            st.warning("A recommendation could not be saved to the database.")
            continue

        recommendation_id = recommendation_ids[index]
        with st.container(border=True):
            st.write(recommendation["recommendation"])

            status = st.session_state.get(
                f"feedback_status_{recommendation_id}", ""
            )
            if status:
                st.caption(status)

            col1, col2 = st.columns(2)
            with col1:
                if st.button("Accept", key=f"accept_{recommendation_id}"):
                    saved = save_recommendation_feedback(
                        user_id, recommendation_id, "accepted"
                    )
                    if saved:
                        st.session_state[
                            f"feedback_status_{recommendation_id}"
                        ] = "You accepted this recommendation."
                        st.rerun()
                    st.error("Could not save your feedback. Please try again.")

            with col2:
                if st.button("Reject", key=f"reject_{recommendation_id}"):
                    saved = save_recommendation_feedback(
                        user_id, recommendation_id, "rejected"
                    )
                    if saved:
                        st.session_state[
                            f"feedback_status_{recommendation_id}"
                        ] = "Your rejection feedback has been recorded."
                        st.rerun()
                    st.error("Could not save your feedback. Please try again.")

            comment = st.text_area(
                "Share your feedback",
                key=f"comment_{recommendation_id}",
                placeholder="Write your thoughts about this recommendation..."
            )
            if st.button("Submit Comment", key=f"comment_submit_{recommendation_id}"):
                if not comment.strip():
                    st.warning("Please enter a comment first.")
                else:
                    saved = save_recommendation_feedback(
                        user_id,
                        recommendation_id,
                        "commented",
                        comment.strip()
                    )
                    if saved:
                        st.session_state[
                            f"feedback_status_{recommendation_id}"
                        ] = "Your comment has been saved."
                        st.rerun()
                    st.error("Could not save your comment. Please try again.")
    st.divider()

    if st.button("＋ Analyze Another Text", key="analyze_another_text"):
        clear_analysis_state()
        st.rerun()

def save_and_prepare_recommendations(user_id, entry_id, emotion_scores):
    if entry_id is None:
        return [], []

    recommendations = generate_recommendations(emotion_scores)
    recommendation_ids = save_recommendations(
        user_id, entry_id, recommendations
    )
    return recommendations, recommendation_ids


def show_analyze():
    if not st.session_state.get("authenticated", False):
        st.warning("Please sign in to run analysis.")
        st.stop()

    st.title("Sentiment & Tone Analysis")
    st.caption("Select an input mode below to analyze text.")

    mode = st.radio(
        "Input Method",
        ["Manual Text Input", "TXT File Upload", "CSV File Upload"],
        horizontal=True
    )

    user_id = st.session_state.user_info["user_id"]

    # Manual text analysis
    if mode == "Manual Text Input":
        user_text = st.text_area(
            "Enter your thoughts or text here:",
            height=150,
            placeholder="Write a reflection or paste a paragraph..."
        )

        if st.button("Analyze Text", type="primary"):
            if not user_text.strip():
                st.warning("Please enter some text before analyzing.")
            else:
                nlp_result = preprocess_text(user_text)
                sentiment, scores = analyze_sentiment(user_text)
                emotion_scores = analyze_emotions(user_text)

                entry_id = save_analysis(
                    user_id, user_text, "manual", None,
                    sentiment, scores, emotion_scores
                )

                if entry_id is None:
                    st.error("Analysis could not be saved. Please try again.")
                else:
                    recommendations, recommendation_ids = (
                        save_and_prepare_recommendations(
                            user_id, entry_id, emotion_scores
                        )
                    )
                    st.session_state["latest_manual_analysis"] = {
                        "sentiment": sentiment,
                        "scores": scores,
                        "emotion_scores": emotion_scores,
                        "nlp": nlp_result
                    }
                    st.session_state["latest_recommendations"] = recommendations
                    st.session_state["latest_recommendation_ids"] = recommendation_ids
                    st.rerun()

        # Keep the results visible after Accept, Reject or Comment causes a rerun.
        result = st.session_state.get("latest_manual_analysis")
        if result:
            st.divider()
            show_recommendation_cards()
            st.divider()
            show_analysis_overview(result)

    # TXT file analysis
    elif mode == "TXT File Upload":
        uploaded_txt = st.file_uploader("Upload a .txt file", type=["txt"])

        if uploaded_txt is not None:
            raw_text = uploaded_txt.read().decode(
                "utf-8", errors="ignore"
            ).strip()

            if not raw_text:
                st.error("The uploaded file is empty.")
            else:
                st.write(f"**File preview ({len(raw_text)} characters):**")
                st.text_area(
                    "Content Preview",
                    raw_text[:500] + ("..." if len(raw_text) > 500 else ""),
                    height=100,
                    disabled=True
                )

                if st.button("Analyze Entire Document", type="primary"):
                    nlp_result = preprocess_text(raw_text)
                    sentiment, scores = analyze_sentiment(raw_text)
                    emotion_scores = analyze_emotions(raw_text)

                    entry_id = save_analysis(
                        user_id, raw_text, "txt", None,
                        sentiment, scores, emotion_scores
                    )

                    if entry_id is None:
                        st.error("The document analysis could not be saved.")
                    else:
                        recommendations, recommendation_ids = (
                            save_and_prepare_recommendations(
                                user_id, entry_id, emotion_scores
                            )
                        )
                        st.session_state["latest_txt_analysis"] = {
                            "sentiment": sentiment,
                            "scores": scores,
                            "emotion_scores": emotion_scores,
                            "nlp": nlp_result
                        }
                        st.session_state["latest_recommendations"] = recommendations
                        st.session_state["latest_recommendation_ids"] = recommendation_ids
                        st.rerun()

        result = st.session_state.get("latest_txt_analysis")
        if result:
            st.divider()
            show_recommendation_cards()
            st.divider()
            show_analysis_overview(result)

    # CSV row-by-row analysis
    elif mode == "CSV File Upload":
        uploaded_csv = st.file_uploader("Upload a CSV file", type=["csv"])

        if uploaded_csv is not None:
            try:
                df = pd.read_csv(uploaded_csv)

                if df.empty:
                    st.error("The uploaded CSV is empty.")
                else:
                    st.write("File preview:")
                    st.dataframe(df.head(3), use_container_width=True)

                    text_col = st.selectbox(
                        "Select the column containing text to analyze:",
                        df.columns
                    )

                    if st.button("Analyze CSV Rows", type="primary"):
                        valid_rows = df[
                            df[text_col].notna()
                            & (df[text_col].astype(str).str.strip() != "")
                        ]

                        if valid_rows.empty:
                            st.warning("No valid text rows found in that column.")
                        else:
                            results = []
                            progress = st.progress(0)
                            total = len(valid_rows)

                            for index, (original_index, row) in enumerate(
                                valid_rows.iterrows()
                            ):
                                text_value = str(row[text_col]).strip()
                                nlp_result = preprocess_text(text_value)
                                sentiment, scores = analyze_sentiment(text_value)
                                emotion_scores = analyze_emotions(text_value)

                                entry_id = save_analysis(
                                    user_id,
                                    text_value,
                                    "csv",
                                    int(original_index) + 1,
                                    sentiment,
                                    scores,
                                    emotion_scores
                                )

                                results.append({
                                    "Row": int(original_index) + 1,
                                    "Text": text_value,
                                    "Sentiment": sentiment,
                                    "Compound": round(scores["compound"], 4),
                                    "Positive": round(scores["pos"], 4),
                                    "Neutral": round(scores["neu"], 4),
                                    "Negative": round(scores["neg"], 4),
                                    "Anger": round(emotion_scores["anger"], 4),
                                    "Fear": round(emotion_scores["fear"], 4),
                                    "Joy": round(emotion_scores["joy"], 4),
                                    "Love": round(emotion_scores["love"], 4),
                                    "Sadness": round(emotion_scores["sadness"], 4),
                                    "Surprise": round(emotion_scores["surprise"], 4),
                                    "Saved": entry_id is not None
                                })
                                progress.progress((index + 1) / total)

                            results_df = pd.DataFrame(results)
                            saved_count = int(results_df["Saved"].sum())
                            st.success(
                                f"Processed {len(results_df)} rows; "
                                f"{saved_count} saved to your history."
                            )
                            st.dataframe(results_df, use_container_width=True)

                            download_data = results_df.drop(
                                columns=["Saved"]
                            ).to_csv(index=False).encode("utf-8")

                            st.download_button(
                                "Download Results as CSV",
                                data=download_data,
                                file_name="moodmentor_batch_results.csv",
                                mime="text/csv"
                            )

            except Exception as error:
                st.error(f"Error reading or analyzing the CSV file: {error}")
