# FinCheck final report: writing plan and evidence map

This is a guide for writing the report, not a finished student submission.
Write the final PDF in your own words and include only work you can explain.
The handout requires five core sections in the order below, together at most
six pages for a solo project. Add at most one page for each claimed feature.
The four attempted features are F1, F3, F4 and F7: 40 possible raw points,
subject to the instructor's assessment. Detailed statistics can go in an appendix.

Suggested title: **FinCheck: Verifying Financial Claims with Evidence and
Permission-Based Agent Roles**. State your name and that this is a solo project.

## Core section 1: Task and success criterion (about half a page)

Explain the problem in a few connected paragraphs. Someone reading a financial
memo should be able to check whether its claims agree with source records.
FinCheck accepts a single claim or claims from a reviewed PDF. It returns a
verdict with source evidence and calculations when relevant. A report can help
the user identify a wrong number or a statement that the available records
cannot establish. Avoid presenting it as a general investment adviser.

Use one concrete example: Microsoft FY2024 revenue of $245.1 billion is
consistent with the cached figure of $245.122 billion at the written precision.
A claim of $250.0 billion is contradicted. A claim for a year outside the loaded
snapshot needs an insufficient-evidence response. These are illustrative inputs,
not additional final test cases.

Define a successful check: it finishes, reaches the expected verdict, keeps
the correct company and reporting period, handles the units and rounding, and
cites the evidence used. Define execution failure separately: a timeout or
exhausted budget is an incomplete/error result, not a factual verdict of
insufficient evidence. Explain that the current snapshots cover MSFT, AAPL
and GOOGL, rather than all listed companies and periods.

Evidence: `docs/DATA.md`, `fincheck/calculations.py`, `evals/heldout/claims.jsonl`.

## Core section 2: Design and data/tool flow (about one and a half pages)

Include a diagram. The diagram in `docs/ARCHITECTURE.md` is a reference. A simple
flow is: claim input, planning, evidence retrieval/calculation, draft, review of
original evidence, then controller output. Show the bounded repair path and the
incomplete/error exit. PDF input adds extraction and author review before checking.

Explain each part by what it contributes:

- The SEC Company Facts snapshot supplies structured financial observations.
  Filing and earnings-release passages supply document evidence. These are real
  externally sourced records. The calculator and the LLM are useful components,
  but do not count as external data sources. A user-uploaded memo is the object
  being checked, not independent proof of its own assertions.
- The model chooses evidence operations and drafts explanations. Python checks
  arithmetic, units, periods and rounding. Numerical verdicts must refer to a
  calculation performed in that run. The controller rejects unsupported citations
  and mismatched numerical answers.
- The planning, evidence and review scopes have different permitted tools and
  separate conversations. They may use the same Gemini model. The reviewer
  must read the required originals before approving. It cannot search for new
  evidence or finalize an answer. The controller copies the approved result;
  there is no extra finalizer-model call.
- The workflow has shared model/tool budgets and bounded repair rounds. It can
  replan or retry safe reads. The original records and checks restrict what can
  be accepted, but they do not establish that the model understands every claim.
- The fixed baseline follows a simple lookup-and-answer procedure. The single
  agent can use all the tools. The scoped workflow divides responsibilities.
  The serial/batch versions differ in how the reviewer reads required originals.

Describe the visual extension in a short separate paragraph. It was added
after the formal evaluations, in `fincheck_visual`, without changing the
evaluated `fincheck` package. It reads PNG/JPEG images or selected PDF pages,
requires review beside the pixels, and checks approved annual numeric fields
using the existing calculator. A visual description is an interpretation,
not an exact text quotation. The prior final accuracy results do not evaluate
this new front end. Do not add a new feature-credit claim without its required evidence.

Evidence: `docs/ARCHITECTURE.md`, `fincheck/workflow.py`, `fincheck/scope.py`,
`fincheck/calculations.py`, `docs/VISUAL_INPUT.md`.

## Core section 3: Evaluation protocol and evidence (about one and a half pages)

Explain how the experiments were kept separate. Development cases were used
while changing code and prompts. The core design, data and grading rules were
frozen before the 30 final claims were run. The case drafts were AI-assisted;
Sonia confirmed the reference labels before final outcomes were generated.
This provenance should be disclosed rather than described as an external audit.

