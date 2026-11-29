# Retrieval (F1)

Filing text is split into chunks and searched with one of five methods through
`PassageStore.search(query, company, year, source_type, k, method)`.

| Method | What it does |
| --- | --- |
| `keyword` | Counts matching query words; a simple retrieval reference. |
| `tfidf` | Cosine similarity of log-scaled TF-IDF vectors. |
| `bm25` | Okapi BM25, k1 = 1.5, b = 0.75. |
| `embedding` | Cosine similarity of Gemini `gemini-embedding-001` vectors (768 dimensions). |
| `hybrid` | Reciprocal rank fusion of `bm25` and `embedding`, k = 60. |

Company, fiscal year and source type filters are applied before ranking. The
agent uses `FINCHECK_RETRIEVER` from `.env` (default `keyword`). The recorded
final comparison explicitly selected embedding retrieval.

## Chunking

`prepare-data` merges consecutive paragraphs from the same document section
into chunks of about 300 words (at most 400). A table is always its own chunk
and is never split. A paragraph longer than 400 words is split at sentence
boundaries. Chunk IDs are a hash of the chunk text, so they stay the same
across rebuilds unless the source files or these sizes change.

## Embeddings

`python -m fincheck build-index` embeds every chunk once and caches the
vectors in `data/indexes/embeddings/`. Later runs embed only new text. The
command prints the API calls, tokens (as reported by Gemini) and list-price
cost. Embedding and hybrid search need `GEMINI_API_KEY`; without it they stop
with an error and never switch to another method.

## Development workflow

The existing author review is complete; these commands are for new development,
not instructions to repeat the finished grading.

1. `python -m fincheck prepare-data --include-sec`
2. `python -m fincheck build-index`
3. Review and edit `evals/retrieval/questions.jsonl` (see below).
4. `python -m fincheck label-retrieval --labeler "Your Name"`
5. `python -m fincheck eval-retrieval`
6. Compare answers with and without retrieval. See **Answer experiment** below.

`eval-retrieval` prints, per method, top-5 hit rate with a 95% Wilson
interval, MRR@5, recall@5 and per-query latency. For each pair of methods it
prints a paired bootstrap difference (1,000 resamples); an interval containing
zero is inconclusive. The full per-question output, including where each miss
ranked, is saved under `artifacts/local/<run>/retrieval.json`.

### The question set

The 25 development questions in `evals/retrieval/questions.jsonl` now have
reviewed labels: 23 positive-source questions and two with no relevant passage
in the indexed scope (rq-07 and rq-21). Original drafts preceded retrieval inspection. They cover all three companies, both
10-K filings and earnings releases, and four types:

- `lexical`: uses the filing's own wording (favours keyword methods)
- `paraphrase`: asks in different words (tests embeddings)
- `numeric`: asks for a specific number stated in text
- `table`: the answer is in a table

For new development questions, check: is it something a junior analyst would
ask, and is the fiscal year one that is in your index? Edit or replace
questions freely, and record your changes in `notes` and `author`.

### Labeling rules

`label-retrieval` shows, for each question, the top 8 chunks from every
available method in one pooled list, so no method gets an advantage. `g
<words>` searches all chunks for that company and year to find relevant text
no method returned.

- Mark a chunk relevant if it alone states the answer or the key fact needed.
- A chunk that only mentions the topic is not relevant.
- Mark every relevant chunk within the source type requested by the question.
  Use `f <number>` to read a complete candidate.
- Enter `n` if no chunk answers the question. Such questions are reported but
  not scored.
- The optional expected answer is a short reference for the answer experiment.

Labels store the index hash and the first words of each chosen chunk. If a
rebuild changes chunk IDs, `eval-retrieval` lists the affected questions as
label problems instead of counting them as misses; relabel them with
`label-retrieval --only <id>`.

Labels are made on development data. Questions inspected while choosing the
retrieval method are not held-out cases.

### Review newly retrieved passages

With document and query vectors cached, run:

```bash
python3 -m fincheck label-retrieval --review-new --cached-embeddings --labeler "Your Name"
```

This shows candidates beyond the existing lexical review in rank order. Enter
the numbers of relevant additions or `n` if none of the new candidates answers
the question. This mode saves the human review alongside the old labels. It
skips already reviewed pools on the next run. Use `q` to stop or
`--only rq-07` to revisit a single question. Then rerun the comparison:

```bash
python3 -m fincheck eval-retrieval --cached-embeddings
```

Both commands use the saved vectors. A missing vector stops the command with
an error.

### Answer experiment and recorded grades

The fresh 66-answer experiment is complete: 23 primary questions in each of
two conditions, plus two additional generations on five preselected questions.
Sonia supplied the actual binary grades. Current primary correctness is 10/23
without retrieval and 21/23 with retrieval. Written reasons were blank and
remain blank. No model judge or historical AI grades were substituted.
See [Evaluation](EVALUATION.md) and `evals/results/f1_preselected_20261128/`.

For future development, preview generation before spending:

```bash
python3 -m fincheck answer-sheet --method embedding --cached-embeddings --dry-run
python3 -m fincheck answer-sheet --method embedding --cached-embeddings
```

Each answer condition uses a fresh model call. The companion `.run.json` retains
answer text, source passages, usage, timing and failures. `--resume` continues
an interrupted sheet; it does not create an independent repeated generation.
Preselect repeated questions before their first run and keep repeats separate
from primary denominators. Review immutable answers against the reference and
evidence; accept equivalent wording, reject material errors or unsupported additions.
The older `score-answers` works on a sheet with both grade columns completed.
The fresh author import used `scripts/manage.py import-review` to validate
all original texts and preserve actual blank rationales. The stricter
`grade-review` CLI requires a written reason; do not invent human reasons to
make it pass. Existing labels and grades need no further action.

### Measurement boundaries

- Latency is wall time inside `search()`. For `embedding` and `hybrid` it
  includes the Gemini call that embeds the query, unless the query vector was
  already cached. `embedding_usage.cache_hits` in the saved output shows how
  many were.
- Embedding setup and text generation have separate resource costs. Use the
  dated prices and accounting limits in [Evaluation](EVALUATION.md); a warm
  cache does not imply zero lifetime embedding cost.
- The answer experiment uses manual grading only. No model grades answers.
