# ApplySmart

ApplySmart is a Colab-ready prototype for students deciding which entry-level analytics postings to review. It compares a keyword baseline with a required-skill weighting rule. The student decides where to apply.

**Held-out result.** Of the 100 recommendation slots per method, four were rated good fits by both reviewers for keyword overlap and eight for weighting. On 20 fictional held-out profiles, the weighted method fell short of the project's 60% Precision@5 target. Treat the system as a classroom prototype.

## Run it

Use Python 3.11 or 3.12. From the repository root:

```sh
python -m pip install -r requirements.txt
python run.py demo
```

The offline demo runs with fictional inputs. To use Colab, upload the project folder to Drive, open `ApplySmart.ipynb`, mount Drive, and set `PROJECT` to the folder that contains `applysmart.py`. Run the notebook in order. Set `USE_HISTORICAL_DATA = True` to try the historical catalog when the pinned source is in `data/raw/postings.csv`.

Read one shortlist out loud. The keyword score counts the distinct dictionary skills that appear in both texts. The weighted score adds a second point for each matched skill identified as explicitly required. The matched and missing columns let the student check the explanation against the posting. “Not detected” describes the résumé text and dictionary coverage.

## Reproduce the reported evidence

1. Obtain version 13 of [LinkedIn Job Postings (2023–2024)](https://www.kaggle.com/datasets/arshkon/linkedin-job-postings/versions/13), attributed to Arsh Koneru. Extract `postings.csv` into `data/raw/`. [DATA.md](DATA.md) records the source, license and SHA-256.
2. Run `python reproduce.py`. For an alternate source-file location, use `python reproduce.py --jobs /path/to/postings.csv`.
3. The command rebuilds the two pilot comparisons and the held-out evaluation in a temporary directory. It verifies generated rankings, manifests and metrics against the checked-in evidence using the archived human judgments.

The principal results are in [evidence/test/metrics.csv](evidence/test/metrics.csv). Profile and robustness summaries are in the same folder. See [PILOT_FINDINGS.md](PILOT_FINDINGS.md) for the experiment that led to the held-out test. The frozen test used the same screened catalog for both methods. The original unscreened comparison was a development experiment. The two ratings for each case are in [ratings](ratings/), and the rating protocol is in [ratings/PROTOCOL.md](ratings/PROTOCOL.md). The required AI disclosure is in [AI_USE.md](AI_USE.md).

## Intended use

The catalog is historical. The scores are transparent rules selected on development ratings and carry no probability or interview interpretation. The held-out benchmark measures reviewer agreement on relevance, in a small sample of fictional profiles. Employer screening, hiring decisions and automated applications are outside the prototype's intended use.
