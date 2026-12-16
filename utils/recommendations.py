
# Curated wellness recommendations for MoodMentor

EMOTION_RECOMMENDATIONS = {
    "anger": [
        "Take a short break and give yourself time to process your feelings.",
        "Try slow breathing for a few minutes to help yourself feel calmer.",
        "Consider writing down what upset you and what you need right now."
    ],

    "fear": [
        "Try the 5-4-3-2-1 grounding exercise to reconnect with your surroundings.",
        "Take slow, comfortable breaths and focus on the present moment.",
        "Consider talking to someone you trust about what is worrying you."
    ],

    "joy": [
        "Take a moment to appreciate what made you feel happy today.",
        "Consider writing down a positive moment you would like to remember.",
        "Continue making time for activities that bring you happiness."
    ],

    "love": [
        "Consider expressing appreciation to someone who matters to you.",
        "Make some time to connect with people who make you feel supported.",
        "Write down what you value most about your meaningful relationships."
    ],

    "sadness": [
        "Be gentle with yourself and consider taking a small self-care break.",
        "Try writing down your thoughts without judging yourself.",
        "Consider reaching out to someone you feel comfortable talking to."
    ],

    "surprise": [
        "Give yourself some time to process what happened.",
        "Write down what surprised you and how you feel about it.",
        "Take a moment to reflect before deciding what to do next."
    ]
}


def generate_recommendations(emotion_scores, threshold=0.50):
    """
    Generate curated recommendations from predicted emotion scores.

    Multiple emotions can receive recommendations because
    the model performs multi-label emotion prediction.
    """

    recommendations = []

    for emotion, score in emotion_scores.items():

        if (
            emotion in EMOTION_RECOMMENDATIONS
            and score is not None
            and float(score) >= threshold
        ):

            recommendations.append({
                "emotion": emotion,
                "score": float(score),
                "recommendation": EMOTION_RECOMMENDATIONS[emotion][0]
            })

    # If no emotion crosses the threshold, provide a general suggestion.
    if not recommendations:
        recommendations.append({
            "emotion": "general",
            "score": None,
            "recommendation": (
                "Take a moment to check in with yourself. "
                "You could write down how you are feeling or "
                "choose an activity that helps you feel comfortable."
            )
        })

    return recommendations

