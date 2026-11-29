# Final evaluation evidence

The completed core evaluation is in `heldout_20261128/`; the new actual-author
F1 answer grades are in `f1_preselected_20261128/`. Start with
`docs/FINAL_REPORT_GUIDE.md` for the current writing plan and evidence tables.

Historical development records below include interrupted and failed attempts.
They are retained for provenance and must not replace the current final figures.
Public per-case exports are committed; private uploads remain under ignored
`artifacts/local/`.

November 28 F1 development retrieval and answer results are in `retrieval_answers_20261128.json`. Answer grades were AI-assisted and user-confirmed, including the explicit rq-25 correction. They are not independent human judgments. Raw answers/checkpoints stay local; input hashes identify the evaluated versions.

`comparison_20261128.json` records all 36 attempts of the embedding-based baseline/agent/multi development comparison (10/12 each), including failure categories, timings and original trace hashes. This is a development rerun, not a held-out result.

`development_scope_20261128/` includes all 48 per-attempt outputs and event traces from the company/year-guard and batched-review development comparison. These public-filing development artifacts are not held-out performance. A separate blank manual review sheet is kept locally; no author judgments have been fabricated.

`development_faults_20261128/` records all 50 attempts of the 15-fault comparison plus preselected repeats. Planned recovery passed 14/15 primary cases, disabled policy 0/15; both reached every primary injection. Fault-06 failed all three planned runs and fault-11 passed two of three; repeats remain outside primary denominators.

`heldout_20261128/` is the completed frozen evaluation: 30 primary cases for
four systems plus 40 preselected additional runs. It includes full inputs,
outputs, events, scores, configuration, timing/usage, paired statistics, failure
analysis, postprocessed price estimates and an attributed user billing snapshot.
These are programmatic task scores, not human ratings of all generated prose.
F1's 66 actual author binary grades are archived separately: primary 10/23 without retrieval and 21/23 with retrieval. Written rationales were omitted and remain blank.

Recompute secondary cost/latency diagnostics offline with
`python3 scripts/analyze_export.py evals/results/heldout_20261128`.
This does not call models, rerun tests, or replace any original primary score.
