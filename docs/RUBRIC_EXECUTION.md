# Rubric execution protocol (solo)

Target features: F1 (10), F3 (12), F4 (10), F7 (8): 40 possible raw points.
Credit is awarded by the instructor against evidence; implementation alone does
not establish full credit. Feature eligibility follows instructor approval.
The project author chose author manual review, not an external model-judge
validation experiment. No model-generated score is certified as human grading.

## 1. Scope correctness

The controller recognizes unambiguous known company names and explicit FY/fiscal
year expressions in the original claim. calculate, compare_growth, fact reads
and filing searches reject a different company or fiscal year. Multiple explicit
years are permitted; this conservative guard does not resolve every calendar,
quarter, segment, cross-company or linguistic ambiguity. Successful lookups
record their actual checked scope; parsing a claim alone never establishes
coverage. An insufficient-evidence answer can therefore preserve the scope
that was really checked. Wrong-year evidence cannot be a numeric contradiction.

## 2. Bounded original-evidence review (F3/F7)

The final `multi` mode offers `read_evidence_batch` only to the review scope.
It reads 1–100 distinct required original IDs; arbitrary IDs fail. Approval
still requires every dependency to have been read. Batch execution does not
grant search, calculation, writing or finalization permissions. The serial
`multi_serial` mode uses the same scope guard and checker but reads separately.
Compare these two configurations on the full final core set to measure the
batch-read bottleneck fix, including correctness and per-scope timing/cost.
Do not infer a live speed gain from a protocol-test call reduction.

## 3. Per-case evidence and genuine manual review

```bash
python3 -m fincheck export-eval /absolute/path/comparison-RUN --cases evals/dev/claims_stage4.jsonl --output artifacts/local/review-RUN
python3 -m fincheck grade-review artifacts/local/review-RUN/manual-review.csv --reviewer "Sonia Yin"
```

The export contains every input, expected result, actual output, score, events,
configuration, trace hash, usage and timings. Inspect/redact private content
before copying an export under evals/results. It is more than a summary/hash.
The CSV hides system identity and prior scores and leaves grade/reason blank.
The author must read answers and evidence, then actually fill these fields.
The key restores identities for statistics; this is not outside-team blind
validation. grade-review combines mandatory programmatic constraints AND
manual content/evidence judgments. It preserves failures rather than replacing
them with a favorable human score. Valid alternate evidence needs explicit
adjudication under the frozen rules; never silently modify gold after inspection.

Manual rule: core answer must be substantively correct and supported, with
correct entity, period and units and no material unsupported addition. Accept
equivalent wording, ordinary rounding and sufficient correct values for simple
arithmetic; optional reference details need not be copied verbatim. Reject
missing core information, wrong numbers, scope mistakes and unsupported
conclusions. Apply the same rule to every system. Numeric programmatic gold
specifies exact values, units, tolerances and citation requirements.

No LLM judge is used for final credit. Historical AI-assisted F1 grades remain
development evidence only until the author actually grades saved answers under
the fixed rule. This avoids falsely labeling AI recommendations human work.

## 4. Development experiments before freezing

```bash
python3 -m fincheck compare-systems --systems baseline,agent,multi,multi_serial --method embedding
python3 -m fincheck eval-faults --dry-run --repeats 3 --repeat-ids fault-01,fault-03,fault-06,fault-08,fault-11
```

The repeat IDs above are preselected across failure, timeout and bad-data categories.
Fault experiments report injection reached, recovery and task success separately.
There must be five failures, five timeouts and five bad-data cases. Repeats
do not increase the primary denominator. Preserve all attempted runs.

## 5. Freeze and held-out preflight

After inspecting/fixing dev results, commit code and freeze with the same system
list, retriever and budgets planned for the final run:

```bash
python3 -m fincheck freeze-eval --systems baseline,agent,multi,multi_serial --method embedding
```

Then author at least 25 NEW claims (30 target), without running model outcomes
or copying already inspected dev inputs. Verify expected facts/evidence before
running. Record the actual author/reviewer, grading method and timezone-aware
creation/review dates after the freeze. A manifest must contain:

```json
{"author":"ACTUAL AUTHOR","reviewed_by":"ACTUAL REVIEWER","grading_method":"programmatic constraints plus author manual review","created_at":"TIME AFTER FREEZE","reviewed_at":"ACTUAL REVIEW TIME","freeze_sha256":"HASH OF FREEZE FILE","cases_sha256":"HASH OF CASE FILE","inspection_count_before_primary":0}
```

This is a schema, not a filled provenance record. Never mark a review completed
before the person has done it. Preflight checks counts, at least five preselected
repeat IDs, three total runs, duplicate/dev inputs and manifest hashes/dates.
It does not certify truth of an author's statements or semantic independence.

```bash
python3 -m fincheck compare-systems --cases /absolute/path/new-cases.jsonl --case-manifest /absolute/path/manifest.json --freeze /absolute/path/freeze.json --split heldout --systems baseline,agent,multi,multi_serial --method embedding --repeats 3 --repeat-ids CASE1,CASE2,CASE3,CASE4,CASE5 --dry-run
```

Remove --dry-run only after the actual gold review. Freeze guard rejects code,
data and configuration changes. If tuning follows inspection, reclassify those
cases dev and prepare a fresh final test set. Record inspection count and any
post-run decisions in the report. With 25 cases and four systems, the schedule
is 100 primary plus 40 additional runs, not 140 API calls.

## 6. Final evidence and delivery

Export the full held-out comparison, complete manual grades and report Wilson
and paired-bootstrap intervals, paired outcomes, sample p95 and repeated-case
spread. Compare agent/multi for F3 and multi_serial/multi for F7. F1 needs its
own retrieval/answer comparison and costs; F4 needs its own fault evidence.
Fair negative results are reportable; never claim gains when intervals include 0.

