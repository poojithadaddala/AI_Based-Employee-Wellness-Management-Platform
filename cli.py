
import argparse
import json


def main():
    parser = argparse.ArgumentParser(
        description="MoodMentor - Emotional Tone Analyzer"
    )

    parser.add_argument(
        "text",
        nargs="?",
        help="Text you want MoodMentor to analyze"
    )

    parser.add_argument(
        "--json",
        action="store_true",
        help="Display results in JSON format"
    )

    args = parser.parse_args()

    text = args.text

    if not text:
        text = input("Enter your reflection: ").strip()

    if not text:
        parser.error("Please provide some text to analyze.")

    # Import only after argument parsing.
    from utils.sentiment import (
        analyze_sentiment,
        get_supportive_message
    )
    from utils.emotion_model import analyze_emotions
    from utils.recommendations import generate_recommendations

    sentiment, sentiment_scores = analyze_sentiment(text)
    emotion_scores = analyze_emotions(text)

    recommendations = generate_recommendations(
        emotion_scores
    )

    supportive_message = get_supportive_message(sentiment)

    results = {
        "sentiment": sentiment,
        "sentiment_scores": sentiment_scores,
        "emotion_scores": emotion_scores,
        "recommendations": recommendations,
        "supportive_message": supportive_message
    }

    if args.json:
        print(json.dumps(results, indent=4))
    else:
        print("\n========== MOODMENTOR RESULTS ==========")
        print(f"\nSentiment: {sentiment}")

        print("\nSentiment Scores:")
        for key, value in sentiment_scores.items():
            print(f"  {key}: {value}")

        print("\nEmotion Scores:")
        for emotion, score in emotion_scores.items():
            print(f"  {emotion}: {score:.4f}")

        print("\nRecommendations:")
        for item in recommendations:
            print(f"  [{item['emotion']}] {item['recommendation']}")

        print("\nSupportive Message:")
        print(f"  {supportive_message}")

        print("\n========================================")


if __name__ == "__main__":
    main()
