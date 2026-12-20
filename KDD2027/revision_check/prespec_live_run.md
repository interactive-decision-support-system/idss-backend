# Pre-specification: live revision run on D1-D4 (development) and H1-H8 (held-out)

Written 2026-12-19, before any MACS or baseline conversation on these scripts.
Scenario file: `KDD2027/revision_check/scenarios.csv` (SHA-256 cd80e1f3c2e98acf67a4db47ff4592dd76e49b25c6f4f19e3d4027057a990837).
Disclosure: H1-H8 were already used once on 2026-12-18 by the separate prompted-store laptop study
(Claude Haiku 5.5 and Gemini 2.5 Flash-Lite, Appendix "Matched catalog and live memory edits").
No MACS, MACS-NoSession, GPT+Catalog or Gemini+Catalog conversation has been run on them, and
no system, prompt or parser has been changed in response to that study.

## Systems (unchanged from the workshop release harness)
- MACS (full session store), MACS-NoSession (`--no-session`), GPT+Catalog (gpt-4o-mini, temperature 0.3),
  Gemini+Catalog (gemini-2.5-flash-lite, temperature 0.3). Baselines receive the top-10 catalog results
  from the same service before every turn, as in the workshop runs.
- Harness: `scripts/run_multiturn_geval.py` at the commit recorded in the run log; identical to
  `neurips/release/macs_verifier_audit/run_multiturn_geval.py` except for the split loader.
- Service: this worktree's backend, started locally against an isolated PostgreSQL snapshot of the
  restored catalog (51,277 products, 28,617 laptops). The snapshot hash is recorded before the run and
  checked after it. The Render/Supabase deployment is not used.

## Procedure
1. Development: D1-D4, K = 5 runs per system. Used only to confirm the harness runs end to end, that
   sessions reset between runs, that every system receives products, and to measure calls per turn.
   If a bug is found, it is fixed and the fix is recorded here before step 2. D1-D4 results are not
   pooled with H1-H8.
2. Freeze: record commit, snapshot hash, model names, temperatures, K and this file's hash.
3. Held-out: H1-H8, K = 5 runs per system, all systems paired by scenario and run index.

## Outcomes (computed from saved structured products; no model calls)
- Primary, per system: on the final turn of each conversation, whether any returned product violates
  the revised request. Reported two ways: strict price (> stated maximum) and the historical 5% tolerance.
  Brand rules: an excluded brand is a violation; a permitted brand need not appear.
- Coverage, reported with every rate: turns with structured products / constrained turns. Turns without
  products are not counted as compliant; they are reported by type (clarify, no match, info, prose
  recommendations, provider error) where labelled.
- Coverage-controlled comparison: the same outcomes restricted to (scenario, run, turn) cells where all
  four systems returned products.
- Secondary: carry-over vs first-stated violations on turns 2-3; the harness's own blended score and pass
  rate, reported but not used to rank systems.
- Uncertainty: scenario-clustered bootstrap intervals (8 scenarios); leave-one-scenario-out range.
  With eight scenarios, results are descriptive.

## Not automated
The protocol's primary adjudication is blinded human review of each recommended product. A blinded
review packet (conversation and product details, no system identity, checker output or state) is
written for Juli or independent raters. Checker-vs-human agreement is computed only after that review.

## Cost guard
Measured on the development step and reported before the held-out step. Expected order of magnitude
from costs.md: under $5 total for gpt-4o-mini and Gemini 2.5 Flash-Lite.

## Development result and freeze (2026-12-19, before opening H1-H8)
Dev outputs: ~/Documents/dec19-reruns/live/dev_{main,nosession,scored}.json (private).
- Harness ran end to end for all four systems, 5 runs each; no provider errors stopped a run.
- Final turn, structured products: MACS 20/20, NoSession 20/20, GPT 16/20, Gemini 11/20.
  Baselines mostly asked clarifying questions on turns 1-2.
- Known limitation, not fixed: a baseline sometimes names laptops in prose that the name matcher
  does not map to the catalog, leaving the turn without structured products (seen for Gemini D2 run 0).
  Such turns are reported by response type and are visible in the review packet; they are not counted compliant.
- No change to systems, prompts, parser or scoring after the dev run.

Frozen settings: base commit 2610fb7c33bcb04a7cbb2bde0c6b210523b3e07d; diff of harness+loader sha256 prefix 4ecb2205ac8fb7a8; analyze_live.py sha256 prefix d14d40d10cb312d6;
catalog DB idss_kdd_frozen, products md5 141b0cbdf33165d7731ee1b923db719e (51,277 rows);
K = 5; systems idss,gpt,gemini plus idss --no-session; threshold default.
