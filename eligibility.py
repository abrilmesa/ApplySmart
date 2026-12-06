"""Conservative first-pass checks for explicit barriers to entry-level work."""

import re
from html import unescape

from applysmart import PREFERRED, SECTION

WORDS = dict(zip("one two three four five six seven eight nine ten".split(), range(1, 11)))
WORD_NUMBER = "|".join(WORDS)
NUMBER = rf"[0-9]{{1,2}}|{WORD_NUMBER}"
EXPERIENCE = re.compile(
    rf"(?P<minimum>(?<![\d.])[0-9]{{1,2}}|\b(?:{WORD_NUMBER}))\s*(?:(?:[–—-]|to)\s*(?:{NUMBER})\s*)?"
    r"(?:\+\s*|\s+or more\s+)?(?:years?|yrs?)(?=\s|['’+.,;)]|$)"
    r"(?:\s*\+|['’])?\s*(?:(?:of\s+)?(?:[\w/-]+\s+){0,7}"
    r"(?:experience|(?:working|serving)\s+(?:as|in|with))\b|"
    r"(?:in|as)\s+(?:[\w/-]+\s+){1,7}(?:is|are)\s+required\b)", re.IGNORECASE,
)
ACTIVE_CLEARANCE = re.compile(
    r"\b(?:active|current|requires?)\s+(?:[\w/-]+\s+){0,4}(?:clearance|secret)(?!\w)"
    r"|\brequired clearance\s*:\s*(?:secret|top secret|ts/sci)\b", re.IGNORECASE,
)
CLEARANCE_ACQUISITION = re.compile(r"\b(?:obtain|attain|eligible|eligibility|sponsor)\b", re.I)
EXPLICIT_EXPERIENCE = re.compile(
    rf"\bexperience required\s*[:–—-]?\s*(?P<minimum>{NUMBER})"
    rf"\s*(?:(?:[-–—]|to)\s*(?:{NUMBER}))?\s*\+?\s*years?\b", re.I,
)
SENIOR_TITLE = re.compile(r"\b(?:avp|svp|vice president|subject matter expert|tier\s*3)\b", re.I)


def eligibility_issue(title, description):
    """Flag explicit conflicts with a profile pool built around 0–2 years of experience."""
    if SENIOR_TITLE.search(title):
        return "explicit senior title"
    text = unescape(description).replace("•", "\n").replace("●", "\n").replace("▪", "\n")
    preferred_section = False
    for line in text.splitlines():
        line = line.strip(" \t-*")
        heading = SECTION.fullmatch(line)
        if heading:
            preferred_section = bool(heading["preferred"])
            line = heading["body"] or ""
        if preferred_section:
            continue
        for part in re.split(r";|[.!?]\s+", line):
            if PREFERRED.search(part) or re.search(r"\b(?:optional|helpful)\b", part, re.I):
                continue
            if ACTIVE_CLEARANCE.search(part) and not CLEARANCE_ACQUISITION.search(part):
                return "clearance requirement listed"
            matches = [*EXPERIENCE.finditer(part), *EXPLICIT_EXPERIENCE.finditer(part)]
            for match in matches:
                value = match["minimum"].lower()
                minimum = int(value) if value.isnumeric() else WORDS[value]
                if minimum >= 3:
                    return "three or more years of experience listed"
    return ""


def screen_candidates(jobs):
    """Return the shared eligible catalog and a small audit table of excluded postings."""
    reasons = jobs.apply(lambda job: eligibility_issue(job.title, job.description), axis=1)
    excluded = jobs.loc[reasons.ne(""), ["job_id"]].assign(reason=reasons[reasons.ne("")])
    return jobs.loc[reasons.eq("")].copy(), excluded
