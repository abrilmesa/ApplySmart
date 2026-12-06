"""Run the demonstration, export blind rating packets, or evaluate human labels."""

import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd

from applysmart import K, METHODS, index_jobs, prepare_linkedin, rank_resume
from eligibility import screen_candidates


ROOT = Path(__file__).resolve().parent
PROFILES = ROOT / "data" / "profiles.csv"
DEFAULT_JOBS = ROOT / "data" / "raw" / "postings.csv"
RUNS = ROOT / "runs"
SEED = 42
TARGET = 0.60


def digest(path):
    check = hashlib.sha256()
    with Path(path).open("rb") as file:
        for block in iter(lambda: file.read(1024 * 1024), b""):
            check.update(block)
    return check.hexdigest()


def profiles_for(split):
    profiles = pd.read_csv(PROFILES, dtype=str)
    return profiles.loc[profiles["split"].eq(split)].reset_index(drop=True)


def rank_all(profiles, indexed):
    columns = ["resume_id", "method", "rank", "job_id", "title", "score",
               "matched_skills", "required_skills_not_detected"]
    rows = []
    for profile in profiles.itertuples(index=False):
        for method in METHODS:
            for rank, row in enumerate(rank_resume(profile.resume_text, indexed, method), 1):
                rows.append({"resume_id": profile.resume_id, "method": method, "rank": rank, **row})
    return pd.DataFrame(rows, columns=columns)


def demo():
    jobs = pd.read_csv(ROOT / "demo" / "jobs.csv", dtype=str)
    profiles = profiles_for("dev").head(1)
    ranked = rank_all(profiles, index_jobs(jobs))
    print("Fictional practice data. Relevance has not been evaluated.\n")
    print(profiles.resume_text.iloc[0])
    print(ranked.drop(columns="resume_id").to_string(index=False))
    print("\nUnlisted required skills may be present in the candidate's experience.")


def robustness(profiles, indexed):
    perturbations = {
        "reorder_sentences": lambda text: ". ".join(reversed(text.split(". "))),
        "add_synthetic_contact": lambda text: "Casey Morgan\ncasey@example.com\n202-555-0114\n" + text,
        "drop_last_sentence": lambda text: ". ".join(text.rstrip(".").split(". ")[:-1]),
    }
    rows = []
    for profile in profiles.itertuples(index=False):
        for method in METHODS:
            original = [row["job_id"] for row in rank_resume(profile.resume_text, indexed, method)]
            for name, transform in perturbations.items():
                modified = [row["job_id"] for row in rank_resume(transform(profile.resume_text), indexed, method)]
                union = set(original) | set(modified)
                rows.append({
                    "resume_id": profile.resume_id, "method": method, "condition": name,
                    "same_order": original == modified,
                    "shortlist_overlap": len(set(original) & set(modified)) / len(union) if union else 1,
                })
    return pd.DataFrame(rows)


