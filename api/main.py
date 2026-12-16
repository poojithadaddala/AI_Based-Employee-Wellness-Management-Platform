from fastapi import FastAPI, HTTPException
from api.database import get_api_db_connection
from pydantic import BaseModel
from utils.sentiment import (
    preprocess_text,
    analyze_sentiment,
    get_supportive_message
)
from utils.emotion_model import analyze_emotions
from utils.recommendations import generate_recommendations
from datetime import datetime, timedelta, timezone
import jwt
import bcrypt

from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from api.database import get_api_jwt_secret


app = FastAPI(
    title="MoodMentor API",
    description="API for MoodMentor emotion analysis and wellness recommendations",
    version="1.0.0"
)

security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    try:
        payload = jwt.decode(
            credentials.credentials,
            get_api_jwt_secret(),
            algorithms=["HS256"]
        )

        user_id = int(payload["sub"])
        return user_id

    except (jwt.InvalidTokenError, KeyError, ValueError):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

class LoginRequest(BaseModel):
    email: str
    password: str

class AnalyzeRequest(BaseModel):
    user_id: int
    text: str

class RecommendRequest(BaseModel):
    user_id: int
    entry_id: int

@app.get("/")
def home():
    return {
        "message": "Welcome to MoodMentor API!",
        "status": "Running successfully"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
@app.get("/db-check")
def database_check():
    try:
        conn = get_api_db_connection()
        conn.close()

        return {"status": "Database connected successfully"}

    except Exception as e:
        return {
            "status": "Database connection failed",
            "error": str(e)
        }

@app.post("/login")
def login(request: LoginRequest):
    conn = get_api_db_connection()

    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT user_id, password_hash
                FROM users
                WHERE LOWER(email) = LOWER(%s)
                """,
                (request.email.strip(),)
            )
            user = cur.fetchone()
    finally:
        conn.close()

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    stored_hash = user["password_hash"]

    if isinstance(stored_hash, str):
        stored_hash = stored_hash.encode("utf-8")

    if not bcrypt.checkpw(
        request.password.encode("utf-8"),
        stored_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    token = jwt.encode(
        {
            "sub": str(user["user_id"]),
            "exp": datetime.now(timezone.utc) + timedelta(hours=2)
        },
        get_api_jwt_secret(),
        algorithm="HS256"
    )

    return {
        "access_token": token,
        "token_type": "bearer"
    }  
    
@app.post("/analyze")
def analyze_text(
    request: AnalyzeRequest,
    current_user_id: int = Depends(get_current_user)
):

    if request.user_id != current_user_id:
        raise HTTPException(
            status_code=403,
            detail="You cannot access another user's data"
        )

    if not request.text.strip():
        return {"error": "Text cannot be empty"}

    # Preprocess the input text
    processed_text = preprocess_text(request.text)

    # Perform sentiment analysis
    sentiment, scores = analyze_sentiment(request.text)

    # Perform emotion analysis
    emotion_scores = analyze_emotions(request.text)

    # Generate a supportive message
    message = get_supportive_message(sentiment)

    # Save analysis in PostgreSQL
    conn = get_api_db_connection()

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
                    request.user_id,
                    request.text,
                    "API",
                    None,
                    sentiment,
                    scores["pos"],
                    scores["neg"],
                    scores["neu"],
                    scores["compound"],
                    emotion_scores["anger"],
                    emotion_scores["fear"],
                    emotion_scores["joy"],
                    emotion_scores["love"],
                    emotion_scores["sadness"],
                    emotion_scores["surprise"]
                )
            )

            entry_id = cur.fetchone()["entry_id"]

        conn.commit()

    except Exception as e:
        conn.rollback()
        return {"error": f"Could not save analysis: {str(e)}"}

    finally:
        conn.close()

    return {
        "entry_id": entry_id,
        "sentiment": sentiment,
        "sentiment_scores": scores,
        "emotion_scores": emotion_scores,
        "supportive_message": message
    }


@app.post("/recommend")
def recommend(
    request: RecommendRequest,
    current_user_id: int = Depends(get_current_user)
):
    if request.user_id != current_user_id:
        raise HTTPException(
            status_code=403,
            detail="You cannot access another user's data"
        )

    conn = get_api_db_connection()

    try:
        with conn.cursor() as cur:
            # Get emotion scores for this user's analysis
            cur.execute(
                """
                SELECT emotion_anger, emotion_fear, emotion_joy,
                       emotion_love, emotion_sadness, emotion_surprise
                FROM journal_entries
                WHERE entry_id = %s AND user_id = %s;
                """,
                (request.entry_id, request.user_id)
            )

            entry = cur.fetchone()

            if not entry:
                raise HTTPException(
                    status_code=404,
                    detail="Analysis entry not found for this user."
                )

            emotion_scores = {
                "anger": entry["emotion_anger"],
                "fear": entry["emotion_fear"],
                "joy": entry["emotion_joy"],
                "love": entry["emotion_love"],
                "sadness": entry["emotion_sadness"],
                "surprise": entry["emotion_surprise"]
            }

            recommendations = generate_recommendations(emotion_scores)

            saved_recommendations = []

            for item in recommendations:
                cur.execute(
                    """
                    INSERT INTO recommendations
                    (user_id, entry_id, recommendation_text, emotion_label)
                    VALUES (%s, %s, %s, %s)
                    RETURNING recommendation_id;
                    """,
                    (
                        request.user_id,
                        request.entry_id,
                        item["recommendation"],
                        item["emotion"]
                    )
                )

                recommendation_id = cur.fetchone()["recommendation_id"]

                saved_recommendations.append({
                    "recommendation_id": recommendation_id,
                    "emotion": item["emotion"],
                    "score": item["score"],
                    "recommendation": item["recommendation"]
                })

        conn.commit()

        return {
            "entry_id": request.entry_id,
            "recommendations": saved_recommendations
        }

    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()
class HistoryRequest(BaseModel):
    user_id: int  
class FeedbackRequest(BaseModel):
    user_id: int
    recommendation_id: int
    feedback_type: str
    comment: str | None = None

@app.post("/history")
def history(
    request: HistoryRequest,
    current_user_id: int = Depends(get_current_user)
):
    if request.user_id != current_user_id:
        raise HTTPException(
            status_code=403,
            detail="You cannot access another user's data"
        )
    
    conn = get_api_db_connection()

    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    entry_id,
                    original_text,
                    input_type,
                    sentiment,
                    positive_score,
                    negative_score,
                    neutral_score,
                    compound_score,
                    emotion_anger,
                    emotion_fear,
                    emotion_joy,
                    emotion_love,
                    emotion_sadness,
                    emotion_surprise,
                    created_at
                FROM journal_entries
                WHERE user_id = %s
                ORDER BY created_at DESC;
                """,
                (request.user_id,)
            )

            history = cur.fetchall()

        return {
            "user_id": request.user_id,
            "total_entries": len(history),
            "history": history
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        conn.close()
        
@app.post("/feedback")
def submit_feedback(
    request: FeedbackRequest,
    current_user_id: int = Depends(get_current_user)
):
    if request.user_id != current_user_id:
        raise HTTPException(status_code=403, detail="Access denied")

    if request.feedback_type not in ["accepted", "rejected", "commented"]:
        raise HTTPException(status_code=400, detail="Invalid feedback type")

    if request.feedback_type == "commented" and not request.comment:
        raise HTTPException(status_code=400, detail="Comment is required")

    conn = get_api_db_connection()

    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO recommendation_feedback
                (recommendation_id, feedback_type, comment)
                SELECT recommendation_id, %s, %s
                FROM recommendations
                WHERE recommendation_id = %s AND user_id = %s
                RETURNING feedback_id;
                """,
                (
                    request.feedback_type,
                    request.comment,
                    request.recommendation_id,
                    current_user_id
                )
            )

            result = cur.fetchone()

            if not result:
                raise HTTPException(status_code=404, detail="Recommendation not found")

        conn.commit()

        return {
            "message": "Feedback saved successfully",
            "feedback_id": result["feedback_id"]
        }

    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()