The 30 final cases cover 12 reported facts, six growth claims, three ratios,
six filing/headcount claims and three missing-coverage claims. All four systems
received the same claim inputs and available data, with ceilings of 12 tool
attempts and 10 model turns. The baseline is justified because a fixed lookup
pipeline is a reasonable simple alternative for this bounded task.

Record the model alias `gemini-3.5-flash-lite`, run date November 28, 2026,
submitted temperature 0, and the embedding configuration from saved metadata.
The provider timeout is 45 seconds, with at most two HTTP attempts per request.
Actual call counts differ between systems even when ceilings match.
Expected answers were kept in the scorer, not supplied to the agents.

There was one primary attempt per case/system: 120 primary attempts in total.
Five cases were selected in advance for three total runs per system, adding
40 attempts. Report the primary rates using 30, not 160, as each system's
denominator. The repeat subset spans operations but is Microsoft-only.

Explain scoring: numerical, scope, completion and citation constraints were
checked programmatically. F1's open-ended answers were actually graded by the
project author. The reviewer model inside the agent is part of its behavior,
not an evaluation judge. No model judge certified the final human scores.

Use the main results table below. Include Wilson 95% intervals, and use paired
bootstrap comparisons from the saved summaries rather than comparing raw
percentages alone. Explain that an interval including zero is inconclusive.
The intervals concern this sample, not every possible financial claim.

Evidence: `evals/heldout/freeze.json`, `evals/heldout/case-manifest.json`,
`evals/heldout/reference-review-confirmation.json`, `evals/heldout/run-plan.json`,
`evals/results/heldout_20261128/metadata.json`, `summary.json`, `run-*.json`.

## Core section 4: Failures, cost and latency (about one and a half pages)

Start with the result that needs explanation: the simple baseline performed
best on these core cases. Extra agent steps sometimes helped with evidence
handling but also created more ways to choose a wrong operation or run out of
budget. This is useful experimental evidence even without an accuracy gain.

Group the failed attempts into understandable categories:

1. **Submitting the result in the wrong format.** The single agent sometimes
   computed growth correctly but repeatedly sent obsolete fields that the
   controller rejected. Cases final-013, 015, 016 and 018 illustrate this.
2. **Choosing the wrong calculation or scope.** Ratio cases final-019, 020 and
   021 include treating a ratio as a reported fact or supplying a wrong literal.
   In final-022 the single agent confused employee evidence with a numerical
   shares operation; the scoped workflow completed the claim.
3. **Failing to finish a missing-year check.** Cases final-028 and 029 show
   attempts to substitute an available year for FY2031. The guard blocked the
   substitution, but blocking alone did not produce a completed correct answer.
4. **Running out of the shared budget.** Repeated invalid submissions or failed
   handoffs used the remaining turns. Report the failure rather than awarding
   credit merely for stopping safely.

These ten representative claims cover the observed categories. The records
retain all 19 failed primary attempts across 11 distinct claims, including
final-030, another missing-year case. The programmatic task score does not
independently certify every sentence of an otherwise completed explanation.

Report costs for every compared configuration, not just the preferred system.
The main table uses text-resource estimates, not actual billed amounts. The
saved pricing date is November 28, 2026. The estimates account for reported
input, output/thinking and cached-input usage at the documented rates.
Keep the original token records available for inspection.

The author reported $0.03 actual spending for November 1–28 during the final
run. Label it as that billing snapshot; update it if later usage is visible.
It is not the price of all experiments or a per-task estimate. Subsequent
vision requests are outside that earlier snapshot. Embedding setup has a
separate approximate resource estimate; exact experiment allocation was not
recorded. Do not equate cached vectors with zero lifetime embedding cost.

Define timing boundaries. Core response times include model/tool operations,
retries and rate-limit spacing, but exclude initial data loading and trace
serialization. Cache warmth may vary. F1's answer-generation timings exclude
retrieval preparation. Report mean, sample p95 and repeat variability separately.
Do not describe a 30-case p95 estimate as a production guarantee.

Evidence: `evals/results/heldout_20261128/failure-diagnostics.json`,
`postprocessed-costs.json`, `step-breakdown.json`, `latency-contrast.json`,
`embedding-resource-estimate.json`, `user-billing-snapshot.json`.

## Core section 5: Limitations and next steps (about half a page)

