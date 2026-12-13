from pathlib import Path
import io
import matplotlib.pyplot as plt
import pandas as pd


def generate_summary_and_charts(
    posts_csv: str = "posts.csv",
    flagged_csv: str = "flagged_accounts.csv",
    fig_dir: str = "report/figures",
) -> None:
    out_dir = Path(fig_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    posts = pd.read_csv(posts_csv, dtype={"User ID": "string", "Post ID": "string"})
    with open(flagged_csv, "r", encoding="utf-8") as f:
        flagged = pd.read_csv(io.StringIO(f.read()), dtype={"user_id": "string"})

    posts["created_at"] = pd.to_datetime(posts["Post Created Time"], errors="coerce")
    posts["total_engagement"] = (
        posts["Comments Count"] + posts["Share Count"] + posts["Reaction Total Count"]
    )

    hm_ids = set(flagged.loc[flagged["evidence_strength"].isin(["High", "Medium"]), "user_id"])
    posts["group"] = posts["User ID"].apply(
        lambda u: "High/Medium Signal (n=12)" if u in hm_ids else "Other Accounts (n=26)"
    )

    shares = pd.DataFrame({
        "Posts Share (%)": posts.groupby("group")["Post ID"].count() / len(posts) * 100,
        "Total Engagement Share (%)": posts.groupby("group")["total_engagement"].sum() / posts["total_engagement"].sum() * 100,
    })

    fig, ax = plt.subplots(figsize=(7, 4))
    shares.T.plot(kind="bar", ax=ax)
    ax.set_title("Share of Dataset Posts vs. Total Engagement by Group")
    ax.set_ylabel("Share (%)")
    ax.set_xticklabels(ax.get_xticklabels(), rotation=0)
    ax.legend(title="Account Group")
    plt.tight_layout()
    plt.savefig(out_dir / "group_shares.png", dpi=150)
    plt.close(fig)

    daily = posts.groupby([posts["created_at"].dt.date, "group"])["Post ID"].count().unstack(fill_value=0)
    fig, ax = plt.subplots(figsize=(8, 4))
    daily.plot(ax=ax)
    ax.set_title("Daily Post Volume Over Time")
    ax.set_xlabel("Date")
    ax.set_ylabel("Number of Posts")
    ax.legend(title="Account Group")
    plt.xticks(rotation=30)
    plt.tight_layout()
    plt.savefig(out_dir / "daily_volume.png", dpi=150)
    plt.close(fig)

    print("Saved charts to:", out_dir.resolve())


if __name__ == "__main__":
    if Path("posts.csv").exists() and Path("flagged_accounts.csv").exists():
        generate_summary_and_charts()