# Data sources and access

## Historical job postings

- **Source** Arsh Koneru, [LinkedIn Job Postings (2023–2024), Kaggle version 13](https://www.kaggle.com/datasets/arshkon/linkedin-job-postings/versions/13).
- **Provenance** The publisher describes a LinkedIn snapshot spanning 2023–2024. Use `postings.csv` only. Read the posting ID, title, description and formatted experience level from that file. A job row is one archived posting.
- **Permission** The [Kaggle dataset metadata](https://www.kaggle.com/api/v1/datasets/view/arshkon/linkedin-job-postings) lists CC BY-SA 4.0. That is the uploader's license. The postings were collected from LinkedIn by the dataset author, and we did not independently confirm LinkedIn's permission, which is one reason raw posting text stays out of this repository. Attribute the source and retain the [license](https://creativecommons.org/licenses/by-sa/4.0/) for sharing anything covered by it. The public project should link to the upstream file. Local rating packets contain original posting descriptions, and should be shared only within the team for the evaluation. Public results can use IDs and the team's own short notes.
- **Download** Use the versioned source page or the [Kaggle CSV download](https://www.kaggle.com/api/v1/datasets/download/arshkon/linkedin-job-postings/postings.csv?datasetVersionNumber=13). Kaggle requires a free account to download; the extracted `postings.csv` is about 517 MB. Extract it into `data/raw/`. The preparation step records the SHA-256 fingerprint of the file.
- **Scope** The same candidate pool goes to both rules. Keep explicitly entry-level and internship listings in a fixed set of analytics title families. A title can provide junior-level evidence when the source's experience-level field is blank. Filter obvious senior titles, blank IDs and descriptions, exact title/description repeats ignoring case and spacing, and duplicate IDs. Employers may still demand experience, repost the same job with changed text or label seniority inconsistently.
- **Use restriction** Historical postings are for testing relevance. Source dates and collection coverage limit transfer to today's market.

## First snapshot check

The version 13 file downloaded on December 5, 2026 had SHA-256 `de33f27c8d1b226014e0cede003404e9b0acb66db718671fda9b3e3538eca6ea`. The narrow entry-level filter and deduplication yielded 98 candidates, below the proposal's initial target of about 1,000. Of those 98, 81 had one or more dictionary skills and 34 had at least one detected required skill. The proposed weighting can directly change scores only where the parser identifies a required skill the profile also mentions.

The revised experiment applies a shared screen to explicit senior titles, clearance requirements, and text indicating a minimum of three years of experience or more. It keeps 81 of the original 98 postings. (This is a different 81 from the count above.) Of the 81 kept, 65 have one or more dictionary skills and 27 have a detected required skill (`evidence/test/manifest.json`). The checker is a narrow text rule. Wording and section detection can cause false exclusions and misses.

## Student profiles

`data/profiles.csv` contains 25 fictional profiles drafted with AI assistance from general student experience scenarios. Five are assigned to development and 20 to held-out evaluation. These are original benchmark examples with no real student contact details. This changes the proposal's planned Kaggle résumé source. Both team members reviewed the profiles and accepted the change to avoid exposing real résumé data. Each profile is a 20–28-word summary of two to four sentences. The same AI assistant drafted the profiles and the skill dictionary, so the profiles may use dictionary vocabulary more consistently than real résumés. Performance on real résumés, other fields and other markets remains an open question.

`demo/jobs.csv` contains fictional practice postings for testing the offline notebook. Their outcomes belong only in the demonstration. The principal evidence should use historical postings and independently judged profile–posting pairs.
