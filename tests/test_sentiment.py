
from utils.sentiment import analyze_sentiment

def test_positive_sentiment():
    sentiment, scores = analyze_sentiment(
        "I am very happy and excited today"
    )

    assert sentiment == "Positive"
    assert scores["compound"] >= 0.05

def test_negative_sentiment():
    sentiment, scores = analyze_sentiment(
        "I feel very sad and disappointed"
    )

    assert sentiment == "Negative"
    assert scores["compound"] <= -0.05

def test_neutral_sentiment():
    sentiment, scores = analyze_sentiment(
        "The book is on the table"
    )

    assert sentiment == "Neutral"
    assert -0.05 < scores["compound"] < 0.05
    