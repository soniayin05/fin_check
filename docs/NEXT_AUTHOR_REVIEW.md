# Next author actions

The 30 held-out source labels and all 66 F1 binary answer judgments are complete.
Do not repeat source tagging or answer grading. The returned CSV contains no
written rationales; blanks are preserved and reported as a limitation.

Read FINAL_EVALUATION_2026-11-28.md and the F1 results README. Primary F1
correctness is 10/23 without retrieval and 21/23 with retrieval; preselected
repeats remain separate. Original answers, scores and exact downloaded CSV
are retained in evals/results/f1_preselected_20261128.

## Remaining delivery

Write the final report in your own words, using the saved evidence to explain
architecture, feature comparisons, failures, costs, latency and limitations.
Practice a real live task, evidence/trace inspection and code explanation for
the private demo. No outside-project evaluator is needed.

The reported $0.03 API usage for November 1–28 is a user billing snapshot
recorded during the final run. Update if later charges appear; list-price
resource estimates are separate. Do not divide that snapshot into task costs.

After the author-written PDF exists, from the project root run:

```bash
python3 scripts/build_submission.py --f1-review evals/results/f1_preselected_20261128/manually-reviewed-results.json --writeup /absolute/path/your-writeup.pdf --output /absolute/path/fincheck-submission.zip --dry-run
```

Remove --dry-run after the preflight passes. Packaging includes evaluated
runtime/data, full results, actual F1 decisions, PDF, commit and git log --stat.
No redundant manual grading of the 160 programmatically checked core attempts
is required. LABELING_REVIEW.md remains untracked and must not be published.
The older grade-review CLI requires a written reason; the separate post-eval
importer preserves your actual blank rationales without altering frozen runtime.