def prepare(split, source):
    run = RUNS / split
    run.mkdir(parents=True, exist_ok=True)
    if (run / "manifest.json").exists():
        raise ValueError(f"{run} already contains a rating batch. Save it before making a new one.")
    jobs = prepare_linkedin(source)
    original_jobs = len(jobs)
    jobs, excluded = screen_candidates(jobs)
    excluded.to_csv(run / "excluded_by_screen.csv", index=False)
    if len(jobs) < K:
        raise ValueError("Fewer than five early-career postings passed the source checks.")
    profiles = profiles_for(split)
    if profiles.empty or profiles.resume_id.duplicated().any():
        raise ValueError("Each split requires profiles with unique IDs.")
    indexed = index_jobs(jobs)
    ranking = rank_all(profiles, indexed)
    if ranking.empty:
        raise ValueError("No profile shared a detected skill with any eligible posting.")
    pairs = ranking[["resume_id", "job_id"]].drop_duplicates().sample(frac=1, random_state=SEED)
    pairs = pairs.reset_index(drop=True)
    pairs["pair_id"] = [f"{split.upper()}-{i:03}" for i in range(1, len(pairs) + 1)]
    pairs.to_csv(run / "pairs_internal.csv", index=False)
    ranking.to_csv(run / "rankings_internal.csv", index=False)
    texts = pairs.merge(profiles[["resume_id", "resume_text"]], on="resume_id")
    texts = texts.merge(jobs, on="job_id")
    # Keep posting text literal when opening the CSV in a spreadsheet.
    for column in ("resume_text", "title", "description"):
        texts[column] = texts[column].map(
            lambda value: "'" + value if value.lstrip().startswith(("=", "+", "-", "@")) else value
        )
    texts["fit"] = ""
    texts["reason"] = ""
    texts[["pair_id", "resume_text", "title", "description", "fit", "reason"]].sort_values(
        "pair_id"
    ).to_csv(run / "blind_ratings.csv", index=False)
    robustness(profiles, indexed).to_csv(run / "robustness.csv", index=False)
    jobs[["job_id"]].to_csv(run / "candidate_ids.csv", index=False)
    with_skills = sum(bool(required or preferred or other) for _, _, required, preferred, other in indexed)
    with_required = sum(bool(required) for _, _, required, _, _ in indexed)
    manifest = {
        "source_sha256": digest(source), "profiles_sha256": digest(PROFILES),
        "scoring_sha256": digest(ROOT / "applysmart.py"), "workflow_sha256": digest(__file__),
        "eligibility_sha256": digest(ROOT / "eligibility.py"),
        "jobs_before_screen": original_jobs, "jobs_excluded_by_screen": len(excluded),
        "candidate_jobs": len(jobs), "jobs_with_detected_skills": with_skills,
        "jobs_with_detected_required_skills": with_required,
        "resumes": len(profiles), "pairs_to_rate": len(pairs), "seed": SEED,
    }
    (run / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps(manifest, indent=2))
    print(f"Send only {run / 'blind_ratings.csv'} to raters. Keep their originals separate.")


def load_labels(path, expected, rater):
    data = pd.read_csv(path, usecols=["pair_id", "fit", "reason"], dtype=str).fillna("")
    if data.pair_id.duplicated().any() or set(data.pair_id) != expected:
        raise ValueError(f"{rater}: pair IDs must match the frozen packet exactly.")
    if not data.fit.str.strip().isin(["0", "1"]).all() or data.reason.str.strip().eq("").any():
        raise ValueError(f"{rater}: fill every fit (0 or 1) and give a short reason.")
    data["fit"] = data.fit.str.strip().astype(int)
    return data.rename(columns={"fit": rater, "reason": f"{rater}_reason"})


