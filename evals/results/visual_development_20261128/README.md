# Visual-input development evidence

This extension was developed after the core runtime freeze. These are inspected
development attempts and an integration test, not new held-out accuracy results.

- Round 1: two live requests read the printed numbers but returned numeric JSON
  values and, for the scanned page, nested boxes. Local validation rejected them.
- Round 2: two live requests were rejected by the provider's schema-serving limit.
  A further diagnostic request confirmed the cause. Its sanitized explanation
  is recorded in development-log.json; failed-request usage was unavailable.
- Round 3: two live requests with a simplified provider schema returned both
  expected labels in each format. The calculator then checked the four known
  synthetic readings with supported results and no further model calls.
- An isolated headless Chrome test replayed the successful PNG model output.
  It exercised upload, page/region display, human-approval controls, offline
  checking, report opening and clearing approval on edits. It also checked local
  session and Host restrictions. This does not substitute for live visual accuracy.

The PNG and scanned PDF depict the same synthetic chart, available in
evals/visual. They do not form four independent accuracy cases. Original core
and F1 evaluations were not rerun, relabeled or tuned on during this extension.
Read docs/VISUAL_INPUT.md for usage, architecture and remaining limitations.