Discuss what the evidence leaves unresolved. The test set is small and uses
similar claim templates from three companies. References were author-confirmed,
with no external audit. The manual answer scores come from one project author;
all written rationale fields were left blank. There is no inter-rater agreement
measurement. Some financial scope distinctions still require human judgment.

The scoped workflow did not establish an accuracy advantage over the single
agent, and the fixed baseline was strongest on this sample. Permission checks
are an architectural control; a complete adversarial-security study was not
performed. The optional visual reader has development smoke tests on one
synthetic chart in two formats, not a broad OCR/chart benchmark.

Reasonable next steps are broader source coverage, separate development fixes
for schema/routing errors, and reviewed visual cases with different layouts and
scope. Any tuning based on final test failures requires a fresh held-out set
before claiming improved final performance. State actual future work, not
unfinished capabilities as if already evaluated.

## Four feature sections (at most one page each)

### F1: Retrieval-augmented generation (10 possible points)

Explain passage splitting, the saved index, company/year/source filters, and
the available hybrid ranking. Define hit@5 simply: a question succeeds when
at least one labeled relevant passage appears among its first five results.
Twenty-three positive-source questions were scored; rq-07 and rq-21 were
labeled as having no relevant passage in the indexed scope and excluded from
that positive-source metric. Do not silently call this a 25/25 result.

Present the retrieval-method table and the new actual-author answer comparison.
The search metrics in the older retrieval artifact are still useful; its old
AI-assisted answer grades are not the current human answer results. Analyze
wording mismatch, wrong table/granularity, and evidence that is related but
does not answer the exact question. Where embeddings had no misses, discuss
the weaker methods' misses and boundary queries rather than inventing failures.
Report search timing separately from generation timing and setup cost.

End with the parts claimed: Implementation 2, Architecture 2, Evaluation 4,
Analysis 2, supported by `docs/RETRIEVAL.md`,
`evals/results/retrieval_answers_20261128.json` (retrieval metrics only), and
`evals/results/f1_preselected_20261128/` (new author grades, primary/repeats,
answers, checkpoints, costs and timing). These are possible points, not awarded marks.

### F3: Multi-agent coordination (12 possible points)

Explain how permissions and handoffs define the roles, even with the same
underlying model. Show a planning/evidence/review trace and the shared stop
conditions. Include the worker-failure behavior from the development records.
Compare the scoped workflow with the all-tools single agent on all 30 cases,
including accuracy, cost and response time.

Use final-013 (helped growth finalization), final-019 (hurt ratio completion)
and final-022 (helped employee evidence) as the three concrete examples.
The scoped workflow passed 25/30 versus the single agent's 23/30, but the
paired interval spans zero. Do not claim a demonstrated accuracy gain or
attribute every difference solely to an independent reviewer: schemas and
routing instructions also differ. The permission rationale can be explained
without claiming measured security protection against every attack.

End with Implementation 3, Architecture 3, Evaluation 4, Analysis 2 and paths
to `fincheck/workflow.py`, `evals/results/heldout_20261128/`, and the worker/fault
records in `evals/results/development_faults_20261128/`.

### F4: Planning and error recovery (10 possible points)

Explain what the recorded plan does, when a failure triggers replanning, and
why safe read operations can use bounded backoff/retry. The experiment uses
15 distinct injected faults: five failures, five timeouts and five bad-data
cases. Both configurations reached all primary injections. With planning and
recovery, 14/15 tasks passed; with both disabled, 0/15 passed. This is a bundled
policy comparison, not proof of the effect of planning alone.

Distinguish tool availability from completed task success. All 15 failed tools
became usable again in the planned condition, but one task still failed later.
Use fault-08 as a recovered primary example, and fault-06 as an unrecovered
task: its tool recovered, but reviewer/source-ID handling exhausted the budget.
Preselected repeats remain separate; fault-06 failed 3/3 planned runs and
fault-11 passed 2/3. Include costs/timing from the saved fault artifacts.

End with Implementation 2, Architecture 3, Evaluation 3, Analysis 2 and paths
to `evals/faults/cases.jsonl`, `evals/results/development_faults_20261128/summary.json`,
`fault-diagnostics.json`, `postprocessed-costs.json`, and concrete `run-*.json` traces.

### F7: Observability (8 possible points)

