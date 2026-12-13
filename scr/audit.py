from pathlib import Path
import json
import numpy as np
import pandas as pd


def load_and_audit(csv_path: str = "posts.csv") -> pd.DataFrame:
    df = pd.read_csv(csv_path, dtype={"User ID": "string", "Post ID": "string"})

    df["created_at"] = pd.to_datetime(df["Post Created Time"], errors="coerce")
    df["text_clean"] = df["Text"].fillna("").astype(str)
    df["text_len"] = df["text_clean"].str.len()

    def reaction_diff(row: pd.Series) -> float:
        try:
            d = json.loads(row["Reactions"]) if isinstance(row["Reactions"], str) else {}
            s = sum(v for v in d.values() if isinstance(v, (int, float)))
            return float(row["Reaction Total Count"] - s)
        except Exception:
            return np.nan

    df["reaction_sum_diff"] = df.apply(reaction_diff, axis=1)

    print(f"Rows: {len(df)}, Columns: {df.shape[1]}")
    print(f"Unique User IDs: {df['User ID'].nunique()}, Unique User Names: {df['User Name'].nunique()}")
    print(f"Unique Post IDs: {df['Post ID'].nunique()}, Exact duplicate rows: {df.duplicated().sum()}")
    print(f"Missing Text count: {df['Text'].isna().sum()} ({df['Text'].isna().mean():.2%})")
    print(f"Invalid timestamps: {df['created_at'].isna().sum()}")
    print(f"Time span: {df['created_at'].min()} -> {df['created_at'].max()}")

    counts = df["User ID"].value_counts().to_numpy(dtype=float)
    shares = counts / counts.sum()
    hhi = float(np.sum(shares**2))
    sorted_c = np.sort(counts)
    n = len(sorted_c)
    gini = float((2 * np.sum(np.arange(1, n + 1) * sorted_c) / (n * np.sum(sorted_c))) - (n + 1) / n)

    print(f"Posts per user -> min: {counts.min():.0f}, median: {np.median(counts):.1f}, "
          f"mean: {counts.mean():.2f}, max: {counts.max():.0f}")
    print(f"Account volume concentration -> HHI: {hhi:.4f}, Gini: {gini:.4f}")

    mismatches = df["reaction_sum_diff"].dropna()
    print(f"Reaction sum mismatches: {(mismatches != 0).sum()} / {len(mismatches)}")

    return df


if __name__ == "__main__":
    p = Path("posts.csv")
    if p.exists():
        load_and_audit(str(p))