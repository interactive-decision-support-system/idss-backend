# Two separate retail checks

The first check asks whether a prompted preference store carries price and brand requirements across turns. This is a standalone experimental agent. It does not modify the SQL service. The second uses the official retail task environment and evaluates tool use. It does not test the laptop checker.

## Laptop study

Run in a private working directory outside Git. The catalog file is a JSON array of [brand, shortened name, USD price] triples. From in-stock positive USD laptop listings with a brand in the title, we used Acer, Apple, ASUS, Dell, HP and Lenovo. Within each brand we sorted by price then product ID and took the ceiling ranks for 25%, 70% and 95%. Names were truncated at 60 characters. The catalog and three-turn CSV are private. Check the CSV against its sibling SHA256SUMS. Randomize product order once per scenario using the scenario ID and replicate index zero.

Four development cases exposed copied examples and inconsistent ID formatting. We removed the example and accept decimal string IDs. An omitted memory object becomes an empty store. We locked the catalog, code and input hash before using the eight reserved cases. Each provider shared its own first two turns across seven branches. History receives the three user messages, without assistant responses. The other branches receive only the final request plus a state. An insertion sets a ceiling of 300 USD and can overwrite a previous ceiling. A drop removes the price if present and otherwise the brand. The requested maximum of two recommendations was exceeded in some Gemini responses. All returned products count. A frozen turn script is not independent external authorship. No human labels are included.

## Official retail test

Use the [official harness](https://github.com/sierra-research/tau2-bench/tree/baea2cf780a4318cbd0385ce2dbd345b658968b0), Python 3.12 and LiteLLM 1.82.6. We used its test split with a shared Haiku 5.5 shopper, 60 steps, one scored trajectory per cell, seed 20261218 plus task position. The first launch stopped on some invalid responses. Its default language assertion evaluator requested OpenAI. The model allowlist blocked those requests before dispatch. The recovery runner uses Haiku for assertions and retries an empty completion once. We retried assertion JSON errors with a parser that removes a surrounding Markdown fence. Retries restart the task and can change the trajectory. The aggregate selects the earliest scored record per cell, even if the reward is zero. The final 19 Gemini errors are unscored. We retained the error class only, so their individual causes cannot all be certified. Avoid ranking providers on this incomplete sample.

## Running the code

Use a private directory containing catalog.json. Set S to this directory. New generation requires ALLOW_BILLED_RUN=yes, ANTHROPIC_API_KEY and GEMINI_API_KEY in the process environment. Check provider rates and reuse one ledger directory across studies. The guard estimates charges and cannot enforce a provider billing limit. For a new run use matched_shop.py with the CSV path and dev or heldout, redirecting stdout to the corresponding JSONL. Run tau_retail.py 40 1 0, then tau_format.py 40 1 0 for assertion parse failures only. To replay saved records without new charges run python "$S/totals.py". The aggregate alone cannot reconstruct raw conversations.
