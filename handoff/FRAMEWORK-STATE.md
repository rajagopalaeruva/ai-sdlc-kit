# Framework state

Owner of this file: the framework session. Keep it under 60 lines. Move history to `../archive/`.
Updated: 2026-12-10 (re-plan). Plan: `../PLAN.md`.

## Where things are
- Framework source: `ServiceForge/ai-sdlc/` (own repo `ServiceForge/`). Kit repo: `ai-sdlc-kit/` (stage scripts, drafts, reviews, handoff).
- ServiceForge branch `framework/wave9-followups`, HEAD `df74da0`, 10 commits ahead of local `main` (`cae1c8c`). Local `main` is 1 ahead of `origin/main` (`c14e887`). Nothing pushed. Tree was clean at the last check.
- Catalogue of framework problems (73 ids, decisions, probes, review tables): `ServiceForge/ai-sdlc/docs/evidence/wave9-rehearsal-1-framework-problems.md`.

## Done
- Waves 0 to 4a (stages S0 to S4a), discovery stage set and validator (S4b), `discovery-001` run.
- Wave 9 follow-ups committed: GD-1 (`adr_guard.py`), GD-2, GD-3 (`push.py`, KADR-006 accepted), TL-1 (`.gitignore`), OP-3 (cost lessons recorded).

## Next (stop for owner approval between steps)
1. Owner decides: merge `framework/wave9-followups` to `main`, tag `fw-run1`. Until then the product session must not start.
2. Check that a kit-opened session can edit `ServiceForge/ai-sdlc` and how protected files are changed (owner edits in `%TEMP%\kadr006-owner-edits.md`: `resolver.py` DEFAULT_PROTECTED, `guard_selftest.py`, `.githooks/pre-push`).
3. Flow 1 fixes: delivery stage KADR-003 (WF-1, WF-5), spec change and rework cap KADR-007 (group 5), `metrics.md` writer (ST-6), group 4 finish.
4. Write `RUN-PLAN-1.md` (skeleton exists) for the feature scenario.

## Blocked or waiting for the owner
- Merge and tag decision (step 1).
- Whether the product session may write `handoff/` from `ServiceForge/` (test needed, see PRODUCT-STATE).
- KADR-006 wording change (WARN text) needs the owner's OK because KADR-006 is accepted.

## Deferred
See `../PLAN.md` section 5.
