import pandas as pd
import sys
import os

def main():
    if len(sys.argv) != 2:
        print("Usage: python topic_discovery_agent.py <daily_csv_path>")
        sys.exit(1)

    input_csv = sys.argv[1]

    if not os.path.exists(input_csv):
        print(f"[ERROR] File not found: {input_csv}")
        sys.exit(1)

    df = pd.read_csv(input_csv)

    # VERY SIMPLE high-recall heuristic topic extraction
    def infer_topic(text):
        text = text.lower()

        if "cancel" in text:
            return "driver cancelled ride"
        if "surge" in text or "expensive" in text:
            return "surge pricing too high"
        if "payment" in text or "charged" in text:
            return "payment issue"
        if "late" in text or "delay" in text:
            return "ride delayed"
        if "driver" in text and "rude" in text:
            return "driver behavior issue"
        if "app" in text and ("bug" in text or "crash" in text):
            return "app technical issue"

        return "general positive feedback"

    df["inferred_topic"] = df["content"].astype(str).apply(infer_topic)

    output_dir = "output/topic_discovery"
    os.makedirs(output_dir, exist_ok=True)

    output_path = os.path.join(
        output_dir,
        os.path.basename(input_csv)
    )

    df[["reviewId", "inferred_topic", "at"]].to_csv(output_path, index=False)

    print(f"[SUCCESS] Topic discovery completed → {output_path}")

if __name__ == "__main__":
    main()
