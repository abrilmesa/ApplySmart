"""Rank analytics postings using two transparent skill scores."""

import re
from html import unescape

import pandas as pd


ALIASES = {
    "SQL": r"sql|structured query language|postgresql|postgres|mysql|t-sql",
    "Excel": r"excel|pivot tables?",
    "Python": r"python",
    "R": r"rstudio|r programming|tidyverse|ggplot2",
    "Tableau": r"tableau",
    "Power BI": r"power\s*bi|dax",
    "Looker": r"looker|lookml",
    "SAS": r"sas",
    "SPSS": r"spss",
    "Git": r"git|github",
    "Statistics": r"statistics|statistical (?:inference|analysis)|hypothesis testing",
    "Experimentation": r"a\s*/\s*b test(?:s|ing)?|experiment(?:al)? design",
    "Dashboards": r"dashboards?|dashboarding",
    "Data cleaning": r"data clean(?:ing|up)|data wrangling|data cleansing",
    "Data visualization": r"data visuali[sz]ation|data viz",
    "Data quality": r"data quality|data validation",
    "ETL": r"etl|elt|data pipelines?",
    "Data modeling": r"data model(?:ing|ling)|dimensional model(?:ing|ling)|star schema",
    "Snowflake": r"snowflake",
    "BigQuery": r"big\s*query",
    "dbt": r"dbt",
    "GA4": r"ga4|google analytics(?: 4)?",
    "Salesforce": r"salesforce",
    "Machine learning": r"machine learning|scikit-learn|sklearn",
    "Pandas": r"pandas",
    "Spark": r"pyspark|apache spark",
}
PATTERNS = {
    skill: re.compile(r"(?<!\w)(?:" + aliases + r")(?!\w)", re.IGNORECASE)
    for skill, aliases in ALIASES.items()
}
SECTION = re.compile(
    r"^(?:(?P<required>required(?:\s+(?:cognitive\s+)?skills?|\s+qualifications?)?|"
    r"minimum(?:\s+(?:requirements?|qualifications?|skills?))?|basic(?:\s+qualifications?)?|"
    r"must[- ]have|requirements?|experience required|what (?:is required|you.ll need)"
    r"(?:\s*\(qualifications\))?)|"
    r"(?P<preferred>(?:additional\s+)?preferred(?:\s+(?:qualifications?|skills?))?|"
    r"desired(?:\s+skills?)?|nice[- ]to[- ]have|bonus)|"
    r"(?P<other>(?:[\w &/]+\s+)?(?:responsibilities|benefits|duties)|"
    r"what (?:you will|you.ll) (?:do|be doing|have)|what to expect(?:\s*\(job responsibilities\))?|"
    r"(?:additional\s+)?qualifications?|about us|about the role|"
    r"education (?:and|&) experience|compensation))"
    r"(?:\s+(?:and|&)\s+(?:skills|experience|perks)|\s*\(required\))?"
    r"\s*(?:[:–—-]\s*(?P<body>.*))?$", re.IGNORECASE,
)
PREFERRED = re.compile(r"\b(?:preferred|desirable|nice[- ]to[- ]have|a plus|bonus)\b", re.I)
REQUIRED = re.compile(r"\b(?:required|must have|minimum)\b", re.I)
ROLE = re.compile(
    r"\b(?:data analyst|analytics analyst|analytics associate|reporting analyst|"
    r"business intelligence (?:analyst|associate)|bi analyst|data quality analyst|"
    r"data (?:analytics|analyst) intern|analytics intern|business intelligence intern)\b", re.I
)
JUNIOR = re.compile(r"\b(?:junior|jr\.?|entry[- ]level|intern(?:ship)?|graduate|new grad)\b", re.I)
SENIOR = re.compile(r"\b(?:senior|sr\.?|lead|principal|staff|manager|director|head|ii|iii|iv)\b", re.I)
METHODS = ("keyword", "weighted")
K = 5


def skills_in(text):
    """Return distinct dictionary skills in a piece of text."""
    return {skill for skill, pattern in PATTERNS.items() if pattern.search(text)}


def posting_skills(description):
    """Assign explicit required and preferred signals, leaving other mentions unclassified."""
    required, preferred, mentioned = set(), set(), set()
    section = "other"
    text = unescape(description).replace("•", "\n").replace("●", "\n").replace("▪", "\n")
    for raw_line in text.splitlines():
        line = raw_line.strip(" \t-*")
        heading = SECTION.fullmatch(line)
        if heading:
            section = next(kind for kind in ("required", "preferred", "other") if heading[kind])
            line = heading["body"] or ""
        # Handle common inline clauses separately to avoid calling every skill on the
        # line preferred when only the last clause says "is a plus".
        for clause in re.split(r"[;.!?](?:\s|$)", line):
            detected = skills_in(clause)
            mentioned.update(detected)
            if PREFERRED.search(clause) or (section == "preferred" and not REQUIRED.search(clause)):
                preferred.update(detected)
            elif REQUIRED.search(clause) or section == "required":
                required.update(detected)
    preferred -= required
    return required, preferred, mentioned - required - preferred


def prepare_linkedin(path):
    """Read Kaggle postings.csv and retain explicitly early-career analytics roles."""
    wanted = ["job_id", "title", "description", "formatted_experience_level"]
    jobs = pd.read_csv(path, usecols=wanted, dtype=str).fillna("")
    title = jobs.title.str.strip()
    level = jobs.formatted_experience_level.str.strip().str.casefold()
    early_level = level.isin(["entry level", "internship", "entry-level"])
    early_title = title.str.contains(JUNIOR) & level.eq("")
    eligible = (
        title.str.contains(ROLE) & ~title.str.contains(SENIOR)
        & (early_level | early_title) & jobs.description.str.strip().ne("")
        & jobs.job_id.str.strip().ne("")
    )
    jobs = jobs.loc[eligible, ["job_id", "title", "description"]].sort_values("job_id", kind="stable")
    # Identical descriptions under an identical title count once.
    normalized_title = jobs.title.str.casefold().str.split().str.join(" ")
    normalized_description = jobs.description.str.casefold().str.split().str.join(" ")
    duplicate = pd.DataFrame({"title": normalized_title, "text": normalized_description}).duplicated()
    return jobs.loc[~duplicate].drop_duplicates("job_id").reset_index(drop=True)


def index_jobs(jobs):
    """Extract the same skills from the same postings for both methods."""
    if jobs.job_id.duplicated().any():
        raise ValueError("Job IDs must be unique.")
    indexed = []
    for job in jobs.itertuples(index=False):
        required, preferred, other = posting_skills(job.description)
        indexed.append((job.job_id, job.title, required, preferred, other))
    return indexed


def rank_resume(text, indexed, method):
    """Return up to five jobs with matching skills. Ties break by job ID."""
    if method not in METHODS:
        raise ValueError(f"Choose a method from {METHODS}.")
    evidence = skills_in(text)
    rows = []
    for job_id, title, required, preferred, other in indexed:
        matched = evidence & (required | preferred | other)
        if not matched:
            continue
        score = len(matched)
        if method == "weighted":
            score += len(required & evidence)
        rows.append({
            "job_id": job_id, "title": title, "score": score,
            "matched_skills": ", ".join(sorted(matched)),
            "required_skills_not_detected": ", ".join(sorted(required - evidence)),
        })
    rows.sort(key=lambda row: (-row["score"], row["job_id"]))
    return rows[:K]