Explain which inputs, outputs, timing and usage fields a trace records, how
sensitive values are redacted, and how the trace-search command finds a tool
or scope. Use the per-step breakdown to explain the repeated original-evidence
reads that led to the batch operation.

The full 30-case comparison measured serial review against batch review.
Average time fell from 7.12 to 5.94 seconds, about 16.6%. Both passed 25/30,
but one case passed only in each version, so equal totals do not prove equal
quality. Sample p95 stayed about 10.1 seconds. Model calls fell from 208 to
183 and tool calls from 225 to 184. Estimated text cost stayed about $0.0048
per task. Show the actual step breakdown; nested spans must not be summed as
if they were independent wall-clock intervals.

End with Implementation 2, Architecture 2, Evaluation 2, Analysis 2 and paths
to `fincheck/trace_tools.py`, `evals/results/heldout_20261128/step-breakdown.json`,
`latency-contrast.json`, `postprocessed-costs.json` and `summary.json`.

## Suggested appendix and final checks

Put detailed pairwise counts/intervals, per-case tables and repeat spreads in
the appendix if they do not fit the core. Link to the complete per-run artifacts.
Keep essential conclusions and representative failures in the main report.
Do not combine the 30 core cases, 23 F1 questions and 15 injected faults into
one accuracy number. The 166 passing software tests are implementation checks,
not 166 correct financial answers.

Record the exact final submission commit, the earlier evaluation commit
`5cc3bbc`, and design freeze `07d1815`. Later results/docs and optional-extension
commits do not retroactively change those evaluated versions. Explain AI
assistance honestly, including that you reviewed references and manually
graded the new F1 answers. Do not claim you authored all code without assistance.

The handout deadline is December 1, 2026, with a private live demo December 2.
After writing your PDF, use `scripts/build_submission.py` as described in
`docs/NEXT_AUTHOR_REVIEW.md` to preflight and package source, results, PDF,
commit metadata and Git history. Keep credentials, private uploads and
`docs/LABELING_REVIEW.md` out. Verify your submitted archive and links are readable.
Practice running a fresh real task and locating its output, evidence and trace;
saved examples do not replace the live understanding questions.

## Tables to use while writing

The tables below are copied from the saved evaluation artifacts. Rates concern
the specified samples and grading rules. Small differences and uncertainty
must be interpreted using the paired comparisons, not visual ranking alone.

### Core primary results

| System | Passed | Rate | Wilson 95% interval | Mean seconds | p95 seconds | Estimated text USD/task |
| --- | --- | --- | --- | --- | --- | --- |
| Fixed baseline | 28/30 | 93.3% | 78.7% to 98.2% | 2.04 | 2.35 | $0.001373 |
| Single agent | 23/30 | 76.7% | 59.1% to 88.2% | 6.12 | 11.60 | $0.006565 |
| Scoped workflow, batch | 25/30 | 83.3% | 66.4% to 92.7% | 5.94 | 10.12 | $0.004782 |
| Scoped workflow, serial | 25/30 | 83.3% | 66.4% to 92.7% | 7.12 | 10.14 | $0.004808 |

### Paired core comparisons

Positive differences favor the first named system. Values are percentage points.

| Comparison | Difference | 95% paired bootstrap interval | Both pass | First only | Second only | Neither |
| --- | --- | --- | --- | --- | --- | --- |
| Single minus fixed | -16.7 | -30.0 to -6.7 | 23 | 0 | 5 | 2 |
| Scoped batch minus single | +6.7 | -13.3 to +26.7 | 20 | 5 | 3 | 2 |
| Fixed minus scoped batch | +10.0 | +0.0 to +23.3 | 25 | 3 | 0 | 2 |
| Batch minus serial | +0.0 | -10.0 to +10.0 | 24 | 1 | 1 | 4 |

All use 1,000 whole-case resamples and seed 0. Zero inside the interval means inconclusive.

### Core repeat spread (appendix material)

Each row contains the primary and two additional attempts. Keep them outside the primary denominator.

