# Data and source reconciliation

`python -m fincheck prepare-data --include-sec` builds everything below for
Microsoft, Alphabet and Apple. Downloads are cached in `data/raw/`; a cached
file is never fetched again, so `data/raw/manifest.json` pins what was used.

| Output | Content | Source |
| --- | --- | --- |
| `data/facts/observations.json` | Annual numbers for the last five fiscal years, mapped line items per company | SEC Company Facts (XBRL) |
| `data/facts/coverage.json` | Which line item was found under which XBRL tag, per company and year | derived |
| `data/indexes/passages.json` | Text passages with company, fiscal year, source type and 10-K section | 10-K filings, earnings releases (8-K Exhibit 99.1), the FY2024 Microsoft annual report page |

## Setup

SEC requires automated requests to declare a contact. In `.env`:

```
SEC_USER_AGENT=FinCheck Your Name your.email@university.edu
```

Then:

```bash
python -m fincheck prepare-data --include-sec
python -m fincheck facts-report --company MSFT --year 2024
python -m fincheck ratio --facts data/facts/observations.json --company MSFT --year 2024
python -m fincheck ratio --facts data/facts/observations.json --company AAPL --year 2024 --ratio roe
python -m fincheck search "risk factors competition" --company GOOGL --year 2024 --source-type 10-K
```

## Line items and ratios

`fincheck/facts.py` maps supported base line items to candidate XBRL tags. `fincheck/ratios.py`
computes ratios 1-41 of the CFA Program Financial Ratio List from them, plus
EBITDA, free cash flow, net debt and a few other common measures. A ratio is
never stored; it is recomputed from observations, and the result lists the
formula, every observation used, and each assumption.

Rules that matter when reading results:

- USD values are whole dollars, not millions.
- A fiscal year is identified by its exact start and end dates. The `fy` field
  in Company Facts is ignored because it is the fiscal year of the filing.
- "Average" balances use this and the prior fiscal year-end, so the earliest
  loaded year has no average-based ratios.
- A missing required input gives `insufficient_evidence`. It means missing
  from the loaded data, not absent from public filings.
- An optional component that is missing (for example commercial paper inside
  total debt) is treated as zero and listed under `assumptions`.

## Reviewing or expanding a snapshot

The tested snapshot contains 546 normalized observations for MSFT, AAPL and
GOOGL. Fifteen FY2024 observations were manually reconciled, as recorded below;
this does not verify every row, ratio or period. Rebuilding may change the
frozen dataset/index and must not silently replace the evaluated versions.

For new data, inspect the coverage table (`--` means no matching observation),
review `problems` for missing filings/releases, and compare core values against
original annual statements. Preserve URLs, accession numbers, periods and
source hashes. The same-author 10-K and earnings release are different
documents, not independent corroboration of every claim.

Additional tickers are opt-in:

```bash
python3 -m fincheck prepare-data --include-sec --tickers NVDA,AMZN
```

The three defaults remain included. Added issuers require tag coverage and
manual reconciliation; the option does not prove they have been loaded or
validated. Keep the same universe on rebuilds. Foreign/private issuers and
custom tags may not fit the supported US-GAAP normalization.

## Known gaps in the SEC data (checked 2026-11-18)

| Gap | Effect | Handling |
| --- | --- | --- |
| Microsoft tags its "Depreciation, amortization, and other" line with a custom tag | No direct D&A value | D&A = depreciation + intangible amortization + finance lease amortization (FY2024: 21.8 vs 22.3 billion reported); stated as an assumption |
| Alphabet tags only depreciation | No combined D&A value | Same fallback; Alphabet's depreciation equals its cash-flow line |
| Apple has not tagged interest expense since FY2024 | EBIT-based ratios (ROIC, interest coverage, EBIT margin, interest burden, FCFF) are insufficient evidence for Apple FY2024 onward | Not approximated |
| Alphabet stopped reporting inventory after FY2022 | Inventory turnover, DOH, payables turnover and cash conversion cycle are insufficient evidence for Alphabet FY2023 onward | Not approximated |
| Alphabet long-term debt (non-current) is untagged before FY2023 | Debt-based averages for Alphabet FY2023 lack the prior year | The older tag includes finance leases, so it is not mixed in |
| No company has preferred stock or "short-term borrowings" | None | Treated as zero and stated as an assumption |

## Not covered

- Segment figures (Azure, iPhone, Google Cloud). Company Facts has only
  company-wide values; check segment claims against filing text.
- Valuation multiples such as P/E or EV/EBITDA. They need a market price,
  which no filing contains.
- Adjusted or non-GAAP measures as defined by each company.
- Quarterly periods.

## Recorded manual reconciliation

Review date: 2026-11-23
Method: Manual comparison of normalized SEC Company Facts observations
against the FY2024 columns in locally cached 10-K filings.

### Review scope

This review covers 15 observations: revenue, net income, total assets,
operating cash flow, and diluted EPS for Microsoft, Apple, and Alphabet
in FY2024.

The reviewer confirmed that these values matched the filing figures
after accounting for reporting units. Other observations and fiscal
years are outside this review.

### Results

Monetary amounts below are in millions of USD.
Diluted EPS is in USD per share.
The observations JSON stores monetary amounts in whole USD.

| Company | Revenue | Net income | Total assets | Operating cash flow | Diluted EPS | Result |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| MSFT | 245,122 | 88,136 | 512,163 | 118,548 | 11.80 | Matched |
| AAPL | 391,035 | 93,736 | 364,980 | 118,254 | 6.08 | Matched |
| GOOGL | 350,018 | 100,118 | 450,256 | 125,299 | 8.04 | Matched |

### Fiscal periods

| Company | Fiscal year start | Fiscal year end |
| --- | --- | --- |
| MSFT | 2023-07-01 | 2024-06-30 |
| AAPL | 2023-10-01 | 2024-09-28 |
| GOOGL | 2024-01-01 | 2024-12-31 |

Revenue, net income, operating cash flow, and diluted EPS refer to
the full fiscal year. Total assets refer to the fiscal year-end date.

### Reference filings and locations

#### Microsoft

Cached file: data/raw/10k-MSFT-FY2024.htm
Reference accession: 0000950170-24-087843

- Revenue, net income, diluted EPS: Consolidated Income Statements.
- Total assets: Consolidated Balance Sheets.
- Operating cash flow: Consolidated Statements of Cash Flows.

#### Apple

Cached file: data/raw/10k-AAPL-FY2024.htm
Reference accession: 0000320193-24-000123

- Revenue, net income, diluted EPS: Consolidated Statements of Operations.
- Total assets: Consolidated Balance Sheets.
- Operating cash flow: Consolidated Statements of Cash Flows.

#### Alphabet

Cached file: data/raw/10k-GOOGL-FY2024.htm
Reference accession: 0001652044-25-000014

- Revenue, net income, diluted EPS: Consolidated Statements of Income.
- Total assets: Consolidated Balance Sheets.
- Operating cash flow: Consolidated Statements of Cash Flows.

### Limitations

- This is a spot check of 15 observations, not validation of all 546.
- Missing fields were not treated as verified zeros.
- Ratios, growth rates, earnings-release selection, and retrieval labels
  require separate checks.
- The reference accessions above identify the cached filings used for
  manual comparison. Observation-level accession metadata remains
  unchanged; some observations come from later comparative filings.

### Snapshot SHA-256

```text
44869d6654f5c4af9b381002e8c084af881c678b6a6e57f8f1cb10712064bfcb  data/facts/observations.json
681948b289d6b8de1a799d20233b146d9dc32a9658462c50619d5efeaf0cb996  data/facts/coverage.json
```
