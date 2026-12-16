
import time
import csv

from utils.emotion_model import analyze_emotions
from utils.sentiment import analyze_sentiment
from utils.recommendations import generate_recommendations


# 10 sample journal entries
SAMPLE_ENTRIES = [
    "I feel happy and excited about my achievements.",
    "I am worried about my upcoming examinations.",
    "Today was difficult and I feel very sad.",
    "I feel loved and supported by my family.",
    "I am angry because things did not go as planned.",
    "I was surprised by the unexpected good news.",
    "I feel nervous about my future and career.",
    "I had a wonderful day with my friends.",
    "I feel lonely and need someone to talk to.",
    "I am calm and grateful for everything today."
]

# Generate 500 entries using the sample sentences
entries = [
    SAMPLE_ENTRIES[i % len(SAMPLE_ENTRIES)]
    for i in range(500)
]


def main():

    print("MoodMentor 500-Entry Benchmark")
    print("-" * 40)

    # Model loading is measured separately
    start_load = time.perf_counter()

    # Importing the emotion model above loads it.
    # The first call below also ensures it is ready.
    analyze_emotions("I am feeling happy today.")

    model_ready_time = time.perf_counter() - start_load

    print(f"Model initialization and warm-up: {model_ready_time:.2f} seconds")

    results = []

    # Measure processing time for all 500 entries
    start = time.perf_counter()

    for index, text in enumerate(entries, start=1):

        emotion_scores = analyze_emotions(text)

        sentiment, sentiment_scores = analyze_sentiment(text)

        recommendations = generate_recommendations(emotion_scores)

        results.append({
            "entry_number": index,
            "sentiment": sentiment,
            "recommendation_count": len(recommendations),
            "dominant_emotion": max(
                emotion_scores,
                key=emotion_scores.get
            )
        })

    total_time = time.perf_counter() - start

    average_time = total_time / len(entries)

    # Save benchmark results
    with open(
        "benchmark_500_results.csv",
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=results[0].keys()
        )

        writer.writeheader()
        writer.writerows(results)

    print("\nBenchmark Results")
    print("-" * 40)
    print(f"Total entries processed: {len(entries)}")
    print(f"Processing time: {total_time:.2f} seconds")
    print(f"Average time per entry: {average_time:.4f} seconds")
    print(f"Target: Under 120 seconds")

    if total_time < 120:
        print("Result: TARGET ACHIEVED")
    else:
        print("Result: TARGET NOT ACHIEVED")

    print("\nResults saved to benchmark_500_results.csv")


if __name__ == "__main__":
    main()
