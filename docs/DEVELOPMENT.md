# Development record

This is the single record of implementation stages and inspected experiments.
For current instructions use [User guide](USER_GUIDE.md). For final results use
[Evaluation](EVALUATION.md). Historical development scores below are not pooled
with the frozen test set or substituted for its failed attempts.

## Current state

The project has a three-company financial snapshot, five retrieval methods,
Python numeric verification, fixed/single/scoped policies, a PDF review flow,
offline checks/history, bounded recovery and searchable traces. The frozen
core evaluation and 66 actual-author F1 grades are complete. Optional visual
reading was added afterward in a separate package. There are 166 passing
software tests; these are not 166 scored financial answers.

Remaining author work: try a real document, write the PDF in the author's own
words, update actual spending if later charges appear, package the submission
and prepare the live demo. Source tagging and F1 binary grading need no repeat.
Broader independently reviewed memo/visual accuracy remains unestablished.

## Implementation stages

| Stage | What changed | Evidence or remaining boundary |
| --- | --- | --- |
| Initial prototype/check-in | One Gemini agent planned a Microsoft claim, used controlled tools and saved traces. Filing ingestion and keyword search were added. | Three original cases in `evals/dev/claims.jsonl`; correlated development examples, not the final test set. |
| Data pipeline | Cached SEC Company Facts, 10-Ks and earnings releases; normalized dates/units/accessions; added financial ratios. | 546-observation snapshot. Sonia reconciled 15 FY2024 values on November 23; the recorded scope/hashes are in [Data](DATA.md). |
| Numeric tools | Fact/growth/ratio operations, written-precision tolerance, run-local calculation IDs and citation checks. | Correct arithmetic cannot be accepted with wrong scope or invalid source IDs. |
| Retrieval | Saved filtered passage index, TF-IDF/BM25/embedding/hybrid methods and pooled labeling. | Twenty-three positive-source questions plus two no-relevant-passage labels; current results in [Evaluation](EVALUATION.md). |
| Scoped workflow | Separate planning/evidence/review contexts and enforced permissions, shared budgets and bounded repair. | Same model can serve all roles. This is not a completed adversarial-security study. |
| Product flow | PDF text/page images, exact quotes, revision-aware manual editor, reports/annotations; offline numeric checks and saved history. | Reused synthetic memo checks do not establish real-memo extraction accuracy. |
| Scope and review optimization | Company/FY argument guards and required-original batch reading. | Controlled development comparison preceded the final freeze. |
| Freeze and final evaluation | New author-confirmed references, four-system 30-case run, preselected repetitions and full exports. | Core numerical scores use the frozen checker; author open-ended answer grades are separate. |
| Optional vision | Images/scanned PDF pages, editable labeled readings, source-region display and offline checking after explicit review. | Separate `fincheck/visual/` package; only small synthetic development tests, not core accuracy results. |

## Versioned inspected experiments

| Experiment | Outcomes | Interpretation and evidence |
| --- | --- | --- |
| November 27 core development, commit `ead0f6e` | Baseline 10/12; single 8/12; scoped 7/12 | Keyword retrieval, shared 12-tool/10-turn ceilings, 2.1 s request spacing. All paired accuracy intervals included zero. `evals/results/development_20261127.json`. |
| November 27 redundant-fact-tool contrast | Fact lookup offered 9/12; omitted 8/12; tool calls 75 to 65; mean time 16.40 to 20.70 s | Fewer calls did not establish a speed/quality gain. The original status-only quota flag issue did not erase retained attempts. Same development artifact. |
| November 27 fault batch | Planning/recovery 11/15, disabled 0/15; injections reached 14/15 and 13/15 respectively | API/worker failures before injection are not recoveries. The later fully injected experiment is separate. Same development artifact. |
| November 28 embedding-based development | Baseline/single/scoped 10/12 each | `evals/results/comparison_20261128.json`; not held-out evidence. |
| November 28 scope/batch development | Baseline/single/batch 11/12 each; serial 10/12; batch/serial mean 5.17/6.19 s | 48 complete attempt records in `evals/results/development_scope_20261128/`. Used before the freeze. |
| November 28 completed fault comparison | Planning/recovery 14/15; disabled 0/15; both reached all primary faults | 50 attempts including preselected repeats. `evals/results/development_faults_20261128/`. Tool availability recovered in 15/15 planned tasks, but completed success was 14/15. |
| Historical F1 answers | Earlier AI-assisted/user-confirmed answer scores were retained for provenance | They were not imported as actual human ratings. The new 66-answer author review supersedes these for current correctness reporting. |

