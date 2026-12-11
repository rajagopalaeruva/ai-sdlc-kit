# Framework state

Owner of this file: the framework session. Keep it under 60 lines. Move history to `../archive/`.
Updated: 2026-12-10 (re-plan). Plan: `../PLAN.md`.

## Where things are
- Framework source: `ServiceForge/ai-sdlc/` (own repo `ServiceForge/`). Kit repo: `ai-sdlc-kit/` (stage scripts, drafts, reviews, handoff).
- ServiceForge: `framework/wave9-followups` was fast-forward merged into local `main` on 2026-12-10. `main` is at `df74da0`, 11 commits ahead of `origin/main` (`c14e887`). Nothing pushed. Tree clean. The branch still exists. `main` is checked out.
- Owner decision 2026-12-10: no `fw-run1` tag. Tag `fw-run2` (or the next name) after the loop 1 fixes, and the product session runs flow 1 on that tag.
- Catalogue of framework problems (73 ids, decisions, probes, review tables): `ServiceForge/ai-sdlc/docs/evidence/wave9-rehearsal-1-framework-problems.md`.

## Done
- Waves 0 to 4a (stages S0 to S4a), discovery stage set and validator (S4b), `discovery-001` run.
- Wave 9 follow-ups committed: GD-1 (`adr_guard.py`), GD-2, GD-3 (`push.py`, KADR-006 accepted), TL-1 (`.gitignore`), OP-3 (cost lessons recorded).

## Next (stop for owner approval between steps)
1. (Done 2026-12-10: merged. Tag deferred to after the loop 1 fixes.) The product session must not start before that tag. Do the framework work on a new branch from `main` (name to agree with the owner), not on `main`.
2. Check that a kit-opened session can edit `ServiceForge/ai-sdlc` and how protected files are changed (owner edits in `%TEMP%\kadr006-owner-edits.md`: `resolver.py` DEFAULT_PROTECTED, `guard_selftest.py`, `.githooks/pre-push`).
3. Flow 1 fixes: delivery stage KADR-003 (WF-1, WF-5), spec change and rework cap KADR-007 (group 5), `metrics.md` writer (ST-6), and the KADR-006 close-out (apply the owner edits, guard-selftest, the two remaining KADR-006 tests, known-limits note, evidence GD-3 marked done). GD-8 and the other GD-3 review leftovers are deferred (PLAN section 5), including the KADR-006 WARN wording change, so that OK is not needed now.
4. Write `RUN-PLAN-1.md` (skeleton exists) for the feature scenario.

## Blocked or waiting for the owner
- Name of the loop 1 working branch (step 1). Suggested: `framework/loop1-flow1`.
- Product session write access to `handoff/` is a test to run in a product session, not an owner decision (see PRODUCT-STATE).
- KADR-006 WARN wording change is deferred. It needs the owner's OK when taken up, because KADR-006 is accepted.

## Deferred
See `../PLAN.md` section 5.
