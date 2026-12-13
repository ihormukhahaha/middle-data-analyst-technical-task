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


def analyze_pairs(
    csv_path: str = "posts.csv",
    sim_thresholds: tuple[float, ...] = (0.75, 0.85, 0.95),
    time_windows_min: tuple[int, ...] = (10, 30, 60, 180, 1440),
    min_chars: int = 15,
) -> pd.DataFrame:
    df = pd.read_csv(csv_path, dtype={"User ID": "string", "Post ID": "string"})
    df["created_at"] = pd.to_datetime(df["Post Created Time"], errors="coerce")
    df["text_core"] = df["Text"].apply(normalize_core_text)

    sub = df[df["text_core"].str.len() >= min_chars].reset_index(drop=True)
    vec = TfidfVectorizer(ngram_range=(1, 2), min_df=2)
    tfidf_mat = vec.fit_transform(sub["text_core"])
    sim_mat = cosine_similarity(tfidf_mat)

    users = sub["User ID"].to_numpy()
    ts_arr = sub["created_at"].to_numpy()

    # Upper triangle pairs between different users
    iu, ju = np.triu_indices(len(sub), k=1)
    diff_user = users[iu] != users[ju]
    iu, ju = iu[diff_user], ju[diff_user]

    pair_sim = sim_mat[iu, ju]
    dt_timedelta = np.abs(ts_arr[iu] - ts_arr[ju])
    pair_dt_min = dt_timedelta / np.timedelta64(1, "m")

    rows = []
    for tau in sim_thresholds:
        mask_sim = pair_sim >= tau
        for win in time_windows_min:
            m = mask_sim & (pair_dt_min <= win)
            involved_users = np.unique(np.concatenate([users[iu[m]], users[ju[m]]]))
            rows.append(
                {
                    "sim_threshold": tau,
                    "window_min": win,
                    "n_pairs": int(np.sum(m)),
                    "n_unique_users": int(len(involved_users)),
                }
            )

    summary = pd.DataFrame(rows)
    print(summary.to_string(index=False))
    return summary


if __name__ == "__main__":
    if Path("posts.csv").exists():
        analyze_pairs("posts.csv")