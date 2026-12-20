# Partial exchange audit

Use [the original retail environment](https://github.com/sierra-research/tau-bench/tree/59a200c6d575d595120f1cb70fea53cef0632f6b/tau_bench/envs/retail). Place tasks_test.py, data/orders.json and data/products.json together in DATA using their basenames. Run from here with Python 3.12. The parser checks file hashes, reads literal arguments and never executes the task definitions.

    python exchange.py "$DATA" > replay.json
    cmp result.json replay.json
    python -m unittest

Each clean reference action starts from the initial order. We examine the resulting item counts only. Payment, dialogue and live tool execution fall outside this check. Omissions within an action share a reference and cannot be counted as independent shoppers. The static checks use [tau-bench](https://arxiv.org/abs/2406.12045). The separate live study uses [tau-squared](https://arxiv.org/abs/2506.07982).
