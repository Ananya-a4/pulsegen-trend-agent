import pandas as pd
import sys
import os
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

SIMILARITY_THRESHOLD = 0.85

def main():
    if len(sys.argv) != 2:
        print("Usage: python topic_deduplication_agent.py <topic_csv_path>")
        sys.exit(1)

    input_csv = sys.argv[1]

    if not os.path.exists(input_csv):
        print(f"[ERROR] File not found: {input_csv}")
        sys.exit(1)

    df = pd.read_csv(input_csv)

    topics = df["inferred_topic"].astype(str).unique().tolist()

    model = SentenceTransformer("all-MiniLM-L6-v2")
    embeddings = model.encode(topics)

    canonical_map = {}
    canonical_topics = []

    for i, topic in enumerate(topics):
        if topic in canonical_map:
            continue

        canonical_map[topic] = topic
        canonical_topics.append(topic)

        for j in range(i + 1, len(topics)):
            similarity = cosine_similarity(
                [embeddings[i]], [embeddings[j]]
            )[0][0]

            if similarity >= SIMILARITY_THRESHOLD:
                canonical_map[topics[j]] = topic

    df["canonical_topic"] = df["inferred_topic"].map(canonical_map)

    output_dir = "output/topic_deduplicated"
    os.makedirs(output_dir, exist_ok=True)

    output_path = os.path.join(
        output_dir,
        os.path.basename(input_csv)
    )

    df[["reviewId", "canonical_topic", "at"]].to_csv(output_path, index=False)

    print(f"[SUCCESS] Topic deduplication completed → {output_path}")

if __name__ == "__main__":
    main()

