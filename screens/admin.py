
import streamlit as st
import pandas as pd
import plotly.express as px
from utils.database import get_db_connection


EMOTION_COLUMNS = {
    "Anger": "emotion_anger",
    "Fear": "emotion_fear",
    "Joy": "emotion_joy",
    "Love": "emotion_love",
    "Sadness": "emotion_sadness",
    "Surprise": "emotion_surprise",
}


def load_admin_data():
    """Load data from PostgreSQL for the admin portal."""

    with get_db_connection() as conn:

        users = conn.execute("""
            SELECT user_id, full_name, email, created_at, role
            FROM users
            WHERE role = 'user'
            ORDER BY created_at DESC
        """).fetchall()

        journals = conn.execute("""
            SELECT
                entry_id, user_id, original_text, input_type,
                row_number, sentiment, positive_score,
                negative_score, neutral_score, compound_score,
                created_at,
                emotion_anger, emotion_fear, emotion_joy,
                emotion_love, emotion_sadness, emotion_surprise
            FROM journal_entries
            ORDER BY created_at DESC
        """).fetchall()

        recommendations = conn.execute("""
            SELECT
                r.recommendation_id,
                r.user_id,
                r.entry_id,
                r.recommendation_text,
                r.emotion_label,
                r.created_at,
                f.feedback_type,
                f.comment,
                f.created_at AS feedback_date
            FROM recommendations r
            LEFT JOIN recommendation_feedback f
                ON r.recommendation_id = f.recommendation_id
            ORDER BY r.created_at DESC
        """).fetchall()

    return (
        pd.DataFrame(users),
        pd.DataFrame(journals),
        pd.DataFrame(recommendations)
    )

def get_detected_emotion(row):
    scores = {}

    for emotion, column in EMOTION_COLUMNS.items():
        value = row.get(column)

        if pd.notna(value):
            scores[emotion] = float(value)

    if not scores or max(scores.values()) <= 0:
        return None

    return max(scores, key=scores.get)

