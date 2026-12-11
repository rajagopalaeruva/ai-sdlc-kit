# Product state

Owner of this file: the product session. Keep it under 60 lines. Move history to `../archive/`.
Updated: 2026-12-10 (re-plan). Plan: `../PLAN.md`.

## Current run
- Run plan: none yet (`RUN-PLAN-1.md` is a skeleton).
- Framework tag in use: none yet. The tag (`fw-run2` or next) is created after the loop 1 framework fixes. `main` is at `df74da0` (wave 9 follow-ups merged), which is not the run base.
- Flow: none started. Iteration count per flow: feature 0/3, discovery 0/3, migration 0/3.

## Earlier product work
- feature-001, feature-002, bug-001 to bug-004, discovery-001 done.
- feature-003 (job status change, branch `demo/job-status-change`, PR #1 merged on origin) was a rehearsal. Its findings are in the framework catalogue (73 ids).

## Next
1. `RUN-PLAN-1.md` is READY and tag `fw-run2` exists (on `faa45f6`). Read the plan, then create `demo/sla-tracking` with `git switch -c demo/sla-tracking fw-run2` in `ServiceForge/`.
2. Start from the product session checks: `git status`, `git log -1`, `python ai-sdlc/scripts/pipeline.py guard-selftest`, `python ai-sdlc/scripts/aisdlc.py init --check`.
3. Run the scenario in the run plan. Record each finding in `FINDINGS-1.md` as it happens.

## Open questions
- Can the product session write to `ai-sdlc-kit/handoff/` (outside the ServiceForge repo) with the guards on? If not, use `ServiceForge/sdlc-docs/state/handoff/` and the framework session copies it.
- Do the guards fire the same in the IDE as in kiro-cli? Run `guard-selftest` from an IDE chat first.
