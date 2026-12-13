# Investigating Coordinated Activity on Social Media

## 1. Analytical Approach & Data Audit
* **Dataset scope:** 1,132 unique posts across 38 unique User IDs (37 unique User Names) collected between `2026-01-17 09:53:53` and `2026-03-21 06:12:49`.
* **Data integrity:** 0 exact row duplicates, 0 invalid timestamps, and 0 mismatches between `Reaction Total Count` and parsed JSON reaction breakdowns (`1132/1132` consistent).
* **Missingness & ID precision:** 20 posts (1.77%) have empty `Text` fields (excluded from text-similarity pairing to avoid artificial matches). `Post ID` and `User ID` are parsed as strings to avoid 64-bit float precision loss.
* **Activity concentration:** Posts per account range from 1 to 162 (median: 26.5, mean: 29.79), with moderate concentration (HHI = 0.0568, Gini = 0.5346).
* **Limitations:** Closed sample of 38 accounts with no visibility into platform-wide baseline, deleted posts, follower graphs, or account creation metadata.

## 2. Coordination Detection & Validation
* **Indicators:**
  1. *Cross-account text similarity:* TF-IDF cosine similarity (1-2 n-grams) on normalized core post text (at least 15 characters, stripped of URLs, punctuation, and emojis) across distinct `User ID`s, evaluated against threshold `sim >= tau`.
  2. *Temporal proximity:* Absolute time difference between paired posts by different accounts (`dt = |t1 - t2|` in minutes), evaluated against window `dt <= dT`.
  3. *Shared templates / repeated phrasing:* Multiple distinct accounts publishing identical or near-identical core messages across the dataset.
* **Threshold sensitivity results:**
  * At `tau = 0.75`: 17 pairs (6 users) for `dT <= 10m`, 86 pairs (16 users) for `dT <= 60m`, 1,451 pairs (24 users) for `dT <= 1440m`.
  * At `tau = 0.85`: 3 pairs (3 users) for `dT <= 10m`, 19 pairs (12 users) for `dT <= 60m`, 654 pairs (21 users) for `dT <= 1440m`.
  * At `tau = 0.95`: 3 pairs (3 users) for `dT <= 10m`, 15 pairs (8 users) for `dT <= 60m`, 482 pairs (17 users) for `dT <= 1440m`.
* **Permutation baseline & alternative explanations:** Shuffling timestamps across posts (`50` permutations at `tau = 0.85`, `dT <= 60m`) yields a mean of ~75 pairs vs. 19 observed pairs (`0.25x`), indicating that tight sub-hour co-occurrence is limited and that repeated phrasing over longer windows may reflect shared slogans, common news/events, or organic reposting rather than strict minute-level synchronization.
* **Scope of inference:** Co-occurrence of similar text within a short window identifies *coordinated/synchronized posting candidates*, but does **not** by itself prove *inauthenticity* (such as bots or sockpuppets).

## 3. Account Assessment & Strength of Evidence
* **Stronger coordination signals:** Accounts with repeated near-identical core texts and sub-hour co-occurrence (`sim >= 0.85`, `dt <= 60m`), led by `Zahra Kashmir` (`61584868731929`, 12 pairs within 60m; min `dt = 5.12m`) and `loveypenny` (`61584323251412`, 10 pairs within 60m; min `dt = 5.12m`), alongside a second tier of 10 `Medium`-signal accounts with 1-2 sub-hour pairs (`lran`, `Iran Iran`, `Viral Army 01`, `Jet Diva`, `The Human`, `Stoic Habits`, `Saqi Jan 804 Reaction`, `Manzoor Ahmed`, `Aabrar Khan`, `Iran Military`).
* **Weaker signals:** 24-hour (`dt <= 1440m`) or multi-day text matches without tight temporal clustering (2 `Low`-signal accounts) may reflect shared protest/political slogans, common news cycles, or organic sharing.
* **Coordination vs. inauthenticity:** Observed synchrony and template reuse are **coordination indicators**, not proof of **inauthenticity**. Without account creation dates, device/IP signals, network/repost graphs, or external baseline context, the dataset cannot establish whether these accounts are automated/inauthentic or real users amplifying shared messages.

## 4. Content & Narrative Analysis
* **Dominant narratives & consistency:** Recurring messaging centers on protest/human-rights slogans around Iran (e.g., *"People of Iran raise their voices for freedom, justice, and human rights"*, `#IranProtests`, `#FreeIran`, `#WomanLifeFreedom`) alongside military/geopolitical and viral-clip framing.
* **Comparison with broader dataset:** Repeated slogan templates appear across both flagged and non-flagged accounts over multi-day windows, indicating that template reuse overlaps with broader topic themes in the sample.
* **Reliability & manual verification:** TF-IDF similarity captures surface lexical overlap and shared hashtags but can miss semantic equivalence or non-text media. Manual inspection of 10 sample posts confirmed genuine template repetition (e.g., identical protest slogans with minor emoji variations and unrelated viral hashtags) rather than accidental short-text collisions.

## 5. Activity Scale, Observed Visibility & Conclusions
* **Scale & engagement share:** The 12 `High/Medium` signal accounts generate 640 of 1,132 posts (56.5%), 75.1% of total engagement (`6,527,822` of `8,697,833` reactions + comments + shares), and 66.9% of recorded video views (`33,165,740` of `49,548,477`). Median engagement per post is also higher (`419.5` vs. `120.5`).

![Share of Posts vs. Engagement](figures/group_shares.png)

![Daily Post Volume Over Time](figures/daily_volume.png)

* **Observed visibility vs. influence:** High counts and shares within this 38-account sample measure *recorded activity and engagement in the collected dataset*, not causal persuasion, attitude shift, or share of total platform-wide conversation.
* **Summary of findings & uncertainty:** There are clear signs of repeated template/slogan posting and a small number of sub-hour high-similarity pairs (`Zahra Kashmir`, `loveypenny`), but tight sub-hour co-occurrence is limited compared to a timestamp-permutation baseline, and available metadata cannot substantiate **inauthenticity** (alternative explanations include shared political/protest slogans, news cycles, and organic reposting).
* **Prioritised next steps:** (1) Collect account creation dates, network/repost links, and media/URL hashes; (2) expand the sample to a broader platform baseline and compare against external event timelines; (3) audit high-engagement outlier posts manually.