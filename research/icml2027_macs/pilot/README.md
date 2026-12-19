# MACS development pilot, December 18, 2026

Ten simulated retail conversations produced 22 write attempts. For each action we compared the same judge's verdict on the full transcript and policy with its verdict when also given a machine-extracted instruction timeline. Neither judge changed a verdict (0 of 22 for each). Excluding the two pairs involving one Sonnet response recovered from a single JSON block after extra prose gives 0 changes in 42 pairs. The independent sampling unit is the scenario.

This exploratory pilot used Haiku 5.5 for agent, user simulator and timeline extraction. Haiku 5.5 and Sonnet 5.5 judged each condition once. Two payment scenarios were replaced before generation so each requested payment change was feasible and distinct from the original method. The pilot used one vendor and no held-out cases.

The primary study asks whether judges make more errors on revision-affected actions than on comparable unaffected actions when given a machine timeline. Unchanged verdicts do not answer that question. Independent human reference labels, revision flags, matched comparisons and a blind retest remain outstanding. A human timeline is needed for the gold condition. No held-out decision follows from this pilot.

Run python3 verify.py to check the shared totals and estimated token cost at the pilot rates. With local access, python3 verify.py RUN_DIRECTORY also rebuilds the aggregate from parsed ratings, scenario metadata and settled token records. The published summary alone cannot verify individual calls or verdicts. Raw transcripts, identifiers, credentials, ratings and annotation materials are excluded.

## Development cost

The local ledger records a reservation and settlement under the same request ID. Taking the last entry for each ID gives 230 Haiku calls ($0.1521142) and 20 Sonnet calls ($0.304388), totaling $0.4565022. These are the recorded estimates for development, including simulation and scoring. The provider invoice has not been reconciled. The separate catalog experiment has a different workload.
