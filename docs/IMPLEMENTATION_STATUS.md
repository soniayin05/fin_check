# Implementation stages

Status as of November 28, 2026. The active GitHub checkout on Sonia's Mac is
`/Users/soniayin/Desktop/CIS 1990 Final Project/fin_check`. The containing folder
has an older checkout with separate Git state and configuration.

| Stage | Status | Remaining acceptance work |
| --- | --- | --- |
| SEC data | Pipeline and 546-row snapshot merged; 15 FY2024 core observations manually reconciled | Broader reconciliation; verify annual earnings-release selection |
| Retrieval | Five methods implemented; 23 AI-assisted labels confirmed by Sonia; preliminary keyword/TF-IDF/BM25 comparison run | Independent held-out validation; F1 pooling and answer experiment completed November 28 (see FINALIZATION.md) |
| Numeric agent tools | Merged into main | Broader claim interpretation evaluation |
| Baseline and evaluation runner | Implemented: fixed baseline, shared scoring, repetitions, traces/statistics; full development batch recorded | Review 12 new variants and preselect repetitions; final frozen/held-out evaluation later |
| Memo workflow | Implemented: PDF text/page images, exact-quote extraction, approval/qualifier gates, shared checking budgets, JSON/HTML report | Independently annotated multi-page memos, extraction coverage/atomicity/qualifier evaluation, scans/charts/OCR |
| Reviewer workflow | Implemented: capability permissions, original-source reads, shared budgets/repairs; full development comparison recorded | Review gold and complete the final frozen evaluation; development results do not show a multi-agent advantage |
| Recovery and observability experiments | Implemented: fifteen faults, recovery policy, case/scope/tool trace search and redacted export; full fault and prefetch contrast recorded | Final reporting; observed call reduction did not establish latency or quality gains |
| Local interface | Implemented: PDF upload, claim approval, single/scoped checking, supplementary sources and annotated PDF | User acceptance/visual review and independent memo evaluation |
| Offline mode and report history | Implemented: cached fact/growth/ratio form, persisted JSON/HTML, snapshot notices and safe reopening of memo/source pages; 145 tests and isolated-browser checks pass | Independent memo-level labels and UI acceptance; manual claim editor implemented |
| Final evaluation and delivery | Freeze and guarded held-out commands implemented; final evaluation pending | Independently reviewed gold, final freeze, held-out run, interface/demo and write-up |

November 27 evidence is documented in `docs/DEVELOPMENT_2026-11-27.md`.
November 28 progress and planned acceptance stages are in `docs/PROGRESS_2026-11-28.md`.
The full initial comparison passed baseline 10/12, single agent 8/12 and scoped
workflow 7/12; later fixes and targeted reruns are kept separately. The fault
batch passed 11/15 with planning/recovery and 0/15 with both disabled. Three
injections were not reached because of execution failures and are not reported
as recoveries. These are inspected development runs, not held-out credit.

## Numeric tool stage

- `get_financial_fact` returns the observation, reporting period and source.
- `calculate` checks numeric equalities using `fact`, `growth` or `ratio` and
  reuses the existing ratio functions. A numeric literal must occur in the original
  claim. Units are explicit and rounding tolerance comes from written precision.
- `compare_growth` retains the original comparison interface. Metric names accept
  capitalization/spacing aliases. Unknown names are tool errors.
- Each numeric check returns a run-local `calc_id`. `submit_verdict` validates that
  ID, its verdict and cited sources. Final values and explanation are copied from
  the Python result. Original growth-comparison clients remain compatible.
- Optional ratio inputs catch missing observations specifically. Conflicts and
  invalid observations cannot become assumed zeros. Ratio inputs must have matching
  fiscal periods and expected units. USD_millions is converted before calculation.
- Checks relying on substituted zero inputs or approximate D&A yield insufficient
  evidence. The underlying ratio CLI still exposes its assumptions for inspection.
- `check`, `ratio` and `verify-number` use SEC facts when the snapshot exists.
  Sample-based demos/development checks keep their fixed default. Every selection
  can be overridden with `--facts`.

## Validation recorded during this stage

The 68 tests present at the start passed. The stage adds regression checks for
numeric equality, unit conversion, precision, calc IDs, citations, metric errors,
ratio input conflicts, and the normal CLI entry point. Scripted model checks are
protocol tests.

Live development smoke attempts against the existing local SEC snapshot:

| Claim | Observed result |
| --- | --- |
| Microsoft FY2024 revenue was $245.1B | supported; verified 245.122B |
| Microsoft FY2024 revenue was $250B | contradicted; verified 245.122B |
| Apple FY2024 diluted EPS was $6.08 | supported; verified 6.08 USD/share |
| Microsoft FY2024 operating margin was 44.6% | initial six-turn smoke budget exhausted after a correct calculation; passed on rerun with explicit ratio guidance and the normal ten-turn budget, verified 44.64429957% |

The first network attempt failed inside the sandbox. Live traces, including the
failed/incomplete attempts, are retained under ignored `artifacts/local/`.
These few development attempts do not establish a final accuracy rate.

The earlier numeric smoke used configuration from the containing folder. Keep
model configuration in the active checkout's `.env` for ordinary CLI runs.
`verify-number` and comparison dry runs work without model access.

## Next stage

Exercise `docs/WORKFLOW.md` and review claims against page images. Evaluate
coverage on independently annotated memos. The final frozen held-out comparison remains pending. The embedding/hybrid candidate review and answer experiment are complete. Keep gold out of
model/tool inputs; original sample development cases stay separate.
Budget exhaustion yields `incomplete`; completed missing-evidence checks can
yield `insufficient_evidence`.

## Rubric execution update

Explicit company/FY guards now apply to baseline, single agent and the scoped workflow. The reviewer can batch required original-evidence reads without gaining search/write/finalize permissions. The 12-case development comparison recorded baseline/agent/batched multi 11/12 each and serial multi 10/12. Mean batched/serial time was 5.17/6.19 seconds; paired accuracy difference remained inconclusive. Full per-attempt evidence is in evals/results/development_scope_20261128. Author-manual scoring/export, frozen held-out preflight and guarded submission packaging are implemented; final independent test outcomes and actual author review are still pending.

## Frozen evaluation completed

The 30-reference held-out set was confirmed by Sonia in chat before the first
model outcome. All 160 scheduled attempts completed: 120 primary plus 40
preselected additional runs. Frozen programmatic pass counts were baseline
28/30, single agent 23/30, batched scoped workflow 25/30 and serial workflow
25/30. Full evidence and interpretation are in FINAL_EVALUATION_2026-11-28.md
and evals/results/heldout_20261128. No code/prompt/gold changes or replacement
primary runs followed outcome inspection. F1's 66 new generated answers now have actual author binary grades: primary 10/23 without retrieval and 21/23 with retrieval. Written reasons were blank; own-word write-up and live demo remain.
