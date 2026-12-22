# Reproducing the shopping benchmark audit

Run python3 test_verify.py and then python3 verify.py with Python 3.10 or newer. Compare the output with results.json. No model or network connection is needed.

scores.csv contains 150 checker and judge score pairs, one per system, scenario and run. The three percentages represent the weighted checker variance, weighted judge variance and twice their weighted covariance, divided by the variance of the combined score. The weights are 0.55 and 0.45.

counts.csv records carry-over violations, eligible checks and product-return coverage. In results.json, all and omit give numerator and denominator together. Coverage counts product-returning turns among constrained turns. Eligible counts scenarios with at least one carry-over check. Removing a scenario removes its five runs together.

These files cover the original shopping study. The separate retail development pilot contributes no observations. The artifact supports recomputation from scores and counts, but does not validate the underlying judgments.

## Additional checks

From the extracted directory, run python3 -m unittest discover -s scripts -p test_reseller.py for the prospective rule fixtures. The included aggregate snapshots distinguish frozen rules (robustness_dec19), partial exchange mutations (round2), the packet comparison (extensions_dec20) and the later catalog policy comparison (review_dec21). The exchange parser needs the public files specified in round2/README.md. The product packet and key are restricted. The paired catalog replay needs the original two structured run exports under neurips/release/macs_verifier_audit. These are not bundled. The checker uses fixed scenario-specific requirements. Results are conditional on those requirements. The revised rules cannot infer arbitrary customer intent. Check contents with shasum -a 256 -c SHA256SUMS.
