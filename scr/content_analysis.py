from pathlib import Path
import re
from collections import Counter
import pandas as pd


def extract_hashtags(text: object) -> list[str]:
    if not isinstance(text, str):
        return []
    return [h.lower() for h in re.findall(r"#\w+", text)]


def run_content_check(
    posts_csv: str = "posts.csv",
    flagged_csv: str = "flagged_accounts.csv",
) -> None:
    posts = pd.read_csv(posts_csv, dtype={"User ID": "string", "Post ID": "string"})
    flagged = pd.read_csv(flagged_csv, dtype={"user_id": "string"})

    high_med_ids = set(
        flagged.loc[flagged["evidence_strength"].isin(["High", "Medium"]), "user_id"]
    )
    posts["group"] = posts["User ID"].apply(
        lambda u: "High/Medium_Signal" if u in high_med_ids else "Other_Accounts"
    )
    posts["hashtags"] = posts["Text"].apply(extract_hashtags)

    for grp_name, grp in posts.groupby("group"):
        non_empty = grp["Text"].dropna()
        all_tags = [t for tags in grp["hashtags"] for t in tags]
        top_tags = Counter(all_tags).most_common(10)
        print(f"=== {grp_name} (posts={len(grp)}, users={grp['User ID'].nunique()}, non_empty_text={len(non_empty)}) ===")
        print("Top hashtags:", top_tags)

    # Sample texts from High/Medium accounts for manual reliability review
    hm_posts = posts[(posts["group"] == "High/Medium_Signal") & (posts["Text"].notna())].copy()
    print("\n--- Manual verification sample (up to 10 texts from High/Medium accounts) ---")
    for _, row in hm_posts.head(10).iterrows():
        clean_preview = re.sub(r"\s+", " ", str(row["Text"])).strip()
        print(f"[{row['User Name']} | {row['Post Created Time']}] {clean_preview[:130]}")


if __name__ == "__main__":
    if Path("posts.csv").exists() and Path("flagged_accounts.csv").exists():
        run_content_check()