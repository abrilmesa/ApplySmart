# ApplySmart pilot findings

Five fictional entry-level profiles were matched against 98 historical data and analytics postings. The two scoring rules generated 25 recommendation slots each and 39 unique profile–posting pairs across their lists. A pair counted as a fit when both ratings were 1.

| Initial method | Agreed good fits | Precision@5 | Mean good fits per five |
| --- | ---: | ---: | ---: |
| Keyword overlap | 0 of 25 | 0% | 0.0 |
| Required-skill weighting | 1 of 25 | 4% | 0.2 |

The weighted rule's four-percentage-point gain came from one recommendation. Both scores fell short of the 60% acceptance threshold. The raters agreed on 36 of 39 pairs. They agreed that 35 were poor fits and one was a good fit. They disagreed on three.

## What went wrong

The posting data tagged some jobs as entry level even when the description asked for extensive experience or clearance. For example, the student with one retail internship shared tools with a job that required six years of database work. That role surfaced because the skill score did not check experience. Both raters also agreed that one Business Analytics Associate recommendation fit the student's weekly sales reconciliation, SQL and dashboard experience.

## Follow-up experiment

The revised candidate screen looks for explicit senior titles, clearance requirements, and experience minimums of three years or more. It excluded 17 of the 98 candidates. Both scoring rules use the same remaining 81 jobs and the same five development profiles. The two revised lists contain 38 unique pairs. Prior blind ratings cover 31 of them. Only seven new pairs need ratings.

| Revised method | Agreed good fits | Precision@5 | Mean good fits per five |
| --- | ---: | ---: | ---: |
| Keyword overlap after screening | 1 of 25 | 4% | 0.2 |
| Required-skill weighting after screening | 2 of 25 | 8% | 0.4 |

The screen added one agreed good fit to each method's lists. Weighting kept its four-point lead, so it was selected for held-out confirmation under the original development selection rule. Both methods remain far below the 60% pilot benchmark. The raters agreed on 35 of 38 pairs after reuse of identical pairs and rating of the seven new pairs.

The weighted rule surfaced a university data analyst posting for the information systems student. Both raters cited the student's Power BI project and degree background as relevant. This is a development example.

The frozen held-out evaluation covers 20 distinct fictional profiles. It will report both screened methods, agreement, descriptive profile slices, robustness, and whether the selected weighted method reaches 60% while beating the screened keyword baseline.
