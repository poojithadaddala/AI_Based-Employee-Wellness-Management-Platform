
import streamlit as st
import nltk
import string

from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer


@st.cache_resource
def load_nltk():
    resources = [
        "punkt",
        "punkt_tab",
        "stopwords",
        "wordnet",
        "omw-1.4"
    ]

    for resource in resources:
        try:
            nltk.download(resource, quiet=True)
        except Exception:
            pass


load_nltk()

analyzer = SentimentIntensityAnalyzer()
lemmatizer = WordNetLemmatizer()
stop_words = set(stopwords.words("english"))


def preprocess_text(text: str):
    lower_text = text.lower()
    tokens = word_tokenize(lower_text)

    words = [t for t in tokens if t.isalpha()]
    filtered_words = [
        word for word in words
        if word not in stop_words
    ]

    lemmatized = [
        lemmatizer.lemmatize(word)
        for word in filtered_words
    ]

    return {
        "tokens": tokens,
        "filtered": filtered_words,
        "lemmatized": lemmatized
    }


def analyze_sentiment(text: str):
    scores = analyzer.polarity_scores(text)
    compound = scores["compound"]

    if compound >= 0.05:
        classification = "Positive"
    elif compound <= -0.05:
        classification = "Negative"
    else:
        classification = "Neutral"

    return classification, scores


def get_supportive_message(sentiment: str):
    messages = {
        "Positive": (
            "It's good to notice what feels positive. "
            "Give yourself credit for this moment."
        ),
        "Negative": (
            "It's okay to have difficult moments. "
            "You don't have to solve everything at once."
        ),
        "Neutral": (
            "It's okay if things feel mixed or unclear. "
            "Take your time and be kind to yourself."
        )
    }

    return messages.get(
        sentiment,
        "Take a breath. You can take things one step at a time."
    )
