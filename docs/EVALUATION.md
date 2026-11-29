# Evaluation protocol and recorded results

The core frozen evaluation and the new actual-author F1 grading are complete.
The report and private demo remain author tasks. This file is the authoritative
results reference; older inspected experiments are summarized in [Development](DEVELOPMENT.md).
Run ID: `comparison-20261129T002453900673Z` (UTC; November 28 in America/Cancun).
Evaluation source commit: `5cc3bbc`; design freeze: `07d1815` runtime/data/config.
Results-only commits follow without changing the evaluated runtime.

After these evaluations, an optional `fincheck.visual` package was developed
for reviewed image/scanned-page inputs. Its operating limits are in the [User guide](USER_GUIDE.md), and development
evidence is summarized in [Development](DEVELOPMENT.md). Original `fincheck/*.py`, numerical snapshots, final case grades
and F1 author judgments remain unchanged. None of the accuracy figures below
measure that new visual front end.

## Protocol and scope

Thirty new claims were drafted after the design freeze from the frozen
three-company SEC snapshots. The author confirmed the references in chat before
any final model run; authoring and review provenance are committed. There were
12 reported-fact cases, six growth cases, three ratios, six filing/headcount
cases and three missing-coverage cases. This is a small, template-heavy,
AI-assisted set from the same bounded data domain; no external gold audit is
claimed. The separate inspected development claims were not renamed test cases.

Four systems used Gemini's `gemini-3.5-flash-lite` alias, temperature 0, the same
embedding retriever/data, and ceilings of 12 tool attempts and 10 model turns.
The runtime/data/configuration freeze still matches. Provider calls have a
45-second timeout and at most two HTTP attempts with configured spacing and
bounded backoff. Additional safe tool retries are traced by the scoped workflow.
The baseline has a fixed two-stage policy, so equal ceilings do not imply equal
actual call counts. Only claim text, never expected values/source groups, enters
system prompts.

The 120 primary attempts are one per case/system. Five operation categories
were preselected for three total runs each: final-001, 013, 019, 022 and 028.
Forty additional attempts remain outside primary pass-rate denominators. The
repeat subset covers operations but is Microsoft-only; it does not establish
stability across companies. All 160 attempts, including failures, are preserved.

Scoring is the original frozen programmatic checker for completion, verdict,
required numerical values/tolerances/units, entity/period and cited evidence.
Source gold was author-confirmed; this is not a model-judge experiment. An LLM
reviewer inside the workflow produces agent behavior, not evaluation ground
truth. Free-form explanation quality has not been independently certified by
these structural scores. Outcomes were inspected after completion for analysis;
no code, prompts, gold, denominator or primary attempt was replaced afterward.

## Primary results

| System | Passed | Rate | Wilson 95% | Mean | Sample p95 | Estimated text cost/task |
| --- | --- | --- | --- | --- | --- | --- |
| Fixed baseline | 28/30 | 93.3% | [78.7, 98.2]% | 2.04 s | 2.35 s | $0.001373 |
| Single agent | 23/30 | 76.7% | [59.1, 88.2]% | 6.12 s | 11.60 s | $0.006565 |
| Scoped workflow, batch reads | 25/30 | 83.3% | [66.4, 92.7]% | 5.94 s | 10.12 s | $0.004782 |
| Scoped workflow, serial reads | 25/30 | 83.3% | [66.4, 92.7]% | 7.12 s | 10.14 s | $0.004808 |

The fixed baseline outperformed the single agent by 16.7 percentage points on
this sample (agent-minus-baseline 95% paired bootstrap interval -30.0 to -6.7
points). The scoped workflow exceeded the single agent by 6.7 points, but its
interval spans -13.3 to +26.7 points: no demonstrated accuracy advantage.
Baseline-minus-scoped was +10.0 points, interval 0.0 to +23.3, also inconclusive
under the rule that an interval containing zero is inconclusive.

