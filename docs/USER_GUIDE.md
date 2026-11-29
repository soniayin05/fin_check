# Using FinCheck

This guide covers the current local application and CLI. For measured results
read [Evaluation](EVALUATION.md); for the development history read
[Development](DEVELOPMENT.md). Source labels and the 66 F1 answer grades are
complete. The remaining author tasks are real-document acceptance, the report
and the live demo. [Evaluation](EVALUATION.md#packaging-and-delivery) includes
the technical packaging command.

## Setup and data

Use Python 3.10 or newer and the pinned `requirements.txt`. In a fresh clone:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
cp .env.example .env
```

Preserve an existing `.env`. Set `GEMINI_API_KEY` and, if needed,
`GEMINI_MODEL` there for live operations. Commands load this repository's
configuration without overriding existing environment variables. API quota
and charges depend on the account; there is no silent fake-model fallback.

The reviewed numeric snapshot is committed. Raw filings and the passage index
are local and ignored. A fresh clone needs the filing index for text retrieval:

```bash
python3 -m fincheck prepare-data
```

To prepare the broader three-company SEC archive, first set a name/contact in
`SEC_USER_AGENT`, then run `python3 -m fincheck prepare-data --include-sec`.
See [Data](DATA.md) before rebuilding or expanding sources. Rebuilding can
change a frozen snapshot, so preserve the evaluated versions for submission.

## Open the local application

```bash
source .venv/bin/activate
python3 -m fincheck.visual serve
```

Open http://127.0.0.1:8766 for all tools, or
http://127.0.0.1:8766/visual for image review. This optional server includes the
original numeric/PDF interface. `python3 -m fincheck serve` still opens only the
original interface at http://127.0.0.1:8765. Stop the server with Ctrl+C.

Servers bind to localhost, process one task at a time, and apply local session,
Host and Origin checks. This is a local prototype, not a hosted multi-user app.

## Check a number offline

Use **Check a number offline**. Enter ticker, fiscal year, operation, measure,
the literal value with its written precision, and unit. This form uses cached
observations with zero model calls; it does not interpret natural-language scope.

| Example | Fields | Expected result in the current snapshot |
| --- | --- | --- |
| Annual revenue | MSFT, 2024, fact, revenue, 245.1, USD billions | Supported; verified 245.122 |
| Incorrect revenue | MSFT, 2024, fact, revenue, 250.0, USD billions | Contradicted |
| Missing period | MSFT, 2031, fact, revenue, 300.0, USD billions | Insufficient evidence |
| Annual growth | MSFT, 2024, growth, revenue, 15.7, % | Supported; about 15.669962% |
| Operating margin | MSFT, 2024, ratio, operating_profit_margin, 44.6, % | Supported; about 44.644300% |

Malformed or incompatible inputs are errors, not factual verdicts. Forecasts,
segments, quarterly figures and adjusted measures need separate scope review.
Some listed ratios lack required data in particular companies/years.

CLI equivalents:

```bash
python3 -m fincheck verify-number --company MSFT --year 2024 --measure revenue --value 245.1 --unit USD_billions
python3 -m fincheck verify-number --company MSFT --year 2024 --operation ratio --measure operating_profit_margin --value 44.6 --unit %
```

## Check a natural-language claim

These commands use Gemini and can incur charges:

```bash
python3 -m fincheck check 'Microsoft revenue grew faster than operating cash flow in FY2024.'
python3 -m fincheck check-workflow 'Microsoft revenue was $245.1B in FY2024.' --method embedding
```

The first command runs the all-tools single agent; the second uses permission
scopes. Default ceilings are 12 tool attempts and 10 model turns per claim.
The model decides which tools to use; Python checks numerical outputs.
`--facts` selects a snapshot. [Architecture](ARCHITECTURE.md) explains the checks.

## Review a PDF memo

Under **PDF memo workflow**, upload an unencrypted PDF (up to ten pages and
20 MiB). Choose manual claim entry for offline work or Gemini extraction,
which sends page text to the configured API. Text extraction saves the original
PDF, page text and page images. It does not interpret image-only content.

Compare each quotation and its qualifiers with the page image. Use complete
source lines. Enter or correct the company, period, measure, literal value,
unit and operation, then save. Edits create a new revision and clear selection.
Select reviewed entries and confirm their scope before checking. Eligible
annual company-wide numeric entries can use **Cached numeric check (offline)**;
model-assisted modes handle interpretation through the single/scoped verifier.
Forecasts, unresolved scope and special accounting qualifiers stay for review.

Optional supplementary PDFs need an explicit company and year. Their passages
stay session-local and user-supplied; they do not become trusted numeric facts
or independent proof of the memo's assertions.

CLI workflow:

```bash
python3 -m fincheck demo-memo
python3 -m fincheck ingest-memo /absolute/path/memo.pdf
python3 -m fincheck extract-memo /absolute/path/memo.pdf --max-claims 12 --memo-model-budget 20
python3 -m fincheck check-memo /absolute/path/claims.json --dry-run
python3 -m fincheck check-memo /absolute/path/claims.json --approve-extracted --system multi --memo-model-budget 40 --memo-tool-budget 60
```

Use the actual paths printed by each command. `--approve-extracted` is your
confirmation after review, not automatic approval. Extraction and verification
have separate budgets; unrun claims remain visible after exhaustion. JSON/HTML
reports link quotations to pages and evidence, and an annotated PDF copy records
verdicts. An overall execution status does not certify complete extraction.

## Read an image, chart or scanned PDF page

At `/visual`, choose PNG/JPEG (up to 10 MiB and 20 megapixels) or PDF (up to
20 MiB and ten pages). Select one to three PDF pages. **Read selected images**
sends those rendered page images to Gemini. Each selected page is one logical
vision request with bounded provider retries. No new dependency or key is needed.

Compare every reading with **Show source region**. Correct its description,
visible labels, company, period, value and unit without dropping qualifiers.
Select **I checked this number and its scope against the image**, then
**Check selected readings**. Edits clear that checkbox. Approved eligible
numeric readings are checked offline with no additional model calls.

| Public synthetic example | Expected after confirming the correct reading |
| --- | --- |
| [Correct chart](../evals/visual/sample-correct.png) | Supported |
| [Incorrect number](../evals/visual/sample-incorrect.png) | Contradicted |
| [Missing year](../evals/visual/sample-missing-year.png) | Insufficient evidence |
| [No printed values](../evals/visual/sample-unlabeled.png) | No exact number should be guessed |
| [Scanned chart PDF](../evals/visual/demo-scanned-chart.pdf) | Read labels, review, then check |

The image is the object being checked, not trusted evidence. Descriptions and
boxes are model interpretations, not verbatim quotations or proof of accuracy.
Estimates, unclear values and special scopes remain for review. Only explicit
annual company-wide numbers can reach the cached checker. Preview edges are
bounded to 1,800 pixels; small text may need a clearer crop. Visual accuracy
has only small development smoke tests, not the formal core evaluation.

`python3 -m fincheck.visual extract /absolute/path/chart.png --dry-run` prepares
images without an API request. Remove `--dry-run` for CLI extraction; use
`--pages 1,3` and `--context "Microsoft annual results"` when appropriate.
`python3 -m fincheck.visual demo` creates synthetic examples. The API follows
[Google image input](https://aistudio.google.com/docs/image-understanding) and
[structured output](https://aistudio.google.com/docs/structured-output).

## Saved reports and traces

The **Saved reports** panel reopens the latest 100 valid numeric/PDF reports
without rerunning them. Results persist across restarts. Changed snapshots show
a notice; saved values are preserved. Only session-owned artifacts can be served.
The 20-session limit resets when the app restarts.

Visual sessions save original bytes, page images, `visual-document.json`,
`visual-trace.json` and `visual-claims.json` in `artifacts/local/visual-input-*`.
Each checked revision has `visual-reviewed-rN.json` and `visual-report-rN.html`
/ `.json`. Older reports stay unchanged. These reports are accessible from the
visual session or local folder, not the original history panel.

Core traces can be searched without new model calls:

```bash
python3 -m fincheck traces --trace-scope review
python3 -m fincheck traces --trace-tool calculate --trace-status incomplete
python3 -m fincheck export-traces
```

Trace outputs can contain source text and user inputs. Inspect/redact before
sharing. Keep `.env`, private uploads and unreviewed artifacts out of Git.
