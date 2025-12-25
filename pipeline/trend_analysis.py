import pandas as pd
import sys
import os
from datetime import datetime, timedelta

def main():
    if len(sys.argv) != 2:
        print("Usage: python trend_analysis.py <YYYY-MM-DD>")
        sys.exit(1)

    target_date = datetime.strptime(sys.argv[1], "%Y-%m-%d")
    start_date = target_date - timedelta(days=30)

    input_dir = "output/topic_deduplicated"
    output_dir = "output"
    os.makedirs(output_dir, exist_ok=True)

    all_data = []

    for file in os.listdir(input_dir):
        if not file.endswith(".csv"):
            continue

        file_date = datetime.strptime(file.replace(".csv", ""), "%Y-%m-%d")

        if start_date <= file_date <= target_date:
            df = pd.read_csv(os.path.join(input_dir, file))
            df["date"] = file_date.strftime("%Y-%m-%d")
            all_data.append(df)

    if not all_data:
        print("[WARN] No data found for given date range.")
        sys.exit(0)

    combined_df = pd.concat(all_data)

    trend_table = (
        combined_df
        .groupby(["canonical_topic", "date"])
        .size()
        .unstack(fill_value=0)
        .sort_index(axis=1)
    )

    output_path = os.path.join(
        output_dir,
        f"trend_report_{target_date.strftime('%Y-%m-%d')}.csv"
    )

    trend_table.to_csv(output_path)

    print(f"[SUCCESS] Trend report generated → {output_path}")

if __name__ == "__main__":
    main()

