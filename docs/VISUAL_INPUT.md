# Image and scanned-page review

This optional extension reads PNG/JPEG images and selected PDF pages with
Gemini, shows editable readings beside the original page, and checks approved
annual company-wide numeric claims with the existing deterministic calculator.
It is a new development extension, separate from the frozen core evaluation.

## Start it

From the project folder, activate the existing environment and run:

```bash
source .venv/bin/activate
python3 -m fincheck_visual serve
```

Open http://127.0.0.1:8766/visual. The original PDF and offline tools are also
available at the server's home page. The existing `python3 -m fincheck serve`
entry point remains unchanged and does not include the visual extension.
The new server reads the same local `.env` and cached facts. No new dependency
or API key is needed. A configured model must support image input and JSON output.

1. Choose an image or PDF. For a PDF, enter one to three page numbers, such as
   `1` or `1,3`. Only those rendered pages are sent to Gemini.
2. Click **Read selected images**. Each selected page uses one logical vision
   call, with the existing adapter's bounded HTTP retries.
3. Use **Show source region** and compare the reading with the original image.
   Confirm the company, year, measure, literal number and unit. Correct mistakes
   in the fields, preserving any special scope qualifiers.
4. Select **I checked this number and its scope against the image**, then
   **Check selected readings**. Changes clear the affected checkbox. Python
   checks approved values against the cached facts with zero further model calls.
5. Open the saved report to read the result and external evidence. Reports
   describe the selected readings, not the completeness or truth of the image.

## Try the public development examples

Upload `evals/visual/demo-chart.png` or `evals/visual/demo-scanned-chart.pdf`.
Both contain the same clearly labeled synthetic chart: MSFT annual revenue
211.9 USD billions for FY2023 and 245.1 for FY2024. These rounded values match
the cached observations within the existing written-precision rule.
The scanned PDF has image content rather than a usable text layer.

You can also prepare a file without sending it to Gemini:

```bash
python3 -m fincheck_visual extract /absolute/path/chart.png --dry-run
```

For CLI extraction with the model, remove `--dry-run`; `--pages 1,3` and
`--context "Microsoft annual results"` are optional. Use the browser for editable
review and checking. `python3 -m fincheck_visual demo` creates new sample files.

## Supported scope and boundaries

- PNG/JPEG: at most 10 MiB and 20 megapixels. PDF: at most 20 MiB and 10 pages.
  Page previews are rendered to a maximum edge of 1,800 pixels. Small text can
  become unreadable; use a clearer image or crop when necessary.
- Printed chart labels, readable table cells and scanned text can be interpreted.
  This is vision-model reading, not a standalone local OCR engine. It needs the
  configured Gemini API; the later numeric check is offline.
- Descriptions are model interpretations, not exact PDF text quotations.
  Their bounding boxes and source hashes provide a review location, not proof
  that the reading is correct. The author must actually compare the pixels.
- Bar-height estimates and unclear readings are blocked from automatic checks.
  Forecasts, quarterly/segment figures, non-GAAP and other special qualifiers
  remain for separate review. Do not delete qualifiers merely to pass a gate.
- Checking still uses the current three-company snapshot. The image never
  becomes a trusted observation or evidence for its own numbers. Missing
  coverage produces insufficient evidence rather than an invented value.
- The server binds only to localhost, uses session-token/origin checks for
  writes, bounds uploads and only serves session-owned artifacts. This is not
  a new adversarial-security evaluation or a guarantee against malicious files.

## Saved records

Under `artifacts/local/visual-input-*`, the extension keeps the original bytes,
page images, `visual-document.json`, model events in `visual-trace.json`, and
editable readings in `visual-claims.json`. Image bytes are sent to Gemini but
are not duplicated as base64 in the trace. Images themselves remain on disk.
Traces keep the image hash, prompt, sanitized response, timing, usage and retries
where available. Existing redaction applies; inspect before sharing private files.

Each checked revision has `visual-reviewed-rN.json` and a matching
`visual-report-rN.json` / `.html`. Later edits do not overwrite older reports.
The ordinary saved-report history currently lists core numeric/PDF reports;
visual reports remain accessible through their session or local artifact folder.

## Evidence and evaluation status

Nine new automated tests exercise image/JPEG/PDF ingestion, size limits, source
tampering, explicit approval, stale revisions, missing coverage, blocked scope,
numeric checking and the adapter payload. The full suite passes 166 tests.
An isolated Chrome integration test uploaded the sample, displayed its region,
preserved multiline qualifiers, checked two readings, opened the report and
confirmed that editing clears approval. It replayed saved live output and made
no model call; it is a UI test, not an accuracy experiment.

Live development used seven logical requests in total. Initial responses had
numeric rather than string values and an invalid box shape. An over-constrained
schema then hit a provider limit. A simpler provider schema plus strict local
validation resolved the format problems. The final PNG and scanned-PDF requests
each recovered both expected labels. All development rounds, including errors,
are retained under `evals/results/visual_development_20261128`.

This is a two-format smoke test on one synthetic chart, not a representative
visual benchmark. No general OCR/chart accuracy, completeness, or added rubric
credit is claimed. The original `fincheck/*.py`, frozen data, core scores and
author F1 grades are unchanged. The earlier results do not evaluate this visual
front end. A broader visual evaluation would need separate reviewed fixtures
covering tables, blurry text, units, qualifiers and unlabeled charts before
making accuracy claims. Additional vision usage is outside the earlier $0.03
user billing snapshot.

Implementation references: [Google image input documentation](https://aistudio.google.com/docs/image-understanding)
and [Google structured-output documentation](https://aistudio.google.com/docs/structured-output).
