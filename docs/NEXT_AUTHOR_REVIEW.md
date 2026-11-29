# Next author actions after rubric implementation

No outside-team grader is required for the chosen programmatic + author-manual
scoring approach. An AI cannot perform the actual human judgments or certify
that the author understands the implementation. Only instructor-awarded rubric
credit establishes the final score; four features offer 40 possible raw points.

## 1. Check the NEW 30 held-out reference labels first

Open `artifacts/local/heldout-preparation-20261128/manual-review.html`.
For each claim, expand the original observation/source, compare the proposed
verdict, fiscal year, unit and numeric answer, select 1 if the reference is correct
or 0 if it needs correction, and write the reason. The form stores progress in
this browser. Click Download CSV, retain the downloaded file, and return it to
this chat. Do not edit or run the final model experiment first. The manifest
intentionally has blank reviewer/date, and preflight currently blocks the run.

After actual review, correct any gold errors, record reviewer/date and case hash,
then run the preselected 160 system attempts under the same freeze. This supplies
core/F3/F7 full-set comparisons, Wilson/paired intervals, repeat spread and
failure/cost/latency evidence. These final outcomes remain pending.

## 2. Grade the NEW F1 66-answer comparison

Open `artifacts/local/f1-preselected-20261128/author-review/manual-review.html`.
Read reference evidence and each generated answer, fill 0/1 and a reason using
RUBRIC_EXECUTION.md's rule. Download the CSV and save it as manual-review.csv in
that author-review folder (replace the blank CSV, keep answers unchanged), then:

```bash
python3 -m fincheck grade-review artifacts/local/f1-preselected-20261128/author-review/manual-review.csv --reviewer "Sonia Yin"
```

The grader excludes repeats from primary accuracy and reports them separately.
Use this new preselected set; there is no need to grade the older 46-answer
worksheet as well. Source passage tags already confirmed by the author are not
being reopened. The new answer scores are deliberately blank.

## 3. Remaining submission work

Supply actual billed usage/spending for these experiments (not just purchased
credit balance), author the write-up in your own words, and practice a live
end-to-end task with source evidence, a trace and a failure case. Review actual
PDF claim extraction/corrections and known chart/OCR limits. Export graded
final evidence and package the source/results/PDF/git history using
package-submission after preflight. No final ZIP or write-up has been falsely
marked complete.

## Implementation explanation

- scope.py compares explicit company/FY in the claim with actual tool arguments.
  It blocks wrong-year substitutions; it does not infer all ambiguous periods.
- workflow.py keeps scope permissions and original-source approval checks; batch
  reads reduce repeated model turns without removing required reads.
- protocol.py checks held-out count, repeats, dev overlap and honest provenance.
- delivery.py exports complete outputs and creates blank author grading forms;
  grade-review preserves programmatic failures and adds actual manual judgments.
- submission.py packages the evaluated runtime and evidence, scans reachable
  history for known credential formats and includes git log --stat. Its scan has
  documented limits and is not a certificate that every private value was found.

155 local tests passed. The 48-run development comparison gave baseline/agent/
batched multi 11/12 and serial multi 10/12. The 50-run fault experiment gave
planned recovery 14/15 versus disabled 0/15 primary successes, with failures in
repeats retained. None of these is relabeled final held-out accuracy.
