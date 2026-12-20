# Remaining tasks (DRAFT 1, 2026-12-19, uncommitted kit file)
Written after F8-2 (ServiceForge `main` `8156371`, kit `710c522`, tag `fw-final8`, all pushed by the owner). Source of each status: dated bullets in `FRAMEWORK-STATE.md`. Update this file when a task changes.

| # | Task | Credits | Needs | Status |
|---|---|---|---|---|
| 1 | Portability check: install the framework into a scratch repo with another stack (Python backend, React frontend), run `init --new`, `init --check`, `stages --check`, a discovery scan and a plain workflow start; grep `ai-sdlc/` for stack words that are not marked as examples. Write `handoff/PORTABILITY-NOTE.md`. | 0 | owner OK (given 2026-12-19) | DONE, `PORTABILITY-NOTE.md` DRAFT 1 written; option C BUILT 2026-12-20 on ServiceForge `main` (uncommitted): P-1, P-2, P-3, P-4 fixed and proven in a scratch repo, P-6 wording partly done, `pipeline.py status` exit 2 is not a bug; P-5 (install guide line) goes to task 2; see `PORTABILITY-NOTE.md` section 7 |
| 2 | Kit packaging: INSTALL and update guide; refresh the stale kit README ("planning"), `PLAN.md` section 3 and "Where things are"; decide what to do with the kit's own `ai-sdlc/` reference copy (30 files, PLAN section 5 says retire). | 0 | owner OK | open |
| 3 | Sub-agent cost demo. Group G trace already records sub-agent events with `delegated_credits`, so no new code: one run that delegates a small job. Short plan first (job, estimate, stop line). | yes | owner's written cost approval | open |
| 4 | Memory experiment: stopped at n=1 per arm on 2026-12-16 (OFF 10.71, ON 9.80 credits, no conclusion). Hold-out query G10 scored, three other hold-out queries not. `sdlc-docs/memory/config/golden-set.json` is untracked in ServiceForge. Decide: stop, or add runs. | maybe | owner decision | open |
| 5 | Housekeeping from PLAN section 5: KADR-001 status, ADR-015 index copy, `ARCHITECTURE.md` wave number for observability. | 0 | owner OK | open |
| 6 | Open P2 and P3 findings in FINDINGS-8 to FINDINGS-10: triage into fix or defer. | 0 | owner OK | DONE 2026-12-20: `TRIAGE-NOTE.md` DRAFT 1 (uncommitted); 21 of 23 rows close, F10-2 (a) and F10-6 stay open until a run shows them working; owner accepted the table 2026-12-20, CLOSED |
| 7 | Owner items: Copilot check that the guard hook fires after the path fix to `ai-sdlc/scripts/pipeline.py`; RV-30..32; PR #9; F-0266; credits figure for the run 9 pass turn (IDE panel) for FINDINGS-9.md. | 0 | owner | open |

Closed in this session: `init --new` (F6-2, F6-3, F6-4), Copilot hook path fix, F8-2 (option B). Group G items 3 to 5 and the `metrics.md` trace summary were checked: built and tested.
