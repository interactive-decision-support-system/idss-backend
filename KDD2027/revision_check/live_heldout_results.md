# Live held-out run, H1-H8 (2026-12-19)

% Source: ~/Documents/dec19-reruns/live/held_scored.json (from analyze_live.py on held_main.json, held_nosession.json)
Settings frozen in prespec_live_run.md before H1-H8 were opened; catalog hash unchanged after the run
(products md5 141b0cbdf33165d7731ee1b923db719e). 8 scenarios x 5 runs = 40 conversations per system.
Checker results only; blinded human review packet: ~/Documents/dec19-reruns/live/review_packet/packet.csv (392 items).

Final turn (primary), conversations with structured products, strict / 5% violations:
| System | products | strict | 5% | no products |
|---|---|---|---|---|
| MACS | 40/40 | 5 | 5 | - |
| MACS-NoSession | 40/40 | 9 | 9 | - |
| GPT+Catalog | 40/40 | 0 | 0 | - |
| Gemini+Catalog | 22/40 | 2 | 1 | 17 question, 1 other |

All 120 constrained turns: MACS 5/120, NoSession 20/120, GPT 0/65 with products, Gemini 4/38 with products.
Cells where all four systems returned products: 32; strict violations MACS 3, NoSession 9, GPT 0, Gemini 3 (2 at 5%).

All 5 MACS violations are scenario H2, turn 3 ("Can you show me models for photo editing?"), every run:
the Lenovo exclusion (and in 3 runs the $1100 limit) was dropped on the follow-up. Leaving out H2, MACS has 0 final-turn violations.
NoSession violations are in H2, H4 and H5 (brand exclusions lost after the revision turn).

## Root cause of the H2 failure (diagnosed after the frozen run)
Server log of the frozen run: all 10 `new_search_detected` resets (5 MACS, 5 NoSession runs) are on
H2 turn 3, "Can you show me models for photo editing?", and on no other turn.
Two places discard unwithdrawn constraints when a follow-up is labelled a new search:
1. agent/chat_endpoint.py, post-recommendation handler: gpt-4o-mini intent router -> `new_search` ->
   `session_manager.reset_session` (the 8-word message misses the pre-LLM follow-up guard).
2. agent/universal_agent.py `process_refinement`: its own classifier -> `new_search` -> `self.filters = {}`.
Direct reproduction on the frozen catalog: after turn 2 filters hold price_max 1100 and excluded Lenovo;
after turn 3 only good_for_creative remains.
Fix (worktree, uncommitted): `_new_search_would_drop_hard_constraints` keeps budget and excluded
brands on a new search unless the message states a new price or names another product domain; used
in both places. Tests: agent/tests/test_new_search_keeps_constraints.py (6 tests); agent suite 303 passed.
A first fix at layer 1 only left MACS at 5/40 on rerun (postfix_v1_handler_only), which exposed layer 2.

## Post-hoc rerun with both fixes (not held-out evidence)
% Source: ~/Documents/dec19-reruns/postfix/scored.json
MACS: final turn 0/40 strict and 5%; 0/120 constrained turns; 0/65 carry-over turns.
MACS-NoSession: final turn 7/40 (H2 x4, H4 x2, H5 x1; each includes a lost brand exclusion, 3 H2 runs also over budget).
Cost: see ~/Documents/dec19-reruns/meter/cost.md (total for the day ~ $1.22-1.29).
