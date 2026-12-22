# Catalog replay and independent validation plan

Run from the repository root with Python 3.10 or newer.

    python3 -m unittest discover -s scripts -p 'test_*turn_checker_v2.py'
    python3 -m unittest discover -s scripts -p test_reseller.py
    python3 -m unittest discover -s review_dec21
    python3 review_dec21/replay.py > /tmp/catalog.json
    cmp review_dec21/results.json /tmp/catalog.json
    python3 robustness_dec19/audit.py > /tmp/frozen.json
    cmp robustness_dec19/results.json /tmp/frozen.json
    python3 review_dec21/release.py

The historical December audit uses checker.historical. The default assess evaluates explicit strict ceilings and conservative manufacturer evidence. The separate budget_105 output is a historical tolerance diagnostic and never overrides a stricter failure. The source records and original aggregate results remain unchanged. A change to unknown makes fewer items scorable. A product title can describe an accessory or another laptop, and the heuristic cannot recognize every seller or model. Treat the synthetic unit cases as implementation checks. Four conditions reuse the same 460 system-turn observations on ten scripts. Do not infer population prevalence or compare component significance from individual products.

## Prospective study, no labels collected

Ask independent shoppers to write requests before seeing outputs. Reserve one new script per shopper for testing. Include a budget change, released exclusion, manufacturer hidden behind a reseller, mixed return lists, unavailable products and a clarification followed by recovery. Randomize scenario order and system display codes. Give two independent reviewers the user turns and full displayed lists, hiding policy, system, automatic labels and prior judgments. Record each active constraint, pass/fail/insufficient evidence, appropriateness of clarification and recovery on the next turn separately. Adjudicate after independent scoring. Report raw agreement, kappa with margins, abstention and a violation confusion matrix checked against adjudicated labels. Use cluster intervals by author, including all paired systems.

For a targeted stress set with an assumed independent 10% miss probability per positive script, 29 independent positives give 1−0.9^29 = 95.29% probability of seeing at least one miss. This detection calculation is not power for a paired efficacy comparison. Estimate script-level discordance in a separate development set before sizing the paired test. Prespecify miss rate as primary. For multiple secondary comparisons use Holm within the declared family. Sample natural requests separately to estimate prevalence and precision. Never count repeated generations as new shoppers.

Run `python review_dec21/blind.py /new/private/directory` to create two independently shuffled files for the archived turns and a separate blank shopper form. Keep PRIVATE_lookup.json away from reviewers. A repetition is identified by source file, system, repetition, scenario and turn. In particular both archives use the same IDSS system name. No human labels are supplied.
