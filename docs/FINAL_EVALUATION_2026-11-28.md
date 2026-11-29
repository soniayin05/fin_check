# Final frozen evaluation: evidence notes

These are technical evidence notes for the author's own write-up, not a claim
that the report, human answer grading or private demo has been completed.
Run ID: `comparison-20261129T002453900673Z` (UTC; November 28 in America/Cancun).
Evaluation source commit: `5cc3bbc`; design freeze: `07d1815` runtime/data/config.
Results-only commits follow without changing the evaluated runtime.

After these evaluations, an optional `fincheck_visual` package was developed
for reviewed image/scanned-page inputs. Its evidence and limits are separate in
VISUAL_INPUT.md. Original `fincheck/*.py`, numerical snapshots, final case grades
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

`python3 scripts/analyze_export.py evals/results/heldout_20261128` recomputes
cache-aware text resource estimates and supplementary paired mean latency from
saved event exports, with no model calls or score changes. Post-evaluation
analysis/packaging utilities were added separately from the unchanged evaluated
fincheck runtime. Source-reference confirmation is recorded; mandatory human
answer grading applies to F1's open-ended answers, not duplicate manual grading
of all programmatically checked numerical core attempts. Use
scripts/build_submission.py after actual F1 grades and the author's PDF exist.