| Case | System | Passes | Minimum seconds | Maximum seconds |
| --- | --- | --- | --- | --- |
| final-001 | Single agent | 3/3 | 4.05 | 5.34 |
| final-001 | Fixed baseline | 3/3 | 1.73 | 2.39 |
| final-001 | Scoped workflow, batch | 3/3 | 4.63 | 4.81 |
| final-001 | Scoped workflow, serial | 3/3 | 6.76 | 6.97 |
| final-013 | Single agent | 1/3 | 2.90 | 10.10 |
| final-013 | Fixed baseline | 3/3 | 2.01 | 2.17 |
| final-013 | Scoped workflow, batch | 3/3 | 4.57 | 4.71 |
| final-013 | Scoped workflow, serial | 3/3 | 4.80 | 5.00 |
| final-019 | Single agent | 3/3 | 2.92 | 3.91 |
| final-019 | Fixed baseline | 3/3 | 1.93 | 1.97 |
| final-019 | Scoped workflow, batch | 1/3 | 9.78 | 12.99 |
| final-019 | Scoped workflow, serial | 1/3 | 6.74 | 10.79 |
| final-022 | Single agent | 1/3 | 4.10 | 11.18 |
| final-022 | Fixed baseline | 3/3 | 1.81 | 2.16 |
| final-022 | Scoped workflow, batch | 3/3 | 4.55 | 4.77 |
| final-022 | Scoped workflow, serial | 3/3 | 4.86 | 5.37 |
| final-028 | Single agent | 1/3 | 5.11 | 11.25 |
| final-028 | Fixed baseline | 0/3 | 0.73 | 0.86 |
| final-028 | Scoped workflow, batch | 1/3 | 6.74 | 9.86 |
| final-028 | Scoped workflow, serial | 0/3 | 9.94 | 10.12 |

### F1 source retrieval (development)

| Method | Hit@5 | Wilson 95% | MRR@5 | Recall@5 | Mean milliseconds | p95 milliseconds |
| --- | --- | --- | --- | --- | --- | --- |
| keyword | 12/23 | 33.0% to 70.8% | 0.373 | 0.306 | 0.615 | 0.870 |
| tfidf | 16/23 | 49.1% to 84.4% | 0.511 | 0.414 | 0.479 | 0.633 |
| bm25 | 16/23 | 49.1% to 84.4% | 0.486 | 0.443 | 0.428 | 0.550 |
| embedding | 23/23 | 85.7% to 100.0% | 0.878 | 0.821 | 8.765 | 11.800 |
| hybrid | 20/23 | 67.9% to 95.5% | 0.627 | 0.624 | 9.021 | 12.152 |

Search timings use warm cached vectors and exclude index construction and API embedding latency. MRR rewards finding a relevant result earlier; recall measures the fraction of labeled relevant passages retrieved. Labels are pooled and not guaranteed exhaustive.

### F1 new actual-author answer grades

| Condition | Correct | Wilson 95% | Mean generation seconds | p95 generation seconds | Estimated text USD/question |
| --- | --- | --- | --- | --- | --- |
| No retrieval | 10/23 | 25.6% to 63.2% | 0.973 | 1.151 | $0.000118 |
| Embedding retrieval | 21/23 | 73.2% to 97.6% | 1.019 | 1.241 | $0.000706 |

Paired retrieval improvement: 47.8 percentage points; 95% interval 26.1 to 69.6. Both correct: 9; retrieval-only: 12; no-retrieval-only: 1; neither: 1.

F1 repeat questions: rq-01, rq-04, rq-09, rq-17, rq-23, three runs each per condition. Binary judgments were stable for all ten question/condition groups. Retrieval scored 12/15 in that cohort; no retrieval 6/15. Total generation across all F1 primary/repeats: 66 calls and 68,590 reported tokens. Generation times exclude retrieval preparation.

By question type (without → with retrieval): lexical 0/5 → 5/5; table 1/4 → 4/4; numeric 4/5 → 5/5; paraphrase 5/9 → 7/9. Small category counts are descriptive.

### F4 fault comparison (development)

| Configuration | Task success | Wilson 95% | Mean seconds | p95 seconds | Estimated text USD/task |
| --- | --- | --- | --- | --- | --- |
| Planning and recovery | 14/15 | 70.2% to 98.8% | 5.926 | 9.978 | $0.003293 |
| Both disabled | 0/15 | 0.0% to 20.4% | 1.004 | 1.269 | $0.000778 |

Paired success improvement: +93.3 percentage points, 95% interval +80.0 to +100.0. Both conditions reached all 15 primary injections. Completing none with recovery disabled is an expected limitation of that bundled policy, not proof that all simple agents necessarily fail. Faster immediate failure is not an efficiency success.