For agent/baseline: both passed 23, agent-only 0, baseline-only 5, both failed 2.
For scoped/single: both passed 20, scoped-only 5, single-only 3, both failed 2.
All binary intervals use 1,000 whole-case paired resamples, seed 0.
Do not describe this as the workflow beating the strongest simple alternative.

## F3 coordination helped or hurt: three observed examples

1. final-013: the single agent computed growth but repeatedly submitted obsolete
   two-metric growth fields; its final response was rejected until budget expiry.
   The scoped draft schema omitted these fields and completed correctly.
2. final-019: the single agent passed a net-margin claim while both scoped modes
   exhausted budgets. The evidence worker chose fact instead of ratio operations
   and could not recover to a valid calculated draft in the shared budget.
3. final-022: scoped review completed the employee claim using the original filing;
   the single agent supplied an empty calc_id, then tried shares_outstanding as
   an employee metric and exhausted its budget. In repeats, the single agent
   passed once in three runs while both scoped modes passed all three.

These differences include narrower schemas, routing instructions and handoffs;
they do not isolate a causal effect of an independent reviewer or prove security.
Capability enforcement remains the architectural rationale. No F6 attack-rate
claim is made by running this comparison.

## Failure analysis

Nineteen primary attempts failed across 11 distinct claims. All are retained in
failure-diagnostics.json and the per-attempt exports. Principal categories:

- Final-response protocol/schema loops: especially single-metric growth emitted
  legacy two-metric fields, so correct arithmetic still could not be finalized.
- Calculation routing and unit/literal errors: net_margin was treated as a
  reported fact or the worker supplied a remembered figure instead of the claim
  literal. The controller rejected these paths rather than accepting intuition.
- Missing-period fallback blocked: tools attempted loaded years instead of
  FY2031. The scope guard stopped substitutions, but several systems failed to
  perform the correct missing-period check and finish with insufficient evidence.
- Shared-budget exhaustion: failed recovery/review consumed the bounded turns.
  A safe stop is an execution failure here, not a correct missing-evidence verdict.

Ten representative claims are final-013, 015, 016, 018 (growth finalization),
019, 020, 021 (ratio routing), 022 (employee/calc-ID confusion), and 028, 029
(missing-year handling). final-030 is another missing-period failure in the full
records. This diagnostic grouping does not change any grade. Future schema and
routing fixes must be developed separately; tuning on these outcomes requires
reclassifying the cases and creating fresh final test inputs.

## F7 bottleneck comparison

Batch and serial review both passed 25/30. Pairing: 24 both-pass, one batch-only,
one serial-only, four both-fail; difference 0, 95% interval -10 to +10 points.
Same observed aggregate rate does not establish quality equivalence.

Batch review reduced mean wall time from 7.12 to 5.94 seconds (16.6% observed),
model calls from 208 to 183 and charged tool calls from 225 to 184. Required
original reads were retained. Sample p95 remained effectively unchanged at
about 10.1 seconds. The supplementary paired bootstrap interval for mean
batch-minus-serial latency was [-2.29, -0.42] seconds.
The mean text-cost estimates were nearly identical (~$0.0048/task); do not claim
substantial cost savings. Per-step model/tool/scope spans are in step-breakdown.
They must not be summed as wall time because tool/model measurements can nest.

## Repeat behavior

| System | Cases whose outcomes varied | Passes in 5-case x 3-run cohort |
| --- | --- | --- |
| Fixed baseline | 0/5 | 12/15 |
| Single agent | 3/5 | 9/15 |
| Scoped workflow, batch reads | 2/5 | 11/15 |
| Scoped workflow, serial reads | 1/5 | 10/15 |

This cohort is a stability diagnostic, not a second primary accuracy estimate.
Per-case latency ranges and every attempt are in summary.json. Stable failure,
such as baseline final-028, is not successful robustness. Temperature 0 did not
make the agent outcomes deterministic.

## Cost and timing boundaries

