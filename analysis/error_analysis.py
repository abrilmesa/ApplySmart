"""Describe the frozen held-out results from the archived rankings and human ratings.

Reads only files already in the repository (evidence/test and ratings). It does not
rerun or change either scoring rule, so it adds no new evaluation.

    python analysis/error_analysis.py
"""

import json
import re
from math import comb
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent
K = 5

# Years or months of experience written in a rater's reason, e.g. "five years", "3+ years",
# "the required year", "24 months". Used only to tag agreed rejections for review.
NUMBER = r"(?:\d+|a|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)"
WORDS = dict(zip("a one two three four five six seven eight nine ten eleven twelve".split(),
                 [1, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]))
YEARS = re.compile(rf"\b(?P<n>{NUMBER})\s*(?:\+|or more)?\s*(?:(?:-|–|to)\s*{NUMBER}\s*)?\+?\s*years?\b"
                   r"|\b(?:the required|no) (?P<one>year)\b|\b(?P<months>\d+)[- ]months?\b", re.I)


def years_cited(text):
    """Return the smallest experience requirement (in years) a reason mentions, or None."""
    values = []
    for match in YEARS.finditer(text):
        if match["n"]:
            word = match["n"].lower()
            values.append(int(word) if word.isdigit() else WORDS[word])
        elif match["one"]:
            values.append(1)
        elif int(match["months"]) >= 12:  # ignore short durations such as a four-month internship
            values.append(int(match["months"]) / 12)
    return min(values) if values else None


def main():
    ranking = pd.read_csv(ROOT / "evidence/test/rankings_internal.csv", dtype=str)
    pairs = pd.read_csv(ROOT / "evidence/test/pairs_internal.csv", dtype=str)
    rater_a = pd.read_csv(ROOT / "ratings/test_1.csv", dtype=str)
    rater_b = pd.read_csv(ROOT / "ratings/test_2.csv", dtype=str)
    labels = pairs.merge(rater_a, on="pair_id").merge(rater_b, on="pair_id", suffixes=("_a", "_b"))
    labels["a"] = labels.fit_a.astype(int)
    labels["b"] = labels.fit_b.astype(int)
    labels["agreed_fit"] = labels.a & labels.b
    rated = ranking.merge(labels, on=["resume_id", "job_id"], validate="many_to_one")
    rated["rank"] = rated["rank"].astype(int)

    # 1. Paired comparison by profile and a sign test on the profiles that differ.
    per_profile = rated.pivot_table(index="resume_id", columns="method", values="agreed_fit", aggfunc="sum")
    diff = per_profile.weighted - per_profile.keyword
    wins, losses, ties = int((diff > 0).sum()), int((diff < 0).sum()), int((diff == 0).sum())
    n = wins + losses
    one_sided = sum(comb(n, k) for k in range(max(wins, losses), n + 1)) / 2 ** n

    # 2. Agreement beyond chance (Cohen's kappa) and agreement on positives.
    both = int((labels.a & labels.b).sum())
    neither = int(((1 - labels.a) & (1 - labels.b)).sum())
    a_only = int((labels.a & (1 - labels.b)).sum())
    b_only = int(((1 - labels.a) & labels.b).sum())
    total = len(labels)
    observed = (both + neither) / total
    pa, pb = labels.a.mean(), labels.b.mean()
    expected = pa * pb + (1 - pa) * (1 - pb)

    # 3. Best possible Precision@5 if the agreed fits among all surfaced pairs were ranked first.
    fits_available = labels.groupby("resume_id").agreed_fit.sum()

    # 4. Where the agreed fits sit, and which postings fill the weighted lists.
    weighted = rated[rated.method == "weighted"]
    keyword = rated[rated.method == "keyword"]
    top_postings = weighted.job_id.value_counts().head(3)
    posting_fits = labels.groupby("job_id").agreed_fit.sum()

    # 5. Experience requirements cited in agreed rejections.
    rejections = labels[(labels.a == 0) & (labels.b == 0)].copy()
    rejections["years_cited"] = [
        years_cited(f"{x} {y}") for x, y in zip(rejections.reason_a, rejections.reason_b)
    ]
    cited = rejections.dropna(subset=["years_cited"])
    cited[["pair_id", "resume_id", "job_id", "years_cited", "reason_a", "reason_b"]].sort_values(
        "pair_id").to_csv(OUT / "experience_rejections.csv", index=False)

    summary = {
        "profiles": int(len(per_profile)),
        "weighted_better_tied_worse": [wins, ties, losses],
        "sign_test_two_sided_p": round(min(1.0, 2 * one_sided), 3),
        "rater_table": {"both_fit": both, "neither_fit": neither, "rater_a_only": a_only, "rater_b_only": b_only},
        "raw_agreement": round(observed, 3),
        "cohens_kappa": round((observed - expected) / (1 - expected), 2),
        "pairs_either_called_fit": both + a_only + b_only,
        "agreed_fits_among_surfaced_pairs": int(labels.agreed_fit.sum()),
        "profiles_with_no_agreed_fit_surfaced": int((fits_available == 0).sum()),
        "best_possible_precision_at_5_on_surfaced_pairs": float(fits_available.clip(upper=K).sum() / (K * len(per_profile))),
        "weighted_rank1_agreed_fits": int(weighted[weighted["rank"] == 1].agreed_fit.sum()),
        "keyword_rank1_agreed_fits": int(keyword[keyword["rank"] == 1].agreed_fit.sum()),
        "weighted_agreed_fit_ranks": sorted(weighted.loc[weighted.agreed_fit == 1, "rank"].tolist()),
        "weighted_top3_postings": {
            job: {"weighted_slots": int(count),
                  "rank1_profiles": int(((weighted.job_id == job) & (weighted["rank"] == 1)).sum()),
                  "agreed_fits": int(posting_fits[job])}
            for job, count in top_postings.items()
        },
        "agreed_rejections": int(len(rejections)),
        "rejections_citing_experience": int(len(cited)),
        "rejections_citing_3plus_years": int((cited.years_cited >= 3).sum()),
        "rejections_citing_under_3_years": int((cited.years_cited < 3).sum()),
    }
    (OUT / "error_analysis.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
