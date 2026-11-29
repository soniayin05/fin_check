# Frozen held-out claim set

Thirty AI-assisted claims were authored after the design freeze. Sonia confirmed
the reference labels before the final model run; actual provenance is in
case-manifest.json and reference-review-confirmation.json. The four-system
160-attempt evaluation is complete, with 30 primary cases per system and
preselected repeats kept separately.

Inputs, gold, freeze and run plan remain unchanged. Saved outcomes are under
../results/heldout_20261128/. See [Evaluation](../../docs/EVALUATION.md) for the
protocol, counts, uncertainty and limitations. Do not tune on these inspected
results and call a replacement run fresh held-out evidence.
