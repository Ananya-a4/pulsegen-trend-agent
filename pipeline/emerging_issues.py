import pandas as pd
import sys
import os
from datetime import datetime, timedelta

def main():
    if len(sys.argv) != 2:
        print("Usage: python emerging_issues.py <YYYY-MM-DD>")
        sys.exit(1)

    target_date = datetime.strptime(sys.argv[1], "%Y-%m-%d")
    prev_date = target_date - timedelta(days=1)

    trend_file = f"output/trend_report_{target_date.strftime('%Y-%m-%d')}.csv"

    if not os.path.exists(trend_file):
        print(f"[ERROR] Trend report not found: {trend_file}")
        sys.exit(1)

    df = pd.read_csv(trend_file)

    today_col = target_date.strftime("%Y-%m-%d")
    prev_col = prev_date.strftime("%Y-%m-%d")

    if prev_col not in df.columns:
        print("[WARN] Previous day not available in trend report.")
        sys.exit(0)

    df["yesterday_count"] = df[prev_col]
    df["today_count"] = df[today_col]
    df["delta"] = df["today_count"] - df["yesterday_count"]

    emerging = df[df["delta"] > 0][
        ["canonical_topic", "yesterday_count", "today_count", "delta"]
    ].sort_values(by="delta", ascending=False)

    output_path = f"output/emerging_issues_{target_date.strftime('%Y-%m-%d')}.csv"
    emerging.to_csv(output_path, index=False)

    print(f"[SUCCESS] Emerging issues report generated → {output_path}")

if __name__ == "__main__":
    main()