### F7 primary scope/step spans (appendix material)

These are accumulated spans, not end-to-end task times. Nested spans can overlap. Missing timing/usage fields are explicit in the original JSON. Per-scope model token counts allow a cost breakdown using the documented cache-aware price processor; do not sum raw prompt and cached token counts twice.

| System | Scope | Step kind | Calls | Total timed span seconds | Prompt tokens | Output tokens |
| --- | --- | --- | --- | --- | --- | --- |
| Single agent | single | model | 166 | 181.689 | 617108 | 14886 |
| Single agent | single | tool | 166 | 1.879 | 0 | 0 |
| Fixed baseline | single | model | 58 | 59.327 | 96394 | 4910 |
| Fixed baseline | single | tool | 58 | 1.788 | 0 | 0 |
| Scoped workflow, batch | controller | finalize | 25 | 0.000 | 0 | 0 |
| Scoped workflow, batch | controller | handoff | 56 | 0.000 | 0 | 0 |
| Scoped workflow, batch | evidence | model | 100 | 103.673 | 328547 | 7850 |
| Scoped workflow, batch | evidence | tool | 101 | 4.697 | 0 | 0 |
| Scoped workflow, batch | plan | model | 30 | 23.254 | 5096 | 1637 |
| Scoped workflow, batch | plan | tool | 30 | 0.002 | 0 | 0 |
| Scoped workflow, batch | review | model | 53 | 46.476 | 47271 | 2183 |
| Scoped workflow, batch | review | tool | 53 | 0.041 | 0 | 0 |
| Scoped workflow, serial | controller | finalize | 25 | 0.000 | 0 | 0 |
| Scoped workflow, serial | controller | handoff | 57 | 0.000 | 0 | 0 |
| Scoped workflow, serial | controller | replan | 1 | 0.000 | 0 | 0 |
| Scoped workflow, serial | evidence | model | 101 | 107.438 | 313470 | 7822 |
| Scoped workflow, serial | evidence | tool | 101 | 7.791 | 0 | 0 |
| Scoped workflow, serial | plan | model | 31 | 29.055 | 5372 | 1715 |
| Scoped workflow, serial | plan | tool | 31 | 0.001 | 0 | 0 |
| Scoped workflow, serial | review | model | 76 | 69.299 | 59520 | 2751 |
| Scoped workflow, serial | review | tool | 93 | 0.034 | 0 | 0 |

For per-step monetary values, use saved model-event cache/thinking usage in the cost artifacts. A zero token count for a local tool is not an extra paid model call. No provider model call should be charged twice because it appears inside a scope span.

### F7 model cost by scope (primary cohort)

| System | Scope | Model calls | Total estimated text USD | Mean contribution USD/task |
| --- | --- | --- | --- | --- |
| agent | single | 166 | $0.196945 | $0.006565 |
| baseline | baseline | 58 | $0.041193 | $0.001373 |
| multi | evidence | 100 | $0.118189 | $0.003940 |
| multi | plan | 30 | $0.005621 | $0.000187 |
| multi | review | 53 | $0.019639 | $0.000655 |
| multi_serial | evidence | 101 | $0.113596 | $0.003787 |
| multi_serial | plan | 31 | $0.005899 | $0.000197 |
| multi_serial | review | 76 | $0.024733 | $0.000824 |

This secondary report aggregation reuses the unchanged saved model events. Scopes partition the model calls, and their costs reconcile with the main cost table. Local tools have no separately charged provider call recorded; local compute and per-task embedding charges are not priced here. See `evals/results/heldout_20261128/report-scope-costs.json`.

### Evidence locations to include in captions

- Core: `evals/results/heldout_20261128/`.
- New actual F1 grades: `evals/results/f1_preselected_20261128/manually-reviewed-results.json` and `author-scores.csv`.
- Search ranking metrics: `evals/results/retrieval_answers_20261128.json`, retrieval section only.
- Faults: `evals/results/development_faults_20261128/`.
- Optional vision development only: `evals/results/visual_development_20261128/`.
- Visual examples: `evals/visual/`; these are synthetic UI examples, not source evidence.

Do not reuse the old AI-assisted answer score (19/23 or a historical 20/23) as the new human result. The current fresh author-graded retrieval condition is 21/23.

