# Finalization and remaining acceptance

As of November 28, 2026, the F1 development experiment is complete. Twenty-five
questions have review decisions; 23 have relevant passages. rq-07 and rq-21 are
explicit no-relevant-passage cases and are excluded from the positive-source
retrieval and answer denominators.

## Recorded F1 evidence

| Method | Hit@5 | MRR@5 | Recall@5 |
| --- | --- | --- | --- |
| Keyword | 12/23 | .373 | .306 |
| TF-IDF | 16/23 | .511 | .414 |
| BM25 | 16/23 | .486 | .443 |
| Embedding | 23/23 | .878 | .821 |
| Hybrid | 20/23 | .627 | .624 |

The answer comparison used Gemini 3.5 Flash Lite, 46 model calls and 47,482
reported tokens. Without retrieval, 10/23 answers passed; with embedding
retrieval, 20/23 passed. The paired improvement was 43.5 percentage points,
95% bootstrap interval 17.4 to 65.2 points. Scores are AI-assisted and
user-confirmed, not independent human judgments. rq-25's retrieval answer
received 1 because correct advertising and total revenues answer the question
without requiring an explicit percentage. Other scores were retained.

Raw CSV/checkpoint/backup and the grading note stay under ignored local
artifacts. `evals/results/retrieval_answers_20261128.json` contains the counters,
per-question scores, uncertainty and source hashes without raw answers.
The current score rubric still needs consistent independent validation before
final claims: e.g. omission of supplementary details should be treated equally
across questions. No further automatic score changes were made.

## Memo measurement without model calls

```bash
python3 -m fincheck eval-memo /absolute/path/claims.json --gold /absolute/path/reference.json
python3 -m fincheck eval-memo /absolute/path/claims.json --gold /absolute/path/reference.json --report /absolute/path/report.json
```

The reference JSON contains a `claims` array. Each entry requires `page` and
an exact `quote`. Optional company, metric, period, value, unit, claim_type and
qualifiers are checked only if supplied. Optional expected_verdict,
expected_status, verified_value (with a nonnegative tolerance) and verified_unit
are evaluated when a verification report is supplied. Gold qualifiers must be
substrings of the quotation. Add `memo_sha256` to bind gold to a PDF.

```json
{"memo_sha256":"REPLACE_WITH_SOURCE_HASH","note":"Record author and review provenance here","claims":[{"page":1,"quote":"COPY THE COMPLETE SOURCE QUOTATION","qualifiers":[],"expected_verdict":"supported"}]}
```

This is a schema illustration, not a labeled case. Metadata is compared exactly;
use a consistent company/metric vocabulary. Full quotations and page numbers
must match. Semantically equivalent extractions need documented human
adjudication; do not silently count them as correct. Duplicate extractions do
not inflate coverage. Report/memo and claims-revision hash mismatches fail.
Atomicity and whether citations actually support a claim still need human
review. A reference label is not certified independent by the evaluator.

The existing five-page synthetic fixture measured 5/5 exact extracted claims,
4/4 historical verdicts and 1/1 forecast-review status against its authored
reference. These are reused development outputs, not a new live extraction
or independent memo validation.

## Required acceptance before final delivery

1. Independently annotate two 3–5 page memos before inspecting extractor output.
   Include page, full quotation, atomic assertions, company/period/unit,
   qualifiers and expected correction/evidence. Keep memo text and gold local.
2. Extract/check each memo, then run `eval-memo`. Review unmatched quotations,
   duplicates, qualifier failures and corrections against page images. Record
   real UI acceptance: upload, quotation editing, revision invalidation, report
   reopening and annotated-PDF export.
3. Resolve whether the second evidence source meets the course's independence
   requirement. SEC Company Facts and the company's own 10-K are not independent
   corroboration; additional document types alone do not resolve authorship.
4. Review development claim gold, including acceptable alternative evidence.
   Inspect the current complete three-system comparison; repair only on dev.
   Record F4 and F7 limitations (no established quality/latency benefit for F7).
5. Freeze code/data/config/scoring using `freeze-eval`; only then independently
   prepare final test claims (project target 30, documented solo minimum 25).
   Preselect five cases for three runs per system. Run baseline, agent and multi
   with matching settings and freeze; retain every failure and separate repeats.
6. Export reviewed/redacted evidence, complete write-up and record the demo.

The final freeze has deliberately not been recorded while acceptance and
development changes are ongoing. No held-out gold has been invented.

## Demo recording flow (about four minutes)

Start `python3 -m fincheck serve`, then open http://127.0.0.1:8765. Prepare a
PDF that you have independently checked; keep API keys and private files off
screen. Record with the OS screen recorder and microphone.

- 0:00–0:30: Explain the input (financial claims in a memo) and output (verdict,
  numerical correction and original evidence). State current company/data scope.
- 0:30–1:30: Upload the memo; show a source page and extracted quotation. Explain
  company, fiscal year, unit and qualifiers. Edit one claim and show it requires
  approval again before checking. Show a forecast remaining flagged.
- 1:30–2:30: Check a historical claim. Open the observation and formula; explain
  that Python computes numbers and the model selects evidence/tools. Show a
  contradicted value and its correction. Open the annotated PDF.
- 2:30–3:15: Open a trace, show capability permissions and original-source review,
  shared budgets and bounded repairs. Use saved traces if live API is slow and
  explicitly say the run was recorded earlier.
- 3:15–4:00: Show development results and their denominators. Explain that
  retrieval hit rate differs from answer correctness. State remaining source,
  chart/OCR and independent-test limitations using the final actual results.

## Three-system development rerun

All 36 scheduled primary runs completed with embedding retrieval, the same
Gemini model and shared ceilings (12 tool calls, 10 turns). Each system passed
10/12 (83.3%; Wilson interval 55.2–95.3%). All paired differences were zero,
with 95% bootstrap intervals -25 to +25 percentage points.

| System | Mean latency | p95 latency | Model calls | Tool calls |
| --- | --- | --- | --- | --- |
| Fixed baseline | 2.01 s | 2.28 s | 24 | 24 |
| Single agent | 5.03 s | 13.22 s | 57 | 57 |
| Scoped workflow | 6.54 s | 13.14 s | 73 | 82 |

These measured wall times include model/tool work and retries under the runner's
boundary; setup and trace writes are excluded. Actual billing is not measured.
The results do not establish an accuracy advantage for either agent workflow.
The agent and multi each had one incomplete execution. On s4-008 (FY2030),
the agent used FY2026 numeric evidence for a contradiction; baseline and multi
returned insufficient evidence but failed required company/period scope scoring.
Other failures were baseline growth interpretation (s4-006), multi margin-budget
exhaustion (s4-007), and agent disclosure-budget exhaustion (s4-009). Preserve
these failures and investigate on dev before a final freeze. The export is
`evals/results/comparison_20261128.json`; original local traces are hashed there.
