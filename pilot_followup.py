"""Carry forward initial panel judgments and rate only newly surfaced pilot pairs."""

import argparse

import pandas as pd

from run import ROOT, RUNS, evaluate, load_labels


def pilot_packets():
    before = pd.read_csv(ROOT / "pilot_v1" / "pairs_internal.csv", dtype=str)
    approach = RUNS / "dev"
    after = pd.read_csv(approach / "pairs_internal.csv", dtype=str)
    matches = after.merge(before.rename(columns={"pair_id": "original_pair_id"}),
                          on=["resume_id", "job_id"], how="left", validate="one_to_one")
    unchanged = matches.dropna(subset="original_pair_id")
    new_ids = set(matches.loc[matches.original_pair_id.isna(), "pair_id"])
    return before, after, unchanged, new_ids


def export():
    before, after, unchanged, new_ids = pilot_packets()
    source = RUNS / "dev" / "blind_ratings.csv"
    packet = pd.read_csv(source, dtype=str).fillna("")
    packet.loc[packet.pair_id.isin(new_ids)].to_csv(RUNS / "dev" / "blind_followup.csv", index=False)
    print(f"{len(unchanged)} ratings carried forward. Rate {len(new_ids)} new pairs per person.")


def score(first, second):
    before, after, unchanged, new_ids = pilot_packets()
    paths = []
    for name, response in (("1", first), ("2", second)):
        original = ROOT / "pilot_v1" / f"ratings_{name}.csv"
        old = load_labels(original, set(before.pair_id), "fit")
        old = old.rename(columns={"pair_id": "original_pair_id", "fit_reason": "reason"})
        carried = unchanged.merge(old, on="original_pair_id")[["pair_id", "fit", "reason"]]
        new = load_labels(response, new_ids, "fit").rename(columns={"fit_reason": "reason"})
        full = pd.concat([carried, new], ignore_index=True).sort_values("pair_id")
        assert set(full.pair_id) == set(after.pair_id)
        path = RUNS / "dev" / f"combined_ratings_{name}.csv"
        full.to_csv(path, index=False)
        paths.append(path)
    evaluate("dev", *paths)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ratings", nargs="*", help="Two follow-up rating files in original rater order")
    args = parser.parse_args()
    if not args.ratings:
        export()
    elif len(args.ratings) == 2:
        score(*args.ratings)
    else:
        parser.error("Use zero files to export or two files to score.")