Text estimates use verified [Google Standard paid-tier list prices](https://aistudio.google.com/docs/pricing#gemini-3.5-flash-lite)
as checked November 28, 2026: $0.30/M uncached input tokens, $2.50/M output
including thinking, and $0.03/M cached input. [Usage metadata](https://aistudio.google.com/api-reference/generate-content)
identifies cached input within total prompt tokens and separately reports thinking.
The postprocessor reconciles token totals and checks tier/retries before estimating;
it does not modify the frozen outputs or scores. These are resource estimates,
not assertions that paid-tier rates were actually charged.

The author reported $0.03 USD actual API usage for November 1–28 while this batch
was still running. This is an attributed billing snapshot, not the entire final
batch cost and not allocated per task. Delayed/new charges may remain; update
actual spending before final submission. Credit purchases are not usage charges.

Embedding cost is separate. The persistent cache has 2,317 mapped document and
90 query vectors. A chars/4 heuristic estimates ~$0.1024 for those inputs at
$0.15/M embedding tokens, excluding titles. This is cache-construction resource
cost across experiments/tiers, not newly billed cost for this batch. Exact per-
experiment embedding allocation was not persisted by the frozen runner and is
unavailable. F1's preselected round used cached vectors with zero new embedding
requests. Do not add a full cache-build cost to each task or report all embedding
cost as zero. These accounting limitations are explicit in the JSON artifacts.

Core wall time includes model/tool operations, retries, rate-limit spacing and
query/document embedding within a search, but excludes initial data loading
and trace serialization. Cache warmth can differ by system/order; orders rotate.
p95 is a near-tail sample estimate on 30 primary tasks, not a production guarantee.

## F1 actual author answer grades

Sonia Yin returned all 66 binary grades. Exact CSV and validated joined results
are under evals/results/f1_preselected_20261128. No historical AI grades were
imported. The 23 primary questions scored **10/23 (43.5%) without retrieval**
and **21/23 (91.3%) with retrieval**. Wilson 95% intervals are [25.6, 63.2]%
and [73.2, 97.6]%. Paired improvement is **47.8 percentage points**, bootstrap
95% CI [26.1, 69.6], 1,000 resamples, seed 0. Both conditions correct: 9;
retrieval-only correct: 12; no-retrieval-only correct: 1; neither: 1.

Five preselected questions, three runs each, give 12/15 retrieval and 6/15
no-retrieval passes. Every question/condition had a stable binary grade across
three runs; other questions were not repeated. The repeat cohort is excluded
from primary denominators. All 66 written rationale fields were blank and
remain blank; this is a single author's judgment, with no inter-rater check.
The exporter/import utility validates immutable texts without grading them.
F1 remains a development feature experiment, not a second independent held-out
claim set. Small sample size, pooled labels and author grading limit inference.

The own-word write-up and live private demo remain. Source labels and F1
binary grading are complete; neither needs to be repeated.


## Reproducing secondary analysis and packaging

`python3 scripts/manage.py analyze evals/results/heldout_20261128` recomputes
cache-aware text resource estimates and supplementary paired mean latency from
saved event exports, with no model calls or score changes. Post-evaluation
analysis/packaging utilities were added separately from the unchanged evaluated
fincheck runtime. Source-reference confirmation is recorded; mandatory human
answer grading applies to F1's open-ended answers, not duplicate manual grading
of all programmatically checked numerical core attempts. Use
scripts/manage.py package after the author's PDF exists; actual F1 grades are already recorded.

## Detailed tables and evidence

The main primary-results table appears above. The tables below preserve paired
comparisons, repeat spread, retrieval/fault metrics and scope-level breakdowns.



The tables below are copied from the saved evaluation artifacts. Rates concern
the specified samples and grading rules. Small differences and uncertainty
must be interpreted using the paired comparisons, not visual ranking alone.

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


## Running new development and inspecting existing results

```bash
python3 -m unittest discover -s tests -v
python3 -m fincheck eval-dev
python3 -m fincheck compare-systems --systems baseline,agent,multi,multi_serial --method embedding --dry-run
python3 scripts/manage.py analyze evals/results/heldout_20261128
```

The tests, deterministic checks, comparison dry run and export analysis make
no model calls. Removing `--dry-run` from compare-systems starts a new inspected
development batch (default: evals/dev/claims_stage4.jsonl); it does not replace
recorded final outcomes. Provider calls are checkpointed, interrupted/quota
batches remain partial, and failed attempts stay in the denominator.

For new fault experiments:

```bash
python3 -m fincheck eval-faults --dry-run --repeats 3 --repeat-ids fault-01,fault-03,fault-06,fault-08,fault-11
```

Removing --dry-run calls the configured model. The no-plan configuration
disables both explicit planning and automatic recovery. Report whether each
fault was reached, whether its tool recovered, and whether the task passed.

## Rules for any future held-out run

Reserve at least 25 new distinct claims for solo evaluation after design/scoring
freeze. Keep a separate dev set; record true case authorship/review and inspection
history. Preselect at least five cases for three total runs per system.
The scorer, not the agent, reads expected outputs. Fair negative results are
reportable; code and prompts must not be tuned on final outcomes and then
reported as if those same cases remained held out.

```bash
python3 -m fincheck freeze-eval --systems baseline,agent,multi,multi_serial --method embedding
python3 -m fincheck compare-systems --split heldout --cases /absolute/path/new-cases.jsonl --case-manifest /absolute/path/manifest.json --freeze /absolute/path/freeze.json --systems baseline,agent,multi,multi_serial --method embedding --repeats 3 --repeat-ids CASE1,CASE2,CASE3,CASE4,CASE5 --dry-run
```

These are templates for a new reviewed run, not a request to rerun the finished
final evaluation. Freeze guards check runtime/data/settings, case counts, exact
dev overlap, manifest dates/hashes and repeat selection; they cannot certify
truth or semantic independence. Preserve run metadata, each output/score,
configuration, timing, usage and source references. Export full evidence with
`export-eval`; `export-traces` is a smaller content-free diagnostic, not a
replacement for per-case evidence. Final numeric constraints need no duplicate
160-answer human rating. If a model judge is ever introduced, the handout's
outside-human validation requirements apply; the current evidence uses no such judge.

## Memo-level measurement and its limits

```bash
python3 -m fincheck eval-memo /absolute/path/claims.json --gold /absolute/path/reference.json --report /absolute/path/report.json
```

This offline evaluator measures exact quotation coverage, optional labeled
metadata/qualifiers, and optional verdict/correction fields. The gold object
has a claims array with page and exact quote; memo_sha256 can bind it to the
source. Optional fields include company, metric, period, value, unit, claim_type,
qualifiers, expected_verdict, expected_status, verified_value, tolerance and
verified_unit. Supplied qualifiers must be substrings of the quote. Omit
--report for extraction-only measurement.

Duplicate extractions do not inflate coverage. Hash/revision mismatches fail.
Exact matches do not establish complete or atomic extraction or semantic
citation support; those need actual reviewed memo references. The existing
five-page synthetic fixture gave 5/5 exact claims, 4/4 historical checks and
1/1 forecast-review status on reused development outputs. It is not independent
real-memo acceptance or an OCR benchmark.

## Packaging and delivery

The author PDF is supplied separately. The technical packaging preflight uses
the saved actual-author F1 decisions and frozen numerical evidence:

```bash
python3 scripts/manage.py package --f1-review evals/results/f1_preselected_20261128/manually-reviewed-results.json --writeup /absolute/path/author-writeup.pdf --output /absolute/path/fincheck-submission.zip --dry-run
```

Remove --dry-run only after it passes. The archive includes source, public-data
index snapshot, results, author PDF, commit metadata and Git history export.
Credentials/history are scanned; private uploads and the untracked local
labeling-review note must stay out. The optional visual subpackage is included
as source but is not claimed as part of the earlier core accuracy measurement.
The old `package-submission` CLI is a stricter optional core-QA path; the
maintenance command does not require redundant human grades for all 160
programmatically scored numeric attempts.
