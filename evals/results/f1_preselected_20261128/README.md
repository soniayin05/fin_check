# F1 source-labeled answer comparison with preselected repeats

New primary generation: 23 questions, 46 answers, 47,372 reported tokens.
Two additional generations on five preselected questions: 10 answers/10,633
tokens and 10 answers/10,585 tokens. Total: 66 logical model calls and 68,590
reported tokens. Persistent query/document vectors were cached. Checkpoints
include answer text, usage, retries, wall times and source evidence. No model
outputs were cached for measuring repeat variability.

All grade columns are blank. Historical AI-assisted grades were not imported.
The combined 66-answer author-review HTML/CSV is local under
artifacts/local/f1-preselected-20261128/author-review. The author must actually
read and grade these answers before reporting human-scored correctness.
Use 23 primary questions for primary rates; five repeated questions are separate.
This is a feature development experiment, not the final core held-out evaluation.
