
import streamlit as st
import psycopg
from psycopg.rows import dict_row
import bcrypt


def get_db_connection():
    """Connect to PostgreSQL using Streamlit secrets."""
    try:
        conn = psycopg.connect(
            host=st.secrets["postgres"]["host"],
            port=st.secrets["postgres"]["port"],
            dbname=st.secrets["postgres"]["dbname"],
            user=st.secrets["postgres"]["user"],
            password=st.secrets["postgres"]["password"],
            row_factory=dict_row
        )
        return conn
    except Exception as e:
        st.error(f"Database connection error: {e}")
        return None


def hash_password(password: str) -> str:
    return bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")


def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(
        password.encode("utf-8"),
        hashed.encode("utf-8")
    )


def register_user(full_name: str, email: str, password: str):
    email = email.strip().lower()
    conn = get_db_connection()

    if conn is None:
        return False, "Database unavailable."

    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT user_id FROM users WHERE email = %s;",
                (email,)
            )

            if cur.fetchone():
                return False, "Email already registered."

            password_hash = hash_password(password)

            cur.execute(
                """
                INSERT INTO users (full_name, email, password_hash)
                VALUES (%s, %s, %s);
                """,
                (full_name, email, password_hash)
            )

        conn.commit()
        return True, "Account created successfully."

    except Exception as e:
        conn.rollback()
        return False, str(e)

    finally:
        conn.close()


def authenticate_user(email: str, password: str):
    email = email.strip().lower()
    conn = get_db_connection()

    if conn is None:
        return None, "Database unavailable."

    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT user_id, full_name, email, password_hash, role
            FROM users
            WHERE email = %s
                """,
                (email,)
            )
            user = cur.fetchone()

        if user and verify_password(password, user["password_hash"]):
            return user, "Success"

        return None, "Invalid email or password."

    except Exception as e:
        return None, str(e)

    finally:
        conn.close()

def save_analysis(
    user_id,
    text,
    input_type,
    row_num,
    sentiment,
    scores,
    emotion_scores=None
):
    conn = get_db_connection()

    if conn is None:
        return None

    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO journal_entries (
                    user_id, original_text, input_type, row_number,
                    sentiment, positive_score, negative_score,
                    neutral_score, compound_score,
                    emotion_anger, emotion_fear, emotion_joy,
                    emotion_love, emotion_sadness, emotion_surprise
                )
                VALUES (
                    %s, %s, %s, %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s, %s
                )
                RETURNING entry_id;
                """,
                (
                    user_id, text, input_type, row_num, sentiment,
                    scores["pos"], scores["neg"],
                    scores["neu"], scores["compound"],
                    (emotion_scores or {}).get("anger"),
                    (emotion_scores or {}).get("fear"),
                    (emotion_scores or {}).get("joy"),
                    (emotion_scores or {}).get("love"),
                    (emotion_scores or {}).get("sadness"),
                    (emotion_scores or {}).get("surprise")
                )
            )

            entry_id = cur.fetchone()["entry_id"]

        conn.commit()
        return entry_id

    except Exception as e:
        conn.rollback()
        st.error(f"Error saving analysis: {e}")
        return None

    finally:
        conn.close()


def fetch_user_history(user_id):
    conn = get_db_connection()

    if conn is None:
        return []

    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    entry_id, original_text, input_type, row_number,
                    sentiment, positive_score, negative_score,
                    neutral_score, compound_score, created_at,
                    emotion_anger, emotion_fear, emotion_joy,
                    emotion_love, emotion_sadness, emotion_surprise
                FROM journal_entries
                WHERE user_id = %s
                ORDER BY created_at DESC;
                """,
                (user_id,)
            )
            return cur.fetchall()

    except Exception as e:
        st.error(f"Error fetching history: {e}")
        return []

    finally:
        conn.close()

def save_recommendations(user_id, entry_id, recommendations):
    """Save generated recommendations for a journal analysis."""

    if entry_id is None:
        return []

    conn = get_db_connection()

    if conn is None:
        return []

    saved_ids = []

    try:
        with conn.cursor() as cur:
            for item in recommendations:
                cur.execute(
                    """
                    INSERT INTO recommendations (
                        user_id,
                        entry_id,
                        recommendation_text,
                        emotion_label
                    )
                    VALUES (%s, %s, %s, %s)
                    RETURNING recommendation_id;
                    """,
                    (
                        user_id,
                        entry_id,
                        item["recommendation"],
                        item["emotion"]
                    )
                )

                result = cur.fetchone()
                saved_ids.append(result["recommendation_id"])

        conn.commit()
        return saved_ids

    except Exception as e:
        conn.rollback()
        st.error(f"Error saving recommendations: {e}")
        return []

    finally:
        conn.close()


def fetch_recommendations(user_id, entry_id=None):
    """Retrieve recommendations belonging to a user."""

    conn = get_db_connection()

    if conn is None:
        return []

    try:
        with conn.cursor() as cur:
            if entry_id is not None:
                cur.execute(
                    """
                    SELECT *
                    FROM recommendations
                    WHERE user_id = %s AND entry_id = %s
                    ORDER BY created_at DESC;
                    """,
                    (user_id, entry_id)
                )
            else:
                cur.execute(
                    """
                    SELECT *
                    FROM recommendations
                    WHERE user_id = %s
                    ORDER BY created_at DESC;
                    """,
                    (user_id,)
                )

            return cur.fetchall()

    except Exception as e:
        st.error(f"Error fetching recommendations: {e}")
        return []

    finally:
        conn.close()


def save_recommendation_feedback(
    user_id,
    recommendation_id,
    feedback_type,
    comment=None
):
    """Save accept, reject or comment feedback for a user's recommendation."""

    if feedback_type not in ("accepted", "rejected", "commented"):
        return False

    if feedback_type == "commented":
        if not comment or not comment.strip():
            return False

    conn = get_db_connection()

    if conn is None:
        return False

    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO recommendation_feedback (
                    recommendation_id,
                    feedback_type,
                    comment
                )
                SELECT recommendation_id, %s, %s
                FROM recommendations
                WHERE recommendation_id = %s
                  AND user_id = %s
                RETURNING feedback_id;
                """,
                (
                    feedback_type,
                    comment.strip() if comment else None,
                    recommendation_id,
                    user_id
                )
            )

            result = cur.fetchone()

            if result is None:
                conn.rollback()
                return False

        conn.commit()
        return True

    except Exception as e:
        conn.rollback()
        st.error(f"Error saving recommendation feedback: {e}")
        return False

    finally:
        conn.close()
