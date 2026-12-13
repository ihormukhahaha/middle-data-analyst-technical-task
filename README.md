# Investigating Coordinated Activity on Social Media

## Setup & Dependencies
Create and activate a virtual environment, then install the required packages:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install pandas numpy scikit-learn matplotlib
```

## Execution Order
Run the scripts from the project root directory:

1. `python scr/audit.py` — initial dataset audit, data quality checks, and account concentration metrics.
2. `python scr/coordination_signals.py` — TF-IDF cosine similarity across accounts, time-window sensitivity, and timestamp-permutation baseline.
3. `python scr/flag_accounts.py` — per-account signal scoring and generation of `flagged_accounts.csv`.
4. `python scr/content_analysis.py` — hashtag/narrative comparison and sample posts for manual reliability review.
5. `python scr/summary_and_charts.py` — engagement/visibility share summary and chart generation in `report/figures/`.

## Deliverables
* `report/report_draft.pdf` — analytical report (up to 3 pages) exported from `report/report_draft.md`.
* `flagged_accounts.csv` — flagged accounts with coordination indicators and evidence strength.
* `scr/` & `notebooks/exploration.ipynb` — analysis scripts and exploratory notebook.