Actual billing must come from account records; do not equate prepaid credit
purchases with experiment spend. Provide provider/date-specific list prices
only when applicable to the actual model alias. Otherwise mark estimates
unavailable and report tokens, including embeddings and retries/caching limits.
Break down model/tool latency by scope; nested span totals are not wall time.

Prepare author-written six-page core PDF in the handout's five-section order,
plus at most one page per feature with evidence paths. Include README setup,
agent/eval commands, pinned requirements, final commit, source archive with
results and git log --stat. Check complete history and artifacts for credentials.
The private demo must run a real task live and locate output/trace, including
honest failures. Record known limits of OCR, charts, extraction and company scope.
Two genuinely reviewed real memos are project acceptance work, not a handout
minimum count. Final acceptance and human understanding cannot be automated.

## Fresh manual review of saved F1 answers

```bash
python3 -m fincheck export-answer-review /absolute/path/answers.csv --output artifacts/local/f1-author-review
python3 -m fincheck grade-review artifacts/local/f1-author-review/manual-review.csv --reviewer "Sonia Yin"
```

The 46 saved answers can be reused without API calls, but prior AI scores are
not imported. Read the reference passages and fill grade/reason yourself.
Numbers should not require copying optional reference details; material extra
claims must also be supported. This generates genuine author-graded evidence
only after you have done the review. Historical single-generation results lack
preselected repeats; for a fully compliant final F1 binary comparison, preselect
five question IDs before a new primary generation, then run those IDs twice more
with `answer-sheet --only rq-01,rq-04,rq-09,rq-17,rq-23` into new output files.
Never resume a prior completed answer as a repeat: repeats require new model calls.

## Submission archive

```bash
python3 -m fincheck package-submission /absolute/path/exported-final-evaluation --report /absolute/path/author-writeup.pdf --output /absolute/path/fincheck-submission.zip --dry-run
```

After checking the preflight, remove --dry-run to create the ZIP. It includes
tracked source at HEAD, evaluation export, PDF write-up, commit metadata and
`git log --stat`. A results-only commit is allowed if runtime source hashes
still match the evaluated code. A changed manual review CSV, unreviewed export,
non-held-out dataset or missing repeat sample blocks packaging. Credential
checks scan reachable history and archive inputs for known configured secrets
and common provider-token patterns; investigate any detection. These checks
cannot certify that every unknown secret or every sensitive PDF fragment was
found. Do not include the local LABELING_REVIEW.md or raw private PDFs.

## Recorded development outcomes for this implementation

- Four modes on 12 cases: baseline 11/12, single agent 11/12, batched workflow
  11/12, serial workflow 10/12. The paired accuracy intervals include zero.
  Mean wall time: baseline 1.95 s, agent 4.71 s, batched 5.17 s, serial 6.19 s.
  Tool calls across primary cases: 23, 55, 66, 82 respectively.
- F3 example s4-001: both agent and multi correct, but multi used 5 versus 4
  model calls and 4.773 versus 4.043 seconds (coordination overhead).
- F3 example s4-008: agent correctly finished the missing-year claim, while
  multi exhausted its shared turn budget (coordination hurt completion).
- F3 example s4-011: multi passed the dividend claim in 5 calls/4.670 seconds,
  while agent exhausted 10 calls/9.993 seconds (workflow helped this attempt).
  These inspected examples are not causal proofs or held-out gains.
- F4 completed 50/50 scheduled runs: 15 primary cases per condition plus
  20 additional repeats on five preselected cases. Each condition reached
  all 15 primary injections. Planned recovery passed/recovered 14/15;
  no-explicit-plan/no-recovery passed 0/15. This is a bundled policy comparison.
- Repeats preserve variability: fault-06 planned recovery failed 3/3 due to
  reviewer/source-ID issues and shared-budget exhaustion; fault-11 passed 2/3.
  Do not drop the failed repeat or inflate the primary denominator with repeats.

Full per-case outputs/events and primary/repeat step breakdowns are under
`evals/results/development_scope_20261128/` and
`evals/results/development_faults_20261128/`. Historical raw traces stay local.
Final core/F3/F7 still require the full fresh held-out set. F1 still requires
actual author manual judgments and preselected answer-generation repeats.


## Completed frozen comparison and final archive entry point

The 30-case/160-attempt frozen batch has now completed; see
FINAL_EVALUATION_2026-11-28.md. Runtime/scoring files remain unchanged.
Core numerical outcomes use the frozen programmatic grader and author-confirmed
references. They do not require redundant manual scores for all 160 attempts.
F1's 66 open-ended answers now have actual author binary judgments: primary
10/23 without retrieval versus 21/23 with retrieval. All written reasons were
omitted and remain blank; this single-author limitation is reported explicitly.
No source tagging or answer grading needs repeating. After the author's PDF exists, use:

```bash
python3 scripts/build_submission.py --f1-review evals/results/f1_preselected_20261128/manually-reviewed-results.json --writeup /absolute/path/author-writeup.pdf --output /absolute/path/fincheck-submission.zip --dry-run
```

The post-evaluation archive utility checks the unchanged evaluated runtime,
complete core records, actual F1 manual results and the author's PDF. Remove
--dry-run to create the ZIP. It scans reachable history and package inputs for
known credential patterns and configured secrets, with documented limits.
The earlier package-submission CLI remains an optional stricter QA path requiring
a separate manually reviewed core sheet; that extra QA is not the numeric core
rubric requirement. Do not invent such a manual record just to satisfy that path.
