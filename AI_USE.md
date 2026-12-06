# AI use record

## December 5, 2026

- **System** OpenAI Codex. Exact model version was unavailable in the chat.
- **Material prompts** The project conversation contains the original request to help complete a course-appropriate capstone that the student can defend, the Blackboard rules and submitted proposal, the request to focus on the December 10 submission and use the lecture slides and exercises as a scope guide, and the clarification “the proposal is all we have so far.”
- **Output used** Codex proposed the dataset and synthetic-profile approach and drafted the scoring code, rating workflow, fictional profiles and demo postings, notebook, and documentation. No consequential human fit judgment was delegated to the assistant. The 2:1 weight and skill dictionary are explicit design choices to review before freezing the benchmark.
- **Verification by Codex** Dataset version and listed license were checked against Kaggle's source metadata. Codex manually checked a practice item scoring 4 under keyword overlap and 6 under weighting, checked parsing and empty-input behavior, regenerated the real development packet byte-for-byte, and ran the development and test evaluation commands in a separate folder with mechanical dummy labels. Those labels and their scores were excluded from the deliverables. The team should independently verify the scoring on a hand-worked pair, check the filter and extraction on an actual posting, rerun the demo, and reproduce the metrics from the original independent rating files.
- **Limitations and changes** The data plan uses fictional profiles in place of the proposed public résumé dataset. A source dataset with extracted skill lists alone did not preserve evidence about required skills, so the workflow uses job descriptions. An initial preparation run failed when the file fingerprint function received a string path. Codex corrected it, reproduced the packet, and verified the required/preferred section parser on heading examples drawn from the historical postings.
- **Human decisions and checks to add** Record the team's review of the data change, final dictionary and weight choice, rating rule changes, source and code checks performed by each member, mistakes found or corrected, selection decision, and each person's contribution. Record any additional material prompts and outputs.


## Initial pilot and follow-up

Abril supplied two completed blind rating files. Codex verified the 39 pair IDs, checked that the displayed material matched the source packet, and used the submitted labels unchanged. Both raters raised experience and qualification conflicts in their written reasons. Codex used only development evidence to propose a shared eligibility filter, tested alternative text patterns against development examples, and prepared a seven-pair supplemental rating sheet. The team will independently rate the new pairs. The held-out profiles remain unscored.

Codex verified both seven-pair follow-up sheets against the exported packet, preserved the submitted judgments, reproduced the pilot comparison, and checked that the held-out packet used the same frozen source, settings and code with a disjoint profile set. No held-out judgments were provided or generated.

## December 6, 2026

Abril supplied both completed held-out files. Codex checked all 147 IDs and compared each résumé, job title and posting description against the frozen packet after normalizing whitespace. Codex preserved the human judgments, executed the scoring workflow, cross-checked the summary against per-profile totals and the two-rater agreement table, and drafted the final PDF and reproducibility instructions. It preserved the selected rule and held-out data and used human fit judgments for all results. The team should add its own live verification, reproduction and contribution details before submission.
