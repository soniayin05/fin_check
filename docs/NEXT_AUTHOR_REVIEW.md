# Next author actions

The author confirmed all 30 held-out reference labels in chat. That confirmation
is recorded in evals/heldout/reference-review-confirmation.json. No need to
repeat the old source-tagging or reference-label task. The frozen 160-attempt
batch is complete; read FINAL_EVALUATION_2026-11-28.md for the actual results.

## Next: grade generated F1 answers

Open `artifacts/local/f1-preselected-20261128/author-review/manual-review.html`.
It contains 66 freshly generated answers: 23 primary questions in two conditions,
plus preselected repeats. References now display as readable reference answers
and original passages with source links. It is not necessary to decipher JSON
syntax. The original reference/answer values are unchanged.

For each generated answer, choose 1 if substantively correct and supported, or
0 for a material error, unsupported addition or missing core answer, and write
a reason. Accept equivalent wording and optional-detail omissions consistently.
Click Download CSV and return the file in this chat, or save it as manual-review.csv
in that author-review folder and run:

```bash
python3 -m fincheck grade-review artifacts/local/f1-preselected-20261128/author-review/manual-review.csv --reviewer "Sonia Yin"
```

Prior AI-assisted grades have not been imported. No outside-project grader is
required for actual author manual grading. The grade summary excludes repeats
from primary denominators. Do not grade the older 46-answer worksheet as well.

## Remaining delivery

Review the final evaluation evidence and explanations; numerical primary task
scores are programmatic, not falsely described as human per-answer judgments.
For additional manual QA, the 160-attempt answer/evidence page is under
artifacts/local/heldout-results-20261128/manual-review.html. Core numeric task scores are programmatic; this extra per-answer QA is optional.
The final packaging command below requires the necessary F1 manual grades, not
redundant manual grades for all 160 numerical core attempts.

The author reported $0.03 API usage for November 1–28 while this run was still
in progress. That snapshot is saved separately from estimated resource cost;
update it if later charges appear. Finish the author-written PDF report in your
own words, practice the real live PDF/claim task, locate trace/evidence, and
explain code choices and failures. Full per-case results and the source archive
must accompany the final commit and git log --stat. Personal writing and demo
understanding cannot be completed by an AI on the author's behalf.


## Final packaging command after F1 grades and the author-written PDF exist

```bash
python3 scripts/build_submission.py --f1-review evals/results/f1_preselected_20261128/manually-reviewed-results.json --writeup /absolute/path/your-writeup.pdf --output /absolute/path/fincheck-submission.zip --dry-run
```

Commit the reviewed F1 results first. Remove --dry-run only after the preflight
passes. This utility packages unchanged evaluated runtime, full saved evidence,
actual F1 manual judgments, the PDF, commit metadata and git log --stat. It does
not ask for redundant manual scores on the numerical programmatic core cases.