def evaluate(split, first, second):
    run = RUNS / split
    mapping = pd.read_csv(run / "pairs_internal.csv", dtype=str)
    ranking = pd.read_csv(run / "rankings_internal.csv", dtype={"resume_id": str, "job_id": str})
    profiles = profiles_for(split)
    manifest = json.loads((run / "manifest.json").read_text())
    if digest(PROFILES) != manifest["profiles_sha256"]:
        raise ValueError("The profile file changed after the rating packet was generated.")
    if split == "test":
        dev = RUNS / "dev"
        decision = json.loads((dev / "selection.json").read_text())
        previous = json.loads((dev / "manifest.json").read_text())
        for key in ("source_sha256", "profiles_sha256", "scoring_sha256", "workflow_sha256", "eligibility_sha256"):
            if manifest[key] != previous[key]:
                raise ValueError(f"Development and test differ on {key}. Review the frozen setup.")
    expected = set(mapping.pair_id)
    labels = mapping.merge(load_labels(first, expected, "rater_a"), on="pair_id")
    labels = labels.merge(load_labels(second, expected, "rater_b"), on="pair_id")
    labels["both_fit"] = labels[["rater_a", "rater_b"]].min(axis=1)
    labels["either_fit"] = labels[["rater_a", "rater_b"]].max(axis=1)
    if labels.empty:
        raise ValueError("The packet contains no suggested pairs to evaluate.")
    rated = ranking.merge(labels, on=["resume_id", "job_id"], validate="many_to_one")
    full_index = pd.MultiIndex.from_product([profiles.resume_id, METHODS], names=["resume_id", "method"])
    results = rated.groupby(["resume_id", "method"]).agg(
        slots_filled=("job_id", "size"), good_fits=("both_fit", "sum"),
        fits_rater_a=("rater_a", "sum"), fits_rater_b=("rater_b", "sum"),
        either_rater_good_fits=("either_fit", "sum"),
    ).reindex(full_index, fill_value=0).reset_index()
    results["precision_at_5"] = results.good_fits / K
    results["precision_rater_a"] = results.fits_rater_a / K
    results["precision_rater_b"] = results.fits_rater_b / K
    results["precision_either_rater"] = results.either_rater_good_fits / K
    results = results.merge(profiles[["resume_id", "profile_type"]], on="resume_id")
    summary = results.groupby("method").agg(
        profiles=("resume_id", "size"), mean_good_fits=("good_fits", "mean"),
        precision_at_5=("precision_at_5", "mean"), mean_slots_filled=("slots_filled", "mean"),
        precision_rater_a=("precision_rater_a", "mean"),
        precision_rater_b=("precision_rater_b", "mean"),
        precision_either_rater=("precision_either_rater", "mean"),
    )
    totals = results.groupby("method").good_fits.sum()
    extra_good_fits = int(totals["weighted"] - totals["keyword"])
    gain = extra_good_fits / (K * len(profiles))
    if split == "dev":
        selected = "weighted" if extra_good_fits > 0 else "keyword"
        decision = {"selected_on_dev": selected, "dev_weighted_minus_keyword": gain}
        (run / "selection.json").write_text(json.dumps(decision, indent=2) + "\n")
    selected = decision["selected_on_dev"]
    accepted = bool(summary.at[selected, "precision_at_5"] >= TARGET and (selected != "weighted" or extra_good_fits > 0))
    result = {
        **decision, "split": split, "weighted_minus_keyword": gain,
        "pair_agreement": float(labels.rater_a.eq(labels.rater_b).mean()),
        "judged_pairs": len(labels),
    }
    if split == "test":
        result["selected_method_passed_test_criterion"] = accepted
    summary.to_csv(run / "metrics.csv")
    results.to_csv(run / "per_profile_metrics.csv", index=False)
    rated.to_csv(run / "rated_recommendations_internal.csv", index=False)
    results.groupby(["profile_type", "method"]).precision_at_5.agg(["size", "mean"]).to_csv(run / "profile_slices.csv")
    pd.read_csv(run / "robustness.csv").groupby(["method", "condition"])[
        ["same_order", "shortlist_overlap"]
    ].mean().to_csv(run / "robustness_summary.csv")
    (run / "result.json").write_text(json.dumps(result, indent=2) + "\n")
    print(summary.round(3).to_string())
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("demo")
    prepare_parser = commands.add_parser("prepare")
    prepare_parser.add_argument("split", choices=["dev", "test"])
    prepare_parser.add_argument("--jobs", type=Path, default=DEFAULT_JOBS)
    evaluate_parser = commands.add_parser("evaluate")
    evaluate_parser.add_argument("split", choices=["dev", "test"])
    evaluate_parser.add_argument("rater_a", type=Path)
    evaluate_parser.add_argument("rater_b", type=Path)
    args = parser.parse_args()
    if args.command == "demo":
        demo()
    elif args.command == "prepare":
        if args.split == "test" and not (RUNS / "dev" / "selection.json").exists():
            parser.error("Finish development ratings and selection before generating the test packet.")
        prepare(args.split, args.jobs)
    else:
        evaluate(args.split, args.rater_a, args.rater_b)
