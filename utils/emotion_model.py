
import streamlit as st
import torch

from pathlib import Path
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification
)

EMOTION_LABELS = [
    "anger",
    "fear",
    "joy",
    "love",
    "sadness",
    "surprise"
]

MODEL_PATH = (
    Path(__file__).resolve().parent.parent
    / "models"
    / "SixEmotionModel"
)


@st.cache_resource
def load_emotion_model():
    tokenizer = AutoTokenizer.from_pretrained(str(MODEL_PATH))

    model = AutoModelForSequenceClassification.from_pretrained(
        str(MODEL_PATH)
    )

    model.eval()

    return tokenizer, model


emotion_tokenizer, emotion_model = load_emotion_model()


def analyze_emotions(text: str):
    inputs = emotion_tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        padding=True,
        max_length=128
    )

    with torch.no_grad():
        outputs = emotion_model(**inputs)

    probabilities = torch.sigmoid(outputs.logits)[0]

    emotion_scores = {
        emotion: float(score)
        for emotion, score in zip(
            EMOTION_LABELS,
            probabilities
        )
    }

    return emotion_scores
