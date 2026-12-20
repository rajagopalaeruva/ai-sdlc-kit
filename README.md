# ai-sdlc-kit

The AI SDLC framework for Kiro, built beside ServiceForge and extracted from it in stages. Status (2026-12-20): the framework is built and exercised in ServiceForge (three workflows: feature, discovery, migration; ten product runs; tag `fw-final8`). This repo has a remote (`origin`, github.com/rajagopalaeruva/ai-sdlc-kit) and is not the install source.

* Where the framework code is: `ServiceForge/ai-sdlc/`, in the ServiceForge repo. Install it from a frozen tag of that repo, not from this folder (the old reference copy of `ai-sdlc/` was removed from this repo on 2026-12-20; it stays in git history, commit `8f720b4`).
* Install and update guide: `ServiceForge/ai-sdlc/docs/INSTALL.md` (it ships with the framework). Release names: `ai-sdlc/VERSION` and `ai-sdlc/CHANGELOG.md`.
* `PLAN.md`: goals, the two-session loop, order of work, deferred list, working rules.
* `handoff/`: state files (`FRAMEWORK-STATE.md`, `PRODUCT-STATE.md`, `TASKS.md`), run plans, findings, design and review notes. Read `FRAMEWORK-STATE.md` first to resume: the dated bullets before "Where things are" are current, the sections after it are history.
* `CHANGELOG.md`: framework changes (early waves only; later changes are in the ServiceForge git log and the state file).
* `archive/`, `baseline/`, `drafts/`, `semantic-review/`, `spike/`, `scripts/`, `tests/`: history, drafts, review records and the stage scripts used to build the framework.
* Decision records (ADRs and KADRs): `ServiceForge/ai-sdlc/docs/decisions/`, index in `_index.md`.

This repo holds framework planning and evidence only. It must not hold generated project output, project data or secrets.
