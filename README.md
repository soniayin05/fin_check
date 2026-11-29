# FinCheck

FinCheck checks financial claims against cached SEC observations and filing
evidence. Gemini chooses verification actions; Python checks numbers, periods,
units and citations. The local interface supports reviewed PDF claims, offline
numeric checks, and an optional image/scanned-page reader.

## Start here

| What you need | Document |
| --- | --- |
| Run the app, check claims, use PDF/images and reopen reports | [User guide](docs/USER_GUIDE.md) |
| Understand the agent roles, controller, tools and data flow | [Architecture](docs/ARCHITECTURE.md) |
| Inspect sources, coverage, ratios and recorded reconciliation | [Data](docs/DATA.md) |
| Understand search, embeddings, labels and retrieval commands | [Retrieval](docs/RETRIEVAL.md) |
| Read the protocol, current results, failures, cost and timing | [Evaluation](docs/EVALUATION.md) |
| Trace implementation stages and earlier inspected experiments | [Development](docs/DEVELOPMENT.md) |

These six guides replace the overlapping progress notes and old to-do lists.
Raw case inputs, outputs and scores remain in `evals/`; historical document
versions remain in Git history.

## Quick start

Python 3.10+ is required. PDF/image handling uses the pinned PyMuPDF dependency.
On a fresh clone:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
cp .env.example .env
python3 -m fincheck.visual serve
```

Preserve an existing `.env`. Set `GEMINI_API_KEY` there for live extraction and
verification; the offline numeric form needs no key. Open
http://127.0.0.1:8766 for all tools or http://127.0.0.1:8766/visual for images.
The original server remains available with `python3 -m fincheck serve` at port
8765. Servers are localhost-only. [User guide](docs/USER_GUIDE.md) explains
fresh filing/index preparation, approval and saved artifacts.

## CLI examples

The committed numeric snapshot works without downloading new data:

```bash
python3 -m fincheck verify-number --company MSFT --year 2024 --measure revenue --value 245.1 --unit USD_billions
```

For live natural-language checking, prepare the local filing index on a fresh
clone (`python3 -m fincheck prepare-data`) and configure the API key:

```bash
python3 -m fincheck check-workflow 'Microsoft revenue was $245.1B in FY2024.' --method embedding
```

Embedding search also needs prepared/cached vectors or provider access. See
[Retrieval](docs/RETRIEVAL.md). Model operations may incur usage; live commands
never silently substitute test models.

## Evaluation and recorded results

```bash
python3 -m unittest discover -s tests -v
python3 -m fincheck compare-systems --systems baseline,agent,multi,multi_serial --method embedding --dry-run
```

The tests and dry run make no model calls. Removing --dry-run starts a new
**development** comparison, not a replacement for the recorded final run.
Offline analysis of saved exports is also available:

```bash
python3 scripts/manage.py analyze evals/results/heldout_20261128
```

| Recorded comparison | Result |
| --- | --- |
| Frozen core, 30 cases per system | Fixed baseline 28/30; single agent 23/30; scoped batch 25/30; scoped serial 25/30 |
| New actual-author F1 answer grades | Without retrieval 10/23; embedding retrieval 21/23 |
| Fault tasks, combined planning/recovery policy | Enabled 14/15; disabled 0/15 |
| Batch versus serial review | Mean 5.94 versus 7.12 s; both 25/30, without established quality equivalence |
| Optional vision | Small development smoke/UI tests only; not measured by the core accuracy figures |

The fixed baseline was strongest on the core sample. Multi-agent accuracy gains
were inconclusive. Primary counts exclude preselected repeats. Complete outcomes,
uncertainty, costs and limits are in [Evaluation](docs/EVALUATION.md) and
`evals/results/`. Software tests are implementation checks, not model accuracy.

## Scope and credentials

Coverage follows the saved MSFT/AAPL/GOOGL snapshot. Forecasts, quarterly/segment
figures, adjusted metrics and ambiguous visual readings need separate review.
Permission and citation guards do not prove every interpretation or all security
properties. Images remain claims to check, not trusted financial observations.

`.env`, raw downloads, indexes, private uploads and unreviewed local artifacts
are ignored by Git. Never commit API keys or private documents. Reviewed public
results belong in `evals/results/`. No open-source license is selected for this
course project. Write the course report in your own words and be able to explain
submitted code, including AI-assisted work.

## Maintenance utilities

`scripts/manage.py` is the single offline maintenance entry point:

```bash
python3 scripts/manage.py --help
python3 scripts/manage.py analyze evals/results/heldout_20261128 --output /absolute/path/secondary-analysis.json
python3 scripts/manage.py package --help
python3 scripts/manage.py import-review --help
```

Analysis reuses saved model usage and timings without rescoring. Import-review
validates actual human judgments; the existing grades need no re-import. Package
checks the evaluated core, data and evidence before building a submission with
the author's PDF. [Evaluation](docs/EVALUATION.md#packaging-and-delivery) gives
the packaging command. `python3 -m fincheck.visual demo` generates visual
examples without another standalone script.
