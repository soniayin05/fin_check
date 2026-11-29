# F1 source-labeled answer comparison with preselected repeats

Sonia Yin supplied the completed 66-answer CSV on November 28, 2026 (local time).
The exact downloaded file is preserved as author-scores.csv; its SHA-256 and
question/condition/repeat identities are in manually-reviewed-results.json.
All immutable questions, references and answers were validated against the
original anonymous review key. No model judge or historical AI grades were used.
All 66 written-reason fields are blank. They remain blank; author judgments
must not be described as independently double-graded or individually justified.

Primary: 23 distinct questions, two answer conditions. No retrieval: 10/23
(43.5%, Wilson 95% CI 25.6–63.2%). With embedding retrieval: 21/23
(91.3%, CI 73.2–97.6%). Paired difference +47.8 percentage points
(bootstrap 95% CI +26.1 to +69.6, 1,000 resamples, seed 0).
Both correct: 9; retrieval-only: 12; no-retrieval-only: 1; neither: 1.
The primary denominator excludes repeat generations.

Preselected rq-01, rq-04, rq-09, rq-17, rq-23 each have three generations
per condition. Retrieval: 12/15 correct across this cohort; no retrieval: 6/15.
All five question/condition grade outcomes were stable across the three runs;
this does not establish stability on the other 18 questions or identical text.

By type (no retrieval → with retrieval): lexical 0/5 → 5/5; table 1/4 → 4/4;
numeric 4/5 → 5/5; paraphrase 5/9 → 7/9. Source-pooling development labels
and small categories limit generalization. This is a feature development
experiment, separate from the frozen 30-case core held-out test.

Generation timing: mean 0.973 → 1.019 seconds; p95 1.151 → 1.241 seconds.
These exclude retrieval preparation. Cache-aware estimated text resource cost
per answer is $0.000118 → $0.000706, separate from actual billed charges and
embedding setup cost. See generation-cost-latency.json for pricing/limitations.
Across primary and repeats: 66 logical model calls, 68,590 reported tokens.
Query/document vectors were cached; generated outputs were not cached.

Retrieval-condition failures scored by the author: rq-02 and rq-23.
Post-hoc assistant analysis, not supplied human rationales: rq-02 attributes
broader margin/expense changes specifically to gaming and compresses the
acquisition's contribution; rq-23 abstains despite the broader competition
reference. These observations do not overwrite human scores or prompts.

Reproduce the import offline with scripts/manage.py import-review, supplying
the original local review key and a new output path. Original per-generation
CSV/checkpoints and the preselected plan are retained. The public joined result
also restores question/condition/repeat identities for every decision.
