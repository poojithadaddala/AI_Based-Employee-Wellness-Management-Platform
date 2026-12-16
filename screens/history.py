
import streamlit as st
import pandas as pd

from utils.database import fetch_user_history


def show_history():

    if not st.session_state.authenticated:
        st.warning("Please sign in to view your history.")
        st.stop()

    # Page heading
    st.title("My Analysis History")
    st.caption(
        "A personal space to revisit your thoughts and understand your journey."
    )

    history = fetch_user_history(
        st.session_state.user_info['user_id']
    )

    if not history:
        st.info(
            "No analyses recorded yet. Start by analyzing a thought or document!"
        )

        if st.button("Start Your First Analysis", type="primary"):
            st.session_state.current_page = "Analyze Text"
            st.rerun()

    else:
        df_history = pd.DataFrame(history)

        # Summary statistics
        total = len(df_history)
        positive = (df_history["sentiment"] == "Positive").sum()
        neutral = (df_history["sentiment"] == "Neutral").sum()
        negative = (df_history["sentiment"] == "Negative").sum()

        st.subheader("Your Activity Overview")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Analyses", total)
        col2.metric("Positive", int(positive))
        col3.metric("Neutral", int(neutral))
        col4.metric("Negative", int(negative))

        st.divider()

        # Search and filter
        st.subheader("Your Previous Entries")

        filter_col, search_col = st.columns([1, 2])

        with filter_col:
            selected_sentiment = st.selectbox(
                "Filter by Sentiment",
                ["All", "Positive", "Neutral", "Negative"]
            )

        with search_col:
            search_text = st.text_input(
                "Search your entries",
                placeholder="Search for a word or phrase..."
            )

        filtered_df = df_history.copy()

        if selected_sentiment != "All":
            filtered_df = filtered_df[
                filtered_df["sentiment"] == selected_sentiment
            ]

        if search_text.strip():
            filtered_df = filtered_df[
                filtered_df["original_text"].str.contains(
                    search_text,
                    case=False,
                    na=False
                )
            ]

        # Prepare display table
        display_columns = [
            "created_at",
            "input_type",
            "row_number",
            "sentiment",
            "compound_score",
            "positive_score",
            "neutral_score",
            "negative_score",
            "original_text"
        ]

        df_display = filtered_df[display_columns].copy()

        df_display.columns = [
            "Timestamp",
            "Input Type",
            "CSV Row",
            "Sentiment",
            "Compound",
            "Positive",
            "Neutral",
            "Negative",
            "Text"
        ]

        st.caption(
            f"Showing {len(df_display)} of {total} recorded analyses."
        )

        if df_display.empty:
            st.info("No entries match your search or selected filter.")

        else:
            st.dataframe(
                df_display,
                use_container_width=True,
                hide_index=True
            )

        # Download complete history
        st.divider()

        csv_data = df_history[display_columns].to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="⬇️ Download Complete History as CSV",
            data=csv_data,
            file_name=(
                f"moodmentor_history_user_"
                f"{st.session_state.user_info['user_id']}.csv"
            ),
            mime="text/csv",
            type="primary"
        )
