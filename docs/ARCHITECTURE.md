# FinCheck data and tool flow

```mermaid
flowchart TD
    PDF["User PDF: object being checked"] --> Extract["Page text and grounded claim extraction"]
    Extract --> Human["Author checks quote, scope and qualifiers"]
    Human --> Controller["Controller: shared budgets and capability dispatch"]
    Claim["Single financial claim"] --> Controller
    Controller --> Plan["Planning scope: record plan"]
    Plan --> Evidence["Evidence scope: retrieve and calculate"]
    Evidence --> Facts["SEC Company Facts snapshot"]
    Evidence --> Index["Persistent filing index: filtered retrieval"]
    Facts --> Python["Python: periods, units, rounding and arithmetic"]
    Python --> Draft["Draft verdict with calculation and source IDs"]
    Index --> Draft
    Draft --> Review["Review scope: read required original evidence"]
    Review --> Decision{"Approve?"}
    Decision -->|yes| Final["Controller copies approved result"]
    Decision -->|no| Repair["Concrete issues: at most two repair rounds"]
    Repair --> Controller
    Controller -->|budget exhausted or worker failure| Incomplete["Incomplete or error; never a factual missing-evidence verdict"]
    Final --> Report["JSON, HTML and annotated PDF"]
    Final --> Trace["Per-call trace, usage and timing"]
    Incomplete --> Trace
```

The model may be the same Gemini alias in every scope. Separate conversations,
controller state and enforced allowed tools define the role separation. There
is no additional LLM finalizer: the controller copies an approved result.

## What each layer guarantees

- `scope.py` rejects tool company/year arguments inconsistent with unambiguous
  company names or explicit FY expressions in the original claim. It does not
  solve all cross-company, calendar, quarter or segment ambiguity.
- `calculations.py` checks company-wide numerical equalities using explicit
  periods/units and the written literal's precision. A run-local calculation ID
  ties a numerical verdict to Python output. For example, $245.1B has a rounding
  interval of half the last decimal place, rather than a model-chosen tolerance.
- `workflow.py` gives the planning, evidence and review scopes different tool
  lists. Review must read all required original IDs before approval and cannot
  search, change evidence or finalize. It sees a draft, not the evidence worker's
  private conversation; reading originals does not guarantee semantic agreement.
- Batched review returns the same required original sources/observations in one
  read-only tool call. It reduces repeated review turns, not the amount of
  required evidence. Serial review remains available for the F7 comparison.
- Shared ceilings bound model turns, tool attempts and repairs. Safe read-tool
  retries and replan events are recorded. A failed execution remains incomplete
  or error; missing evidence is a completed factual judgment about this snapshot.
- `memo.py` grounds quotations in page text, while the manual editor records
  revisions and invalidates approval after edits. Forecasts and special
  qualifiers can stay pending rather than being compared to historical facts.
- `evaluation.py` supplies only claim text to each system. Expected answers,
  source groups and reference calculations remain in the scorer. Saved primary
  outcomes and repeats are separate. Author manual content judgments do not
  overwrite failed numerical, period, unit or citation constraints.

## Comparisons and limits

The fixed baseline selects one evidence operation and then submits a verdict;
it uses the same corpus and numerical controller without an adaptive loop.
The single agent has the full tool set. The final workflow enforces scope
permissions. The serial workflow differs in how the reviewer reads sources.
Equal resource ceilings do not imply equal actual model/tool usage.

The real runtime data are documented SEC numerical and filing snapshots. The
standalone calculator, LLM and authored evaluation fixtures are not counted as
external data sources. The memo is the object to check, not independent evidence
for its own assertions. Uploaded supplementary evidence is labeled user-supplied.

Permissions and source-integrity checks limit actions, but are not a completed
F6 adversarial-security experiment. The evaluated core has no visual reader.
The optional `fincheck.visual` extension now reads labeled image/scanned-page
values, requires pixel review and delegates approved annual numeric fields to
the unchanged calculator. See [User guide](USER_GUIDE.md); its development evidence does
not change or extend the frozen core accuracy measurements.
Human review is required for coverage, decomposition and ambiguous qualifiers.
Accuracy, runtime and resource estimates are empirical sample measurements,
not guarantees of production correctness, security or p95 latency.

## Permission matrix

| Scope | Allowed work | Context |
| --- | --- | --- |
| Plan | Record a plan | Claim and previous issues |
| Evidence | Retrieve, calculate and propose a draft | Claim, plan and retrieved evidence |
| Review | Read required originals and record a review | Claim, draft and source identifiers |
| Controller | Validate, route, stop and release an approved result | Shared state and budgets |

The reviewer receives no evidence worker conversation. Read tracking is enforced
by Python; claiming to have read a source is insufficient. A rejection permits
at most two repairs within the same total budget. Batch reading changes the
number of calls, not the required evidence. Permission separation is not a
completed adversarial-security experiment.

## Code map

| Component | Files |
| --- | --- |
| Source acquisition and annual observations | `sec.py`, `filings.py`, `ingest.py`, `facts.py`, `tools.py` |
| Arithmetic and financial definitions | `calculations.py`, `ratios.py` |
| Retrieval and vectors | `retrieval.py`, `embeddings.py` |
| Model adapter and single/fixed/scoped policies | `model.py`, `agent.py`, `baseline.py`, `workflow.py` |
| PDF/manual review and local interface | `memo.py`, `manual_memo.py`, `web.py`, `offline.py`, `uploads.py` |
| Evaluation, freezes, faults and traces | `evaluation.py`, `protocol.py`, `freeze.py`, `fault_eval.py`, `trace_tools.py` |
| Optional image front end | `fincheck/visual/` |

File names without a directory are under `fincheck/`. The model adapter uses
Python's standard library; PDF/image handling uses the pinned PyMuPDF package.
