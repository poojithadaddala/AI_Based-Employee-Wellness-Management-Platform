
from utils.recommendations import generate_recommendations


def test_single_emotion_recommendation():
    scores = {
        "joy": 0.85,
        "sadness": 0.10,
        "anger": 0.05
    }

    result = generate_recommendations(scores)

    assert len(result) == 1
    assert result[0]["emotion"] == "joy"
    assert result[0]["score"] == 0.85


def test_multiple_emotion_recommendations():
    scores = {
        "joy": 0.80,
        "sadness": 0.75,
        "anger": 0.20
    }

    result = generate_recommendations(scores)

    emotions = [item["emotion"] for item in result]

    assert "joy" in emotions
    assert "sadness" in emotions
    assert "anger" not in emotions


def test_general_recommendation_when_no_emotion_passes_threshold():
    scores = {
        "joy": 0.20,
        "sadness": 0.30,
        "anger": 0.10
    }

    result = generate_recommendations(scores)

    assert len(result) == 1
    assert result[0]["emotion"] == "general"
