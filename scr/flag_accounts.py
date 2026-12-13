from pathlib import Path
import re
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def normalize_core_text(text: object) -> str:
    if not isinstance(text, str):
        return ""
    t = text.lower()
    t = re.sub(r"https?://\S+", " ", t)
    t = re.sub(r"[^\w\s#]", " ", t, flags=re.UNICODE)
    t = re.sub(r"\s+", " ", t).strip()
    return t


def build_flagged_accounts(csv_path: str = "posts.csv", out_csv: str = "flagged_accounts.csv") -> pd.DataFrame:
    df = pd.read_csv(csv_path, dtype={"User ID": "string", "Post ID": "string"})
    df["created_at"] = pd.to_datetime(df["Post Created Time"], errors="coerce")
    df["text_core"] = df["Text"].apply(normalize_core_text)

    sub = df[df["text_core"].str.len() >= 15].reset_index(drop=True)
    vec = TfidfVectorizer(ngram_range=(1, 2), min_df=2)
    tfidf_mat = vec.fit_transform(sub["text_core"])
    sim_mat = cosine_similarity(tfidf_mat)

    users = sub["User ID"].to_numpy()
    ts_arr = sub["created_at"].to_numpy()

    iu, ju = np.triu_indices(len(sub), k=1)
    diff_user = users[iu] != users[ju]
    iu, ju = iu[diff_user], ju[diff_user]

    pair_sim = sim_mat[iu, ju]
    pair_dt_min = np.abs(ts_arr[iu] - ts_arr[ju]) / np.timedelta64(1, "m")

    m60 = (pair_sim >= 0.85) & (pair_dt_min <= 60)
    m1440 = (pair_sim >= 0.85) & (pair_dt_min <= 1440)
    m_all = pair_sim >= 0.85

    rows = []
    for u, grp in df.groupby("User ID"):
        u_name = grp["User Name"].dropna().iloc[0] if len(grp["User Name"].dropna()) else ""
        p60 = int(np.sum((users[iu[m60]] == u) | (users[ju[m60]] == u)))
        p1440 = int(np.sum((users[iu[m1440]] == u) | (users[ju[m1440]] == u)))
        p_all = int(np.sum((users[iu[m_all]] == u) | (users[ju[m_all]] == u)))

        mask_u_1440 = m1440 & ((users[iu] == u) | (users[ju] == u))
        partners_1440 = set()
        for a, b in zip(users[iu[mask_u_1440]], users[ju[mask_u_1440]]):
            if a == u:
                partners_1440.add(b)
            elif b == u:
                partners_1440.add(a)

        mask_u_all = m_all & ((users[iu] == u) | (users[ju] == u))
        min_dt = float(np.min(pair_dt_min[mask_u_all])) if np.any(mask_u_all) else np.nan

        if p60 >= 5:
            strength = "High"
            rationale = "Repeated near-identical posts within <=60 min across multiple accounts"
        elif p60 >= 1:
            strength = "Medium"
            rationale = "At least one high-similarity cross-account post within <=60 min"
        elif p1440 >= 10:
            strength = "Low"
            rationale = "Frequent high-similarity text matches within 24h without sub-hour bursts"
        else:
            strength = "None"
            rationale = "No strong co-posting signal at sim>=0.85"

        rows.append(
            {
                "user_id": u,
                "user_name": u_name,
                "total_posts": int(len(grp)),
                "sim85_dt60_pairs": p60,
                "sim85_dt1440_pairs": p1440,
                "sim85_all_time_pairs": p_all,
                "partners_dt1440": int(len(partners_1440)),
                "min_dt_min": round(min_dt, 2) if not np.isnan(min_dt) else np.nan,
                "evidence_strength": strength,
                "inauthenticity_supported": "Insufficient_Data",
                "rationale": rationale,
            }
        )

    out_df = pd.DataFrame(rows).sort_values(
        by=["sim85_dt60_pairs", "sim85_dt1440_pairs", "total_posts"],
        ascending=False,
    )
    out_df.to_csv(out_csv, index=False)
    print(f"Saved {out_csv} with {len(out_df)} accounts.")
    print(out_df["evidence_strength"].value_counts().to_string())
    return out_df


if __name__ == "__main__":
    if Path("posts.csv").exists():
        build_flagged_accounts("posts.csv", "flagged_accounts.csv")