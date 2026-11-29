# Final report writing guide

Write the submitted PDF in your own words. This is the current writing plan,
not a finished student report. The core has a six-page solo limit, followed
by at most one page per claimed feature. F1, F3, F4 and F7 have 40 possible
raw points, awarded against evidence rather than implementation alone.
Detailed statistics can go in an appendix. All current figures, intervals,
repeat spreads, cost breakdowns and evidence paths are in [Evaluation](EVALUATION.md).

## Core report: use this order

| Section | Suggested space | What to write |
| --- | --- | --- |
| 1. Task and success criterion | Half a page | Who would use FinCheck, claim/PDF inputs, verdict/evidence outputs and one concrete example. Define completed correctness and separate execution failure from missing evidence. |
| 2. Design and data/tool flow | One and a half pages | Diagram, external sources, model decisions versus Python arithmetic, permission scopes, shared budgets, review and stopping. Mention the new visual front end separately. |
| 3. Evaluation protocol and evidence | One and a half pages | Separate dev/test, design freeze, reference provenance, fair baseline, scoring, primary runs/repeats and uncertainty. Show the core result table. |
| 4. Failures, cost and latency | One and a half pages | Named causes, representative examples, actual versus estimated spending, timing boundaries and optimization. |
| 5. Limitations and next steps | Half a page | Three-company/snapshot coverage, small samples, single-author grading, semantic limits and separate future validation. |

This allocation leaves some room within six pages for captions and formatting.
Use [Architecture](ARCHITECTURE.md) for the diagram and [Data](DATA.md) for
source provenance. Avoid turning the report into a chronological coding diary;
[Development](DEVELOPMENT.md) keeps that history separately.

## Material for each core section

**Task.** A claim of MSFT FY2024 revenue of $245.1 billion matches the cached
$245.122 billion at the written precision; $250.0 billion does not. Missing
years need insufficient evidence, while a timeout/budget failure is incomplete
or error. Success includes company, period, units, correct numbers and valid
cited evidence. The memo is the object being checked, not proof of its claims.

**Design.** Show claim → plan → retrieve/calculate → draft → original-evidence
review → controller output, with bounded repairs and a stop exit. SEC Company
Facts and archived filings provide external data. Gemini chooses actions;
Python calculates and validates. The same Gemini model can serve different
roles because permissions and contexts define the split. The reviewer cannot
search or finalize; the controller copies an approved result. The optional
image reader requires pixel review and was added after the formal evaluation.
The earlier accuracy figures do not evaluate its visual understanding.

**Evaluation.** Thirty AI-assisted claims were authored after design freeze
and their reference labels confirmed by Sonia before model outcomes. The test
contains 12 facts, six growth claims, three ratios, six filing/headcount claims
and three missing-coverage claims. Four systems share data and ceilings of
12 tool attempts and 10 model turns. Use the recorded model alias/run date,
configuration and retry policy. Expected answers stayed in the scorer.
One primary attempt per case/system gives 120 primary attempts; five cases
preselected for three total runs add 40, kept outside primary denominators.
Report counts/Wilson intervals and paired-bootstrap differences; intervals
containing zero are inconclusive. Programmatic task checks and actual-author
F1 grades are different grading methods. There is no evaluation model judge.

**Failures and efficiency.** The fixed baseline passed 28/30; single agent
23/30; scoped batch/serial each 25/30. The strongest simple alternative won
this sample. Correct calculations sometimes could not be finalized because
of schema loops. Other failures involved ratio routing, employee/calculation
confusion, blocked wrong-year fallback, and shared-budget exhaustion.
Ten representative claim IDs and their records are listed in Evaluation.
Keep failed attempts; a safe stop is not a passed task.

Include mean and sample p95 time, repeat variability, dated token-resource
cost estimates and the reported $0.03 November 1–28 billing snapshot. Update
actual spending if later charges appear; that snapshot preceded additional
vision usage. Core timing includes retries/rate waits but excludes initial
loading and trace serialization. F1 generation timing excludes retrieval
preparation. Cached embeddings have separate setup resources; exact allocation
is unavailable. Do not sum overlapping trace spans as wall time.

