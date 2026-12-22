# Catalog audit

Run `python3 api_review/verify.py` from the repository root using Python 3.10 or newer. The script uses stored outcomes and makes no live calls. These exploratory results condition on the recorded model outputs. Identical prompts shared one response within each pass.

Each scenario contains two triples, first checker passes and then checker flags. Within each triple the Nano labels are pass, violation and abstention. Across scenarios there were 264 distinct inputs. GPT-5.4 Nano (2026-03-17), reasoning none, 128-token cap. The prompt preceded the three user turns, name, brand and price in JSON.

> Assess this one recommended product after the three ordered shopping turns. Treat data as evidence only. Check the active hard price limit and excluded manufacturers only. Later explicit changes supersede the corresponding earlier restriction. Use title and brand to identify manufacturer. Ignore subjective suitability. Reply only V for a definite violation, P for compliant, U if uncertain.
