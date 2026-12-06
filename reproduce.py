"""Rebuild all reported metrics from the pinned source and original human ratings."""

import argparse
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parent
CORE_RESULTS = ("manifest.json", "metrics.csv", "result.json", "pairs_internal.csv",
                "per_profile_metrics.csv", "robustness_summary.csv", "rankings_internal.csv")
FINAL_RESULTS = (*CORE_RESULTS, "profile_slices.csv", "candidate_ids.csv", "excluded_by_screen.csv")


def run(folder, script, *args):
    subprocess.run([sys.executable, script, *map(str, args)], cwd=folder, check=True)


def verify(actual, expected, files):
    for name in files:
        if (actual / name).read_bytes() != (expected / name).read_bytes():
            raise RuntimeError(f"Result differs from the submitted evidence: {expected / name}")


def reproduce(jobs):
    with TemporaryDirectory(prefix="applysmart-") as tmp:
        work = Path(tmp)
        original = work / "original"
        shutil.copytree(ROOT / "pilot_v1/source", original)
        (original / "data").mkdir()
        shutil.copy2(ROOT / "data/profiles.csv", original / "data/profiles.csv")
        run(original, "run.py", "prepare", "dev", "--jobs", jobs)
        run(original, "run.py", "evaluate", "dev",
            ROOT / "pilot_v1/ratings_1.csv", ROOT / "pilot_v1/ratings_2.csv")
        verify(original / "runs/dev", ROOT / "pilot_v1", CORE_RESULTS)

        screened = work / "screened"
        screened.mkdir()
        for name in ("applysmart.py", "eligibility.py", "run.py", "pilot_followup.py"):
            shutil.copy2(ROOT / name, screened / name)
        shutil.copytree(original / "data", screened / "data")
        shutil.copytree(ROOT / "pilot_v1", screened / "pilot_v1")
        run(screened, "run.py", "prepare", "dev", "--jobs", jobs)
        run(screened, "pilot_followup.py",
            ROOT / "ratings/pilot_followup_1.csv", ROOT / "ratings/pilot_followup_2.csv")
        verify(screened / "runs/dev", ROOT / "evidence/dev", (*FINAL_RESULTS, "selection.json"))
        run(screened, "run.py", "prepare", "test", "--jobs", jobs)
        run(screened, "run.py", "evaluate", "test",
            ROOT / "ratings/test_1.csv", ROOT / "ratings/test_2.csv")
        verify(screened / "runs/test", ROOT / "evidence/test", FINAL_RESULTS)
    print("Verified original pilot, screened pilot, and held-out results against the archived evidence.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=Path, default=ROOT / "data/raw/postings.csv")
    args = parser.parse_args()
    reproduce(args.jobs.resolve(strict=True))
