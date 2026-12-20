# What does the checker actually catch?

The revised checker flagged **30 of 30** planted violations in the 50 overwrite and reversal examples. The earlier turn checker caught 20 and the final checker caught 10. All three raised zero false alarms on 20 negative examples. Five of those negatives had no active v2 rule after the shopper lifted an exclusion. They count as no alarm, never as verified compliance.

A separate replay covered 55 violations of unchanged requirements. Both turn checkers caught all 55. The final checker caught 40. These 55 positives alone cannot estimate precision.

## What changes on the original conversations?

| System | Decided / 115 | Unknown fields | No products | Violations among decisions |
|---|---:|---:|---:|---:|
| Full | 70 | 45 | 0 | 0/70 |
| GPT | 49 | 24 | 42 | 0/49 |
| Gemini | 31 | 20 | 64 | 1/31 |
| No session | 81 | 34 | 0 | 21/81 |

The revised rule set defines 115 active turns per system. The poster used a different set of 105 turns. We count a known failure even if another field is unknown. A pass requires all active rules to pass. Missing products are separate because a clarification can be appropriate. The strict price limit applies once per turn. We omit the duplicate five-percent tolerance rule.

Full minus GPT decision coverage was +18.26 percentage points [0.00, 37.27]. Full minus Gemini was +33.91 [12.17, 57.50]. Full minus no session was −9.57 [−22.61, 0.00]. We resampled ten scenarios with all five repetitions and systems together. Coverage can increase when violations are easier to identify. These comparisons cannot rank agent quality.

## Checks

We reproduced KDD2027/turn_checker_v2.json with scripts/turn_checker_v2.py. We then replayed the state-update mutations and reconstructed each carry-over product edit in neurips/release/macs_verifier_audit. The original signals use the release's stored flags. The revised checker sees structured products. For [precision, recall and F1](https://scikit-learn.org/stable/modules/model_evaluation.html), the positive class is a planted violation. Undefined ratios return null. Planted examples share runs and mutation templates, so we report counts without a binomial interval. Natural conversations lack independent turn-level labels here. No general detector precision follows from the planted examples.

## Reproduction

This exploratory audit used 2610fb7 on December 19, 2026. Run the following in robustness_dec19 with Python 3.12 and NumPy 2.5.5.

```sh
python -m unittest -q
python audit.py > /tmp/idss-kdd-dec18_replay.json
cmp results.json /tmp/idss-kdd-dec18_replay.json
```

The [percentile intervals](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html) use 20,000 draws with seed 20261219 and endpoints at the 2.5th and 97.5th percentiles. Each interval covers a single contrast. We make no family-wide significance claim. The full numbers are in [results.json](results.json).