**Limitations.** The case set is small and template-heavy, with three companies
and bounded periods. References were not externally audited. F1 judgments
were made by one author, with no written rationales and no inter-rater check.
Permission checks do not establish complete adversarial security. Real-memo
coverage and general visual accuracy remain unestablished. Any runtime fixes
based on final failures need a fresh held-out set before a new final claim.

## Feature sections: at most one page each

| Feature | Explain and measure | End with the parts claimed and evidence |
| --- | --- | --- |
| F1: retrieval (10) | Chunking, persistent filtered index, hybrid ranking; TF-IDF/BM25/embedding hit@5; answers with/without retrieval; up to three failure/boundary categories plus cost/timing. Current primary author grades: 10/23 → 21/23. | Implementation 2, Architecture 2, Evaluation 4, Analysis 2. [Retrieval](RETRIEVAL.md); retrieval section of `evals/results/retrieval_answers_20261128.json`; new author-grade folder `evals/results/f1_preselected_20261128/`. |
| F3: coordination (12) | Different permitted tools, controller/shared state, handoffs, stopping and worker failure. Compare all-tools single versus scoped workflow on all 30 cases. Explain final-013 (helped), final-019 (hurt), final-022 (helped). Accuracy advantage is inconclusive. | Implementation 3, Architecture 3, Evaluation 4, Analysis 2. `fincheck/workflow.py`; `evals/results/heldout_20261128/`; worker/fault traces. |
| F4: planning/recovery (10) | Plan before acting, replan, safe retries/backoff. Fifteen distinct faults, five per category; both policies reached all injections. 14/15 versus 0/15 task success measures the combined policy. Tool availability recovered 15/15 but completion was 14/15. Explain recovered fault-08 and unrecovered task fault-06. | Implementation 2, Architecture 3, Evaluation 3, Analysis 2. `evals/faults/cases.jsonl`; `evals/results/development_faults_20261128/`, including summary, diagnostics, costs and concrete traces. |
| F7: observability (8) | Model/tool records, redaction and trace search; diagnose repeated original reads; batch-versus-serial comparison on all 30 cases. Mean 7.12 → 5.94 s, p95 about 10.1 s in both; no demonstrated quality equivalence or substantial cost saving. Include scope cost/span breakdowns. | Implementation 2, Architecture 2, Evaluation 2, Analysis 2. `fincheck/trace_tools.py`; core `step-breakdown.json`, `report-scope-costs.json`, `latency-contrast.json` and saved outcomes. |

Do not claim points as already awarded. Fair negative results can still be
explained against the feature rubric. Do not claim F6 just because the agent
has permissions, or add visual accuracy credit from a two-format smoke test.

## Appendix and final delivery

Use Evaluation's tables for paired counts/intervals, repeat spreads, retrieval
metrics and per-scope costs. Keep essential conclusions and representative
failures in the main report. Link to complete per-case evidence rather than
pasting huge JSON blocks. The core 30 cases, F1's 23 positive-source questions
and 15 injected faults have different denominators. Do not combine them or
report 166 passing software tests as financial-answer accuracy. Use the new
21/23 actual-author retrieval answer rate, not historical AI-assisted scores.

Record the exact final submission commit and distinguish it from core evaluation
commit `5cc3bbc` and design freeze `07d1815`. Explain AI assistance honestly;
the author confirmed references and supplied actual binary F1 grades. Include
actual spending and note unavailable allocations. No relabeling or duplicate
human grading of all 160 numerical core attempts is required.

After the author-written PDF exists, from the project root:

```bash
python3 scripts/build_submission.py --f1-review evals/results/f1_preselected_20261128/manually-reviewed-results.json --writeup /absolute/path/author-writeup.pdf --output /absolute/path/fincheck-submission.zip --dry-run
```

Remove --dry-run after preflight succeeds. The package includes source/results,
PDF, commit metadata and Git history. Inspect credentials/history and private
uploads; keep the local labeling-review note untracked and out of submission.
The older `package-submission` CLI is an optional stricter manual-QA path,
not a requirement to fabricate redundant numerical human grades.

The handout's final deadline is December 1, 2026; the private demo is December 2.
Prepare to run a fresh real task, find its output/evidence/trace, explain the
code and discuss failures. A saved success or a recording does not replace
live reruns and understanding. Real-document/visual acceptance and your own
report writing remain author work; their completion is not implied by tests.
