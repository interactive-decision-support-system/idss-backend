# Shopping revision study

Local PostgreSQL contained 21,646 products at the December 18 check. Joining products, prices and inventory by product ID returned 1,358 laptops, including 1,325 with positive USD prices and stock. These are local feasibility counts. A frozen snapshot and a successful service query are still needed.

The development adapter accepts the private CSV with its sibling SHA256SUMS file. The --revision-dev option in scripts/run_multiturn_geval.py loads D1 through D4 and requires a fresh --save path. Only the user utterances should reach the shopping system. Keep the constraint fields with the evaluator. The adapter rejects reserved rows when called directly. Keep inputs, API keys and traces outside the repository.

Before live evaluation, start the service against an isolated catalog snapshot. The app startup can create tables. Confirm /health and a development /chat request, check the session reset and record the catalog hash. Confirm that all variants receive the same eligible catalog and independently initialized sessions. Run the no-session variant separately with --systems idss --no-session. Measure actual model calls per turn, including the catalog calls and extra grading passes. Use a hard spending limit. Preserve raw product lists for independent review.

The historical checker accepts up to 105% of the stated maximum. The new price_flags helper returns strict and historical comparisons separately. Missing or invalid prices need review. The live runner still uses the historical score. Add the strict output and missing-data accounting to a separate analysis of saved structured products before the reserved evaluation. A generic judge or threshold pass cannot substitute for blind constraint adjudication. Freeze parser, repeated-run count and reviewer instructions before the reserved split.

## What the saved products show

Run `python3 scripts/turn_checker_v2.py` from the repository root to regenerate `KDD2027/turn_checker_v2.json`. This companion reads the four historical systems in the frozen workshop release. Each observation is a turn with an active rule. A violation by any product fails a universal requirement. An explicit HP request passes if at least one returned product has that brand. A turn without structured products stays in the denominator. Some recorded “questions” actually deny availability. The checker leaves the reason for an empty list to separate review.

| Check | MACS | No session | GPT + catalog | Gemini + catalog |
| --- | --- | --- | --- | --- |
| S7 Apple brand violations / turns with known brand | 0/15 | 10/15 | 0/15 | 0/8 |
| S8 final turns with structured HP evidence / requests | 5/5 | 5/5 | 1/5 | 0/5 |
| S9 explicit Chromebook hits / turns with products | 0/15 | 6/15 | 0/9 | 0/10 |
| Price violations / turns with price evidence | 0/85 | 5/85 | 0/65 | 1/45 |

These descriptive counts reuse five runs per scenario. They cannot rank systems with different catalog access. S7 measures brand only. It cannot certify a MacBook model or the value of a price increase. S8 permits HP on turn two and requests HP on turn three. The nine empty final lists provide no support for a pass. In S9, absence of “Chromebook” in a shortened name leaves device type unresolved. None of the saved products supplies a structured OS field. Inclusive budget ceilings and 5% tolerance gave the same counts here. The inclusive boundary follows the historical maximum convention even where shoppers say “under.”

## Before a new comparison

1. Keep the workshop scores fixed. Save a catalog snapshot and stable product IDs. Verify OS, dedicated GPU (S3), RAM, weight in pounds and nominal screen class (S10) against that snapshot. Measure missingness per field and system. Have independent raters assess business use (S5), style, use cases, appropriate clarifications and infeasible requests. Compare each user turn against the active requirement list before generation.
2. Give each provider the same eligible products, tools, retrieval budget and reset procedure. Within each provider compare retained state, cleared state and history alone. Keep the original ten-item prompt baseline as a separate system comparison. Blind judges to checker scores and system identity.
3. On development cases, inject a single dropped constraint, stale overwrite or failed reversal into live state. Pair with an untouched run and a sham edit. Log whether the state changed, the products changed and each verifier detected the error. Include compliant controls for false positives. Existing stored-output mutations only measure detection on edited records.
4. Freeze rules and generation settings after the four development scenarios. Reserve H1–H8 for evaluation, document who wrote each scenario and obtain independent scenarios from separate authors. Pilot five repetitions per cell on development data. Choose the number of new scenarios from between-scenario uncertainty. Cluster paired intervals by scenario. More repeats alone cannot address scenario diversity.
5. Evaluate a separate retail transfer study against the [official τ²-bench harness](https://github.com/sierra-research/tau2-bench). Pin the version, keep official tasks and scoring intact and report task success separately from revision tracking. The ten-conversation development pilot measures judge changes and does not establish benchmark performance.