Earlier bugs included a lost numeric-citation handoff, wrong-year fallback,
confusing single-metric growth with two-metric comparisons, and redundant
prefetch work. Fixes and targeted reruns stayed development evidence; they did
not replace failures in an earlier full batch. Detailed trace hashes and
versioned outcomes remain in the saved JSON and Git history, not duplicated
across progress documents.

## Freeze, final results and provenance

The runtime/data/configuration design freeze is `07d1815`; the core evaluation
source commit is `5cc3bbc`. Thirty new AI-assisted reference drafts were made
after the freeze and confirmed by Sonia before primary outcomes. All 160
scheduled attempts were preserved: 120 primary plus 40 extra repeats. Counts
are baseline 28/30, single 23/30, scoped batch 25/30 and scoped serial 25/30.
The fixed baseline was strongest. Coordination did not show a statistically
established accuracy advantage; batching reduced mean latency.

Sonia then returned 66 fresh F1 binary grades. Primary answer correctness is
10/23 without retrieval and 21/23 with retrieval. All written reasons were
blank and remain blank. No outside grader or model judge is claimed.
Current numbers, intervals and limits are in [Evaluation](EVALUATION.md), with
raw records in `evals/results/heldout_20261128/` and
`evals/results/f1_preselected_20261128/`.

Post-evaluation documentation, exports, scope-cost aggregation and packaging
utilities reuse saved outcomes without changing evaluated code, source gold
or primary scores. Subsequent outcome inspection for analysis/report writing
is not hidden; no tuned rerun was substituted for a primary attempt. A future
runtime fix based on these failures needs new test inputs before claiming a
new held-out improvement.

## Optional visual development

The visual extension was implemented in `249a0b3`, outside frozen `fincheck/`.
Seven logical live requests were used while developing it: two revealed
numeric-JSON/box-format problems, two hit an over-constrained provider schema,
one diagnosed that schema limit, and the last two read both expected printed
values from one synthetic chart in PNG and scanned-PDF formats. The simplified
provider schema keeps strict local precision/shape checks. Failed attempts are
retained in `evals/results/visual_development_20261128/`.

Nine visual contract tests cover ingestion, limits, source tampering, approval,
stale revisions, missing data, scope gates and offline numeric checking. An
isolated Chrome test replayed the successful live response to exercise upload,
region display, approval, multiline qualifiers, report opening and clearing
approval after edits. It made no additional model call and is not an accuracy
benchmark. The new sample kit in `evals/visual/` includes correct, incorrect,
missing-year and unlabeled charts; expected numeric outcomes were checked
against the snapshot, but the new samples are not all live vision evaluations.

## Documentation consolidation

This file replaces the separate dated development/progress notes, check-in
instructions, implementation-stage log and old roadmap. Old finalization and
review to-do lists were consolidated or removed. The author-facing report guide
is a separate local PDF, not repository documentation. Baseline,
workflow and rubric plans were consolidated into Architecture and Evaluation.
Manual data reconciliation remains in Data, including its original review
scope, accession references and hashes. Visual/PDF/offline instructions are
in User guide. The six current documents are indexed in the repository README.
Superseded text remains recoverable from Git history; no raw evaluation artifact,
manual grade or source snapshot was deleted during this cleanup.

## Package and script cleanup

Optional visual reading now lives at `fincheck/visual/`, launched with
`python3 -m fincheck.visual serve`. Its old separate top-level package was
removed. The frozen top-level `fincheck/*.py` files and numerical evaluation
artifacts were not edited. This move does not add visual evidence to the
earlier core evaluation. The visual CLI resolves the same project root and
configuration as before.

The four maintenance/example scripts were consolidated. Analysis, packaging
and actual-author score import are subcommands of `scripts/manage.py`. Visual
sample generation belongs to `fincheck/visual/examples.py` and the visual demo
command. Obsolete standalone script files and their empty package marker were
removed. Tests follow the new imports; existing scores are not regenerated.