def show_admin():

    user = st.session_state.get("user_info")

    # Admin authentication and access protection
    if not st.session_state.get("authenticated") or not user:
        st.error("Please sign in first.")
        st.stop()

    if user.get("role") != "admin":
        st.error("You are not authorized to access this page.")
        st.stop()

    st.title("🛡️ MoodMentor Admin Portal")
    st.caption("Monitor users, journal activity, emotions and recommendations.")

    try:
        users_df, journals_df, recommendations_df = load_admin_data()

    except Exception as error:
        st.error("Unable to load admin data from the database.")
        st.exception(error)
        return

    # Prepare data
    if not journals_df.empty:
        journals_df["detected_emotion"] = journals_df.apply(
            get_detected_emotion, axis=1
        )
        journals_df["created_at"] = pd.to_datetime(
            journals_df["created_at"]
        )

    if not recommendations_df.empty:
        recommendations_df["created_at"] = pd.to_datetime(
            recommendations_df["created_at"]
        )

    if not users_df.empty:
        users_df["created_at"] = pd.to_datetime(
            users_df["created_at"]
        )

    # Sidebar filters
    st.sidebar.markdown("---")
    st.sidebar.subheader("Admin Filters")

    if not journals_df.empty:
        min_date = journals_df["created_at"].min().date()
        max_date = journals_df["created_at"].max().date()

        date_range = st.sidebar.date_input(
            "Analysis date range",
            value=(min_date, max_date)
        )

        if isinstance(date_range, tuple) and len(date_range) == 2:
            start_date, end_date = date_range

            filtered_journals = journals_df[
                journals_df["created_at"].dt.date.between(
                    start_date, end_date
                )
            ].copy()
        else:
            filtered_journals = journals_df.copy()

    else:
        filtered_journals = journals_df.copy()

    # Filter recommendations to selected period
    if not recommendations_df.empty and not filtered_journals.empty:
        valid_entry_ids = filtered_journals["entry_id"].tolist()

        filtered_recommendations = recommendations_df[
            recommendations_df["entry_id"].isin(valid_entry_ids)
        ].copy()
    else:
        filtered_recommendations = recommendations_df.iloc[0:0].copy()

    # Main navigation
    overview_tab, emotion_tab, people_tab, reports_tab = st.tabs([
        "📊 Overview",
        "💜 Emotion Analytics",
        "👥 People & Journal Activity",
        "📁 Reports"
    ])

    # --------------------------------------------------
    # OVERVIEW
    # --------------------------------------------------
    with overview_tab:

        st.subheader("Platform Overview")

        total_users = len(users_df)
        total_analyses = len(filtered_journals)
        total_recommendations = len(filtered_recommendations)

        accepted = (
            filtered_recommendations["feedback_type"]
            .eq("accepted").sum()
            if not filtered_recommendations.empty else 0
        )

        rejected = (
            filtered_recommendations["feedback_type"]
            .eq("rejected").sum()
            if not filtered_recommendations.empty else 0
        )

        col1, col2, col3 = st.columns(3)

        col1.metric("Registered Users", total_users)
        col2.metric("Journal Analyses", total_analyses)
        col3.metric("Recommendations", total_recommendations)

        col4, col5, col6 = st.columns(3)

        col4.metric("Accepted", int(accepted))
        col5.metric("Rejected", int(rejected))
        col6.metric("Other / No Feedback", max(
            total_recommendations - accepted - rejected, 0
        ))

        st.divider()

        st.subheader("Platform Activity")

        if not filtered_journals.empty:

            activity = (
                filtered_journals.groupby(
                    filtered_journals["created_at"].dt.date
                )
                .size()
                .reset_index(name="Analyses")
            )

            activity.columns = ["Date", "Analyses"]

            fig = px.line(
                activity,
                x="Date",
                y="Analyses",
                markers=True,
                title="Daily Journal Analyses"
            )

            st.plotly_chart(fig, use_container_width=True)

        else:
            st.info("No journal analyses found in this date range.")

    # --------------------------------------------------
    # EMOTION ANALYTICS
    # --------------------------------------------------
    with emotion_tab:

        st.subheader("Sentiment Distribution")

        if not filtered_journals.empty:

            sentiment_counts = (
                filtered_journals["sentiment"]
                .fillna("Unknown")
                .value_counts()
                .reset_index()
            )

            sentiment_counts.columns = ["Sentiment", "Count"]

            emotion_col, sentiment_col = st.columns(2)

            with sentiment_col:
                fig = px.pie(
                    sentiment_counts,
                    names="Sentiment",
                    values="Count",
                    hole=0.45,
                    title="Sentiment Distribution"
                )

                st.plotly_chart(
                    fig, use_container_width=True
                )

            # Emotion distribution
            emotion_counts = (
                filtered_journals["detected_emotion"]
                .dropna()
                .value_counts()
                .reset_index()
            )

            emotion_counts.columns = ["Emotion", "Count"]
            with emotion_col:
                fig = px.bar(
                    emotion_counts,
                    x="Emotion",
                    y="Count",
                    title="Detected Emotion Distribution",
                    color="Emotion"
                )

                st.plotly_chart(
                    fig, use_container_width=True
                )

            st.divider()

            st.subheader("Emotion Score Overview")

            score_columns = list(EMOTION_COLUMNS.values())

            emotion_scores = filtered_journals[
                score_columns
            ].mean().reset_index()

            emotion_scores.columns = ["Emotion", "Average Score"]

            emotion_scores["Emotion"] = emotion_scores["Emotion"].str.replace(
                "emotion_", "", regex=False
            ).str.title()

            fig = px.bar(
                emotion_scores,
                x="Emotion",
                y="Average Score",
                title="Average Emotion Scores"
            )

            st.plotly_chart(fig, use_container_width=True)

        else:
            st.info("No emotion data available for this period.")

    # --------------------------------------------------
    # PEOPLE AND JOURNAL ACTIVITY
    # --------------------------------------------------
    with people_tab:

        st.subheader("Registered Users")

        if users_df.empty:
            st.info("No registered users found.")

        else:
            search = st.text_input(
                "Search by user name or email",
                key="admin_user_search"
            )

            matched_users = users_df[
                users_df["full_name"].str.contains(
                    search, case=False, na=False
                )
                | users_df["email"].str.contains(
                    search, case=False, na=False
                )
            ]

            st.caption(f"{len(matched_users)} user(s) found")

            user_options = {
                f"{row['full_name']} — {row['email']}": row["user_id"]
                for _, row in matched_users.iterrows()
            }

            if user_options:

                selected_label = st.selectbox(
                    "Select a user to view their activity",
                    list(user_options.keys())
                )

                selected_user_id = user_options[selected_label]

                selected_user = users_df[
                    users_df["user_id"] == selected_user_id
                ].iloc[0]

                st.divider()

                st.subheader(selected_user["full_name"])

                st.write("Email:", selected_user["email"])
                st.write("Account created:", selected_user["created_at"])

                user_journals = journals_df[
                    journals_df["user_id"] == selected_user_id
                ].copy()

                user_recommendations = recommendations_df[
                    recommendations_df["user_id"] == selected_user_id
                ].copy()

                c1, c2 = st.columns(2)
                c1.metric("Total Analyses", len(user_journals))
                c2.metric("Recommendations", len(user_recommendations))

                st.divider()

                st.subheader("Journal Entries and Detected Moods")

                if user_journals.empty:
                    st.info("This user has no journal entries.")

                else:
                    for _, entry in user_journals.iterrows():

                        with st.expander(
                            f"Entry #{entry['entry_id']} | "
                            f"{entry['detected_emotion']} | "
                            f"{entry['created_at']}"
                        ):

                            st.write("**Original Journal Text:**")
                            st.write(entry["original_text"])

                            st.write(
                                "**Sentiment:**",
                                entry["sentiment"]
                            )

                            st.write(
                                "**Detected Emotion:**",
                                entry["detected_emotion"]
                            )

                            st.write(
                                "**Input Type:**",
                                entry["input_type"]
                            )

                            st.write("**Emotion Scores:**")

                            score_data = {
                                emotion: entry[column]
                                for emotion, column in EMOTION_COLUMNS.items()
                            }

                            st.json(score_data)

                            entry_recommendations = user_recommendations[
                                user_recommendations["entry_id"]
                                == entry["entry_id"]
                            ]

                            st.write("**AI Recommendations and Feedback:**")

                            if entry_recommendations.empty:
                                st.caption("No recommendations recorded.")

                            else:
                                for _, rec in entry_recommendations.iterrows():

                                    st.markdown(
                                        f"**Recommendation:** "
                                        f"{rec['recommendation_text']}"
                                    )

                                    st.write(
                                        "Emotion label:",
                                        rec["emotion_label"]
                                    )

                                    feedback = rec["feedback_type"]

                                    if pd.isna(feedback):
                                        st.write("Feedback: No feedback yet")
                                    else:
                                        st.write("Feedback:", feedback)

                                    comment = rec["comment"]

                                    if pd.notna(comment) and comment:
                                        st.write("User comment:", comment)

                                    st.divider()

            else:
                st.info("No users match your search.")

    # --------------------------------------------------
    # REPORTS AND EXPORT
    # --------------------------------------------------
    with reports_tab:

        st.subheader("Reports and Data Export")

        st.write("Export the analysis and recommendation records for the selected date range.")

        if not filtered_journals.empty:

            export_df = filtered_journals.copy()

            st.download_button(
                "⬇️ Download Journal Analysis CSV",
                data=export_df.to_csv(index=False).encode("utf-8"),
                file_name="moodmentor_journal_report.csv",
                mime="text/csv"
            )

        else:
            st.info("No journal records available to export.")

        if not filtered_recommendations.empty:

            st.download_button(
                "⬇️ Download Recommendations and Feedback CSV",
                data=filtered_recommendations.to_csv(
                    index=False
                ).encode("utf-8"),
                file_name="moodmentor_recommendations_report.csv",
                mime="text/csv"
            )

        else:
            st.info("No recommendation records available to export.")
