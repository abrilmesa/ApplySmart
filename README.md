# ApplySmart

ApplySmart is a Colab-ready prototype for students deciding which entry-level analytics postings to review. It compares a keyword baseline with a required-skill weighting rule. The student decides where to apply.

**Held-out result.** Of the 100 recommendation slots per method, four were rated good fits by both reviewers for keyword overlap and eight for weighting (Precision@5 of 4% and 8%). Weighting did better on 5 of 20 fictional held-out profiles, worse on 1 and tied on 14, too few to rule out chance. Both methods fell far short of the project's 60% target, so treat the system as a classroom prototype.

**Final version.** Tag `capstone-final-v2`. The earlier tag `capstone-final` is kept unchanged; the two produce identical evaluation results, and v2 adds the error-analysis script and completed documentation (see [AI_USE.md](AI_USE.md)).

## Run it

Use Python 3.11 or 3.12 (also verified on 3.14). On macOS, type `python3` wherever these instructions say `python`. From the repository root:

```sh
python -m pip install -r requirements.txt
python run.py demo
```

The offline demo runs with fictional inputs. To use Colab, upload the project folder to Drive and open `ApplySmart.ipynb`. In the first code cell, uncomment the two Colab lines, which mount Drive and set `PROJECT` to the folder that contains `applysmart.py`, and edit the path if needed. Run the notebook in order. Set `USE_HISTORICAL_DATA = True` to try the historical catalog when the pinned source is in `data/raw/postings.csv`.

Read one shortlist out loud. The keyword score counts the distinct dictionary skills that appear in both texts. The weighted score adds a second point for each matched skill identified as explicitly required. The matched and missing columns let the student check the explanation against the posting. “Not detected” describes the résumé text and dictionary coverage.

## Reproduce the reported evidence

1. Obtain version 13 of [LinkedIn Job Postings (2023–2024)](https://www.kaggle.com/datasets/arshkon/linkedin-job-postings/versions/13), attributed to Arsh Koneru. Kaggle requires a free account. Extract `postings.csv` (about 517 MB) into `data/raw/`. [DATA.md](DATA.md) records the source, license and SHA-256.
2. Run `python reproduce.py`. For an alternate source-file location, use `python reproduce.py --jobs /path/to/postings.csv`. It takes about 15 seconds.
3. The command rebuilds the two pilot comparisons and the held-out evaluation in a temporary directory, which it deletes afterwards. It compares the generated rankings, manifests and metrics byte-for-byte with the checked-in evidence, using the archived human judgments. The final line, “Verified original pilot, screened pilot, and held-out results against the archived evidence,” confirms the match; any difference stops with an error naming the file.
4. Run `python analysis/error_analysis.py` for the error analysis in the PDF. It reads only the archived rankings and ratings and writes `analysis/error_analysis.json` and `analysis/experience_rejections.csv`.

The principal results are in [evidence/test/metrics.csv](evidence/test/metrics.csv). Profile and robustness summaries are in the same folder. See [PILOT_FINDINGS.md](PILOT_FINDINGS.md) for the experiment that led to the held-out test. The frozen test used the same screened catalog for both methods. The original unscreened comparison was a development experiment. The two ratings for each case are in [ratings](ratings/), and the rating protocol is in [ratings/PROTOCOL.md](ratings/PROTOCOL.md). The required AI disclosure is in [AI_USE.md](AI_USE.md).

## Intended use

The catalog is historical. The scores are transparent rules selected on development ratings and carry no probability or interview interpretation. The held-out benchmark measures reviewer agreement on relevance, in a small sample of fictional profiles. Employer screening, hiring decisions and automated applications are outside the prototype's intended use.
