# S0 dry run (2026-12-09)

Repository: `ServiceForge/`, branch `main`, HEAD `560873a`.

## Git operations (with --apply)

1. `git tag pre-S0` and `git push origin pre-S0` (publishes the commits in the tag; asks first).
2. `git switch -c stage/S0`.
3. `git rm` `scripts/_adr.ps1`, `scripts/check-gates.ps1`, `scripts/check-plan.ps1`, `scripts/check-traceability.ps1`, `scripts/pipeline-status.ps1`, `scripts/check-push.ps1`, `scripts/guard-accepted-adr.ps1`.

## New files

* `scripts/tests/test_pre_push_hook.py`
* `pipeline/runs/s0-retirement-log.md`

## Edited files (38)

### `.claude/agents/architect-agent.md` (3 lines changed)
```
- 0. **Entry gate.** Run `python scripts/pipeline.py gate --role Architect --feature <n>` (older: `powershell -NoProfile -File scripts/check-gates.ps1 -Role Architect -Feature <n>`); it must pass. Also 
+ 0. **Entry gate.** Run `python scripts/pipeline.py gate --role Architect --feature <n>`; it must pass. Also confirm the sign-off table is complete. If the gate fails, stop and say so. If the spec is a
```
```
- 1. **Entry gate.** Run `python scripts/pipeline.py gate --role Planner --feature <n>` (older: `powershell -NoProfile -File scripts/check-gates.ps1 -Role Planner -Feature <n>`); it must pass.
+ 1. **Entry gate.** Run `python scripts/pipeline.py gate --role Planner --feature <n>`; it must pass.
```
```
- 3. **Check coverage.** Run `python scripts/pipeline.py plan --feature <n>` (older: `powershell -NoProfile -File scripts/check-plan.ps1 -Feature <n>`) and fix every problem it reports. Every `Must` req
+ 3. **Check coverage.** Run `python scripts/pipeline.py plan --feature <n>` and fix every problem it reports. Every `Must` requirement and every accepted ADR must be covered.
```

### `.claude/agents/code-review-agent.md` (2 lines changed)
```
- 5. Secrets check: run `scripts/check-push.ps1` on the range if it is committed. For staged or uncommitted changes, search the diff yourself for keys, tokens, passwords and connection strings, includin
+ 5. Secrets check: run `python scripts/pipeline.py push` on the range if it is committed. For staged or uncommitted changes, search the diff yourself for keys, tokens, passwords and connection strings,
```
```
- - **Never** edit, create, move or delete files. Bash is for read-only git and search commands only, plus `scripts/check-push.ps1` for the secrets check.
+ - **Never** edit, create, move or delete files. Bash is for read-only git and search commands only, plus `python scripts/pipeline.py push` for the secrets check.
```

### `.claude/agents/developer-agent.md` (1 lines changed)
```
- 0. **Entry gate:** run `python scripts/pipeline.py gate --role Developer --feature <n>` (older: `powershell -NoProfile -File scripts/check-gates.ps1 -Role Developer -Feature <n>`); it must pass (spec 
+ 0. **Entry gate:** run `python scripts/pipeline.py gate --role Developer --feature <n>`; it must pass (spec `Approved`, no `Must` requirement `Proposed`, every ADR for the feature `accepted` or the fe
```

### `.claude/agents/git-push-review-agent.md` (4 lines changed)
```
- description: Pre-push reviewer for a public remote. Finds secrets and sensitive details in the commits a push would send, using scripts/check-push.ps1 plus judgment on what the scanner cannot see. Rea
+ description: Pre-push reviewer for a public remote. Finds secrets and sensitive details in the commits a push would send, using python scripts/pipeline.py push plus judgment on what the scanner cannot
```
```
- The remote (`origin`, GitHub) is public. Anything in an outgoing commit is exposed, including content a later commit removed. You review exactly what a push would send and report whether it is safe. T
+ The remote (`origin`, GitHub) is public. Anything in an outgoing commit is exposed, including content a later commit removed. You review exactly what a push would send and report whether it is safe. T
```
```
- 2. **Scan.** Run `powershell -NoProfile -File scripts/check-push.ps1` (add `-Range` if needed). Use `-Strict` for the final pre-push check so WARN findings are reviewed too.
+ 2. **Scan.** Run `python scripts/pipeline.py push` (add `--range` if needed). Use `--strict` for the final pre-push check so WARN findings are reviewed too.
```
```
- Scan: scripts/check-push.ps1 <flags>  -> PASS | BLOCK (BLOCK: n, WARN: n)
+ Scan: python scripts/pipeline.py push <flags>  -> PASS | BLOCK (BLOCK: n, WARN: n)
```

### `.claude/agents/orchestrator-agent.md` (3 lines changed)
```
- - The output of `scripts/pipeline-status.ps1 -Feature N`.
+ - The output of `python scripts/pipeline.py status --feature N`.
```
```
- - The output of `python scripts/pipeline.py gate|plan|traceability` (older: `scripts/check-gates.ps1`, `scripts/check-plan.ps1`, `scripts/check-traceability.ps1`), run through the status script or dir
+ - The output of `python scripts/pipeline.py gate|plan|traceability`, run through the status script or directly.
```
```
- 1. **Find the position.** Run `powershell -NoProfile -File scripts/pipeline-status.ps1 -Feature N`. Believe its output over your own assumptions. If the output is unclear or says "Stop and report", st
+ 1. **Find the position.** Run `python scripts/pipeline.py status --feature N`. Believe its output over your own assumptions. If the output is unclear or says "Stop and report", stop and report. For a 
```

### `.claude/agents/reviewer-agent.md` (1 lines changed)
```
- - For plan mode, the output of `python scripts/pipeline.py plan --feature N` (older: `scripts/check-plan.ps1 -Feature N`).
+ - For plan mode, the output of `python scripts/pipeline.py plan --feature N`.
```

### `.claude/agents/tester-agent.md` (2 lines changed)
```
- 0. **Entry gate:** run `python scripts/pipeline.py gate --role Tester --feature <n>` (older: `powershell -NoProfile -File scripts/check-gates.ps1 -Role Tester -Feature <n>`); it must pass. If it fails
+ 0. **Entry gate:** run `python scripts/pipeline.py gate --role Tester --feature <n>`; it must pass. If it fails, stop and report.
```
```
- 4. Run `python scripts/pipeline.py traceability --feature <n>` (older: `powershell -NoProfile -File scripts/check-traceability.ps1 -Feature <n>`); every required ID must have a tagged test. Fill the T
+ 4. Run `python scripts/pipeline.py traceability --feature <n>`; every required ID must have a tagged test. Fill the Test column of the traceability matrix. UI criteria that cannot be automated (the fr
```

### `.claude/skills/bug-analysis-skill/scripts/next_id.py` (1 lines changed)
```
- Usage: py next_id.py bug|adr [--json]
+ Usage: python next_id.py bug|adr [--json]
```

### `.claude/skills/build-code-skill/SKILL.md` (1 lines changed)
```
- - Before building: `python scripts/pipeline.py gate --role Developer --feature <n>` (`python3` on macOS/Linux; ADR-006). The older `powershell -NoProfile -File scripts/check-gates.ps1 -Role Developer 
+ - Before building: `python scripts/pipeline.py gate --role Developer --feature <n>` (launcher `python`, ADR-014).
```

### `.claude/skills/code-review-skill/SKILL.md` (2 lines changed)
```
- - If `git diff` or `scripts/check-push.ps1` fails, report the failure under "Not checked" and do the secrets search by hand on the diff; do not report "no secrets" from a failed scan.
+ - If `git diff` or `python scripts/pipeline.py push` fails, report the failure under "Not checked" and do the secrets search by hand on the diff; do not report "no secrets" from a failed scan.
```
```
- Secrets: <check-push.ps1 result and/or manual diff search result; no values>
+ Secrets: <python scripts/pipeline.py push result and/or manual diff search result; no values>
```

### `.claude/skills/migration-safety-skill/scripts/find_consumers.py` (1 lines changed)
```
- Usage: py find_consumers.py <Model> [<Model> ...] [--json]
+ Usage: python find_consumers.py <Model> [<Model> ...] [--json]
```

### `.claude/skills/review-skill/SKILL.md` (1 lines changed)
```
- - If `check-plan.ps1` (or `python scripts/pipeline.py plan --feature <n>`) fails to run, as opposed to reporting a finding, record it as "not checked" and raise a Question; do not treat it as a pass.
+ - If `python scripts/pipeline.py plan --feature <n>` fails to run, as opposed to reporting a finding, record it as "not checked" and raise a Question; do not treat it as a pass.
```

### `.claude/skills/review-skill/references/plan-mode.md` (1 lines changed)
```
- Checked against: the spec, the ADRs, the plan template, and the plan check output (`python scripts/pipeline.py plan --feature <n>`; older `scripts/check-plan.ps1` until retired).
+ Checked against: the spec, the ADRs, the plan template, and the plan check output (`python scripts/pipeline.py plan --feature <n>`).
```

### `.claude/skills/spec-generation-skill/scripts/lint_spec.py` (1 lines changed)
```
- Usage: py lint_spec.py <spec.md> [--json]
+ Usage: python lint_spec.py <spec.md> [--json]
```

### `.claude/skills/test-verification-skill/SKILL.md` (4 lines changed)
```
- 2. **One tagged test per ID, at least.** The tag is in the test name, so `scripts/check-traceability.ps1` can find it.
+ 2. **One tagged test per ID, at least.** The tag is in the test name, so `python scripts/pipeline.py traceability` can find it.
```
```
- The feature prefix keeps `AC-1` of Feature 2 apart from `AC-1` of a bug record. The `U` in `F2U_` marks the Developer's own unit tests: `check-traceability.ps1` counts only `F<n>_` tags, so it proves 
+ The feature prefix keeps `AC-1` of Feature 2 apart from `AC-1` of a bug record. The `U` in `F2U_` marks the Developer's own unit tests: `python scripts/pipeline.py traceability` counts only `F<n>_` ta
```
```
- 1. Run `python scripts/pipeline.py gate --role Tester --feature <n>` (older: `powershell -NoProfile -File scripts/check-gates.ps1 -Role Tester -Feature <n>`).
+ 1. Run `python scripts/pipeline.py gate --role Tester --feature <n>`.
```
```
- 3. Run `python scripts/pipeline.py traceability --feature <n>` (older: `powershell -NoProfile -File scripts/check-traceability.ps1 -Feature <n>`); every required ID must have a tagged test.
+ 3. Run `python scripts/pipeline.py traceability --feature <n>`; every required ID must have a tagged test.
```

### `.githooks/pre-push` (line count 47 -> 36)

### `.github/agents/code-review-agent.agent.md` (1 lines changed)
```
- - `Bash` -> your shell tool (`powershell` on Windows). Use it for `git diff`, `git status` and `scripts/check-push.ps1` only.
+ - `Bash` -> your shell tool (`powershell` on Windows). Use it for `git diff`, `git status` and `python scripts/pipeline.py push` only.
```

### `.github/agents/git-push-review-agent.agent.md` (1 lines changed)
```
- description: Pre-push reviewer for a public remote. Finds secrets and sensitive details in the commits a push would send, using scripts/check-push.ps1 plus judgment. Read-only; never pushes or rewrite
+ description: Pre-push reviewer for a public remote. Finds secrets and sensitive details in the commits a push would send, using python scripts/pipeline.py push plus judgment. Read-only; never pushes o
```

### `.github/copilot-instructions.md` (1 lines changed)
```
- Any "develop this feature: `<intent>`" request must go through the pipeline in `pipeline/orchestration.md` (summary in `pipeline/phases.md`): Requirements → ADR → Design review → Work plan → Build → T
+ Any "develop this feature: `<intent>`" request must go through the pipeline in `pipeline/orchestration.md` (summary in `pipeline/phases.md`): Requirements → ADR → Design review → Work plan → Build → T
```

### `.github/prompts/orchestrator-agent.prompt.md` (1 lines changed)
```
- Act as the Orchestrator agent. Read `.claude/agents/orchestrator-agent.md`, `pipeline/phases.md` and `pipeline/orchestration.md`, then follow the agent file exactly. Start with `powershell -NoProfile 
+ Act as the Orchestrator agent. Read `.claude/agents/orchestrator-agent.md`, `pipeline/phases.md` and `pipeline/orchestration.md`, then follow the agent file exactly. Start with `python scripts/pipelin
```

### `.kiro/steering/working-agreement.md` (2 lines changed)
```
- 2. Run `powershell -NoProfile -File scripts/pipeline-status.ps1 -Feature N`. It prints the current phase, the owner, who is waiting on whom, the gate result, the task counts and the tasks ready to sta
+ 2. Run `python scripts/pipeline.py status --feature N`. It prints the current phase, the owner, who is waiting on whom, the gate result, the task counts and the tasks ready to start. Believe it over m
```
```
- Which feature is in which phase, which tasks are done, and the open decisions. Read them from `scripts/pipeline-status.ps1` and the spec and plan status fields.
+ Which feature is in which phase, which tasks are done, and the open decisions. Read them from `python scripts/pipeline.py status` and the spec and plan status fields.
```

### `.pushscan-allow` (1 lines changed)
```
- # Paths that scripts/check-push.ps1 ignores. One glob per line; ** and * match any characters.
+ # Paths that python scripts/pipeline.py push ignores. One glob per line; ** and * match any characters.
```

### `AGENTS.md` (2 lines changed)
```
- **"Develop this feature" is a standing instruction, not a one-off prompt.** Whenever anyone (human or agent) says "develop this feature: <intent>", the work must go through the pipeline defined in **[
+ **"Develop this feature" is a standing instruction, not a one-off prompt.** Whenever anyone (human or agent) says "develop this feature: <intent>", the work must go through the pipeline defined in **[
```
```
- | Work plans and agent blueprints (one per feature; template inside; coverage checked by `scripts/check-plan.ps1`) | `pipeline/plans/feature-N-plan.md`, `_template.md` |
+ | Work plans and agent blueprints (one per feature; template inside; coverage checked by `python scripts/pipeline.py plan`) | `pipeline/plans/feature-N-plan.md`, `_template.md` |
```

### `CLAUDE.md` (1 lines changed)
```
- - `orchestrator-agent` — coordinates a feature through the phases: finds the current phase with `scripts/pipeline-status.ps1`, runs the next gate, dispatches the owning agent, stops at every human gat
+ - `orchestrator-agent` — coordinates a feature through the phases: finds the current phase with `python scripts/pipeline.py status`, runs the next gate, dispatches the owning agent, stops at every hum
```

### `pipeline/decisions/adr/_index.md` (2 lines changed)
```
- A feature appears here only when the Architect has recorded that it needs no ADR, with the reason. The Developer gate (`scripts/check-gates.ps1`) accepts a feature with no ADR files only if it has a r
+ A feature appears here only when the Architect has recorded that it needs no ADR, with the reason. The Developer gate (`python scripts/pipeline.py gate`) accepts a feature with no ADR files only if it
```
```
- The Developer may start Feature 2 only when every ADR above that applies to Feature 2 (ADR-001 to ADR-005) is `accepted` and the work plan `pipeline/plans/feature-2-plan.md` is `Approved`. ADR-000 is 
+ The Developer may start Feature 2 only when every ADR above that applies to Feature 2 (ADR-001 to ADR-005) is `accepted` and the work plan `pipeline/plans/feature-2-plan.md` is `Approved`. ADR-000 is 
```

### `pipeline/memory/adr-memory-store.md` (1 lines changed)
```
- This is an ADR-style note for the memory tooling. It is not one of the product ADRs under `pipeline/decisions/adr/`, so it has no ADR number, no `_index.md` row, and is not checked by `scripts/check-g
+ This is an ADR-style note for the memory tooling. It is not one of the product ADRs under `pipeline/decisions/adr/`, so it has no ADR number, no `_index.md` row, and is not checked by `python scripts/
```

### `pipeline/orchestration.md` (13 lines changed)
```
- That one line is the only input. The **Orchestrator** (`.claude/agents/orchestrator-agent.md`) coordinates from there: it finds the feature's current phase from the artifacts' statuses (`scripts/pipel
+ That one line is the only input. The **Orchestrator** (`.claude/agents/orchestrator-agent.md`) coordinates from there: it finds the feature's current phase from the artifacts' statuses (`python script
```
```
- - **Entry gate:** run `scripts/check-gates.ps1 -Role Architect -Feature N`; it must pass (spec `Approved`). If not, stop and say so.
+ - **Entry gate:** run `python scripts/pipeline.py gate --role Architect --feature N`; it must pass (spec `Approved`). If not, stop and say so.
```
```
- - **Entry gate:** `scripts/check-gates.ps1 -Role Planner -Feature N` must pass (spec `Approved`, every ADR `accepted`).
+ - **Entry gate:** `python scripts/pipeline.py gate --role Planner --feature N` must pass (spec `Approved`, every ADR `accepted`).
```
```
- - **Coverage rule:** every `Must` functional requirement and every accepted ADR is covered by a task; every task has an owner and a done check; no dependency cycle. `scripts/check-plan.ps1 -Feature N`
+ - **Coverage rule:** every `Must` functional requirement and every accepted ADR is covered by a task; every task has an owner and a done check; no dependency cycle. `python scripts/pipeline.py plan --
```
```
- - **Entry gate:** run `scripts/check-gates.ps1 -Role Developer -Feature N`. It requires the spec Status to be `Approved` (signed off by a human), no `Must` requirement still `Proposed`, every ADR for 
+ - **Entry gate:** run `python scripts/pipeline.py gate --role Developer --feature N`. It requires the spec Status to be `Approved` (signed off by a human), no `Must` requirement still `Proposed`, ever
```
```
- - **Entry gate:** `scripts/check-gates.ps1 -Role Tester -Feature N` must pass.
+ - **Entry gate:** `python scripts/pipeline.py gate --role Tester --feature N` must pass.
```
```
- - **What it does:** writes and runs tests against the acceptance criteria (`AC-n`) and edge cases (`EC-n`) in the spec — not against what the code happens to do, but against what it was supposed to do
+ - **What it does:** writes and runs tests against the acceptance criteria (`AC-n`) and edge cases (`EC-n`) in the spec — not against what the code happens to do, but against what it was supposed to do
```
```
- | `pipeline-status.ps1 -Feature N` | Current phase, owner, who it is waiting on, next gate result and next action; with a plan, task counts by status, tasks in progress, and tasks ready to start |
+ | `python scripts/pipeline.py status --feature N` | Current phase, owner, who it is waiting on, next gate result and next action; with a plan, task counts by status, tasks in progress, and tasks ready
```

### `pipeline/phases.md` (6 lines changed)
```
- The one-page phase table. `pipeline/orchestration.md` describes each phase in detail; this file is the summary the Orchestrator and the humans read first. Check where a feature is with `powershell -No
+ The one-page phase table. `pipeline/orchestration.md` describes each phase in detail; this file is the summary the Orchestrator and the humans read first. Check where a feature is with `python scripts
```
```
- | 2 | ADR | Architect agent | Reviewer (design mode, phase 3) | Approved spec, accepted ADRs, rules, code facts | `pipeline/decisions/adr/ADR-NNN-*.md` (`proposed`) | `check-gates.ps1 -Role Architect`
+ | 2 | ADR | Architect agent | Reviewer (design mode, phase 3) | Approved spec, accepted ADRs, rules, code facts | `pipeline/decisions/adr/ADR-NNN-*.md` (`proposed`) | `python scripts/pipeline.py gate 
```
```
- | 4 | Work plan and agent blueprint | Architect agent (planner duty) | Reviewer (plan mode) | Approved spec, accepted ADRs | `pipeline/plans/feature-N-plan.md` | `check-gates.ps1 -Role Planner` | `che
+ | 4 | Work plan and agent blueprint | Architect agent (planner duty) | Reviewer (plan mode) | Approved spec, accepted ADRs | `pipeline/plans/feature-N-plan.md` | `python scripts/pipeline.py gate --rol
```
```
- | 5 | Build | Developer agent (and sub-agents named in the plan) | Build and tests | One plan task at a time, its spec rows and ADRs | Code, task status `Built` | `check-gates.ps1 -Role Developer` | T
+ | 5 | Build | Developer agent (and sub-agents named in the plan) | Build and tests | One plan task at a time, its spec rows and ADRs | Code, task status `Built` | `python scripts/pipeline.py gate --ro
```
```
- | 6 | Test | Tester agent (independent sub-agent writes tests) | `check-traceability.ps1` | Spec, ADRs (never the implementation) | Tests tagged `F<n>_AC_<m>`; evidence in the spec | `check-gates.ps1 
+ | 6 | Test | Tester agent (independent sub-agent writes tests) | `python scripts/pipeline.py traceability` | Spec, ADRs (never the implementation) | Tests tagged `F<n>_AC_<m>`; evidence in the spec | 
```
```
- | Script extensions | `check-gates.ps1 -Role Planner`, plan check in the Developer and Tester gates, `check-plan.ps1`, `pipeline-status.ps1` |
+ | Script extensions | `python scripts/pipeline.py gate --role Planner`, plan check in the Developer and Tester gates, `python scripts/pipeline.py plan`, `python scripts/pipeline.py status` |
```

### `pipeline/plans/_template.md` (1 lines changed)
```
- Small tasks, each with dependencies, an owner, and a check that says it is done. One file per feature (`feature-N-plan.md`); it replaces nothing in the spec or the ADRs. Phase 4 of `pipeline/orchestra
+ Small tasks, each with dependencies, an owner, and a check that says it is done. One file per feature (`feature-N-plan.md`); it replaces nothing in the spec or the ADRs. Phase 4 of `pipeline/orchestra
```

### `pipeline/rules/security-baseline.md` (1 lines changed)
```
- The remote is public. Run `scripts/check-push.ps1` (the `pre-push` hook does this when enabled). A finding blocks the push. A leaked secret is rotated first, and history is cleaned only with the owner
+ The remote is public. Run `python scripts/pipeline.py push` (the `pre-push` hook does this when enabled). A finding blocks the push. A leaked secret is rotated first, and history is cleaned only with 
```

### `scripts/pipeline_tools/adr_guard.py` (1 lines changed)
```
- """Port of scripts/guard-accepted-adr.ps1. Hook helper: asks before an accepted ADR is edited.
+ """Port of the retired scripts/guard-accepted-adr script (tag pre-S0). Hook helper: asks before an accepted ADR is edited.
```

### `scripts/pipeline_tools/gates.py` (1 lines changed)
```
- """Port of scripts/check-gates.ps1. Read-only entry gate check for a role and feature."""
+ """Port of the retired scripts/check-gates script (tag pre-S0). Read-only entry gate check for a role and feature."""
```

### `scripts/pipeline_tools/plan.py` (1 lines changed)
```
- """Port of scripts/check-plan.ps1. Read-only coverage check of a feature's work plan."""
+ """Port of the retired scripts/check-plan script (tag pre-S0). Read-only coverage check of a feature's work plan."""
```

### `scripts/pipeline_tools/push.py` (2 lines changed)
```
- """Port of scripts/check-push.ps1. Read-only scan of outgoing commits for secrets and sensitive details.
+ """Port of the retired scripts/check-push script (tag pre-S0). Read-only scan of outgoing commits for secrets and sensitive details.
```
```
- CR inside an added line stays in that line and is scanned (check-push.ps1 loses the text after it)."""
+ CR inside an added line stays in that line and is scanned (the retired check-push script lost the text after it)."""
```

### `scripts/pipeline_tools/status.py` (4 lines changed)
```
- """Port of scripts/pipeline-status.ps1. Read-only: reports phase, owner, gate and task progress."""
+ """Port of the retired scripts/pipeline-status script (tag pre-S0). Read-only: reports phase, owner, gate and task progress."""
```
```
- "Write pipeline/plans/feature-N-plan.md from the template, then run check-plan.ps1.",
+ "Write pipeline/plans/feature-N-plan.md from the template, then run python scripts/pipeline.py plan.",
```
```
- "Finish the plan, run check-plan.ps1, set In Review."), 0
+ "Finish the plan, run python scripts/pipeline.py plan, set In Review."), 0
```
```
- "Tester writes tests from the spec, runs them, then runs check-traceability.ps1.",
+ "Tester writes tests from the spec, runs them, then runs python scripts/pipeline.py traceability.",
```

### `scripts/pipeline_tools/traceability.py` (1 lines changed)
```
- """Port of scripts/check-traceability.ps1. Read-only: finds AC/EC IDs with no tagged test."""
+ """Port of the retired scripts/check-traceability script (tag pre-S0). Read-only: finds AC/EC IDs with no tagged test."""
```

### `scripts/tests/test_cli_and_parity.py` (line count 335 -> 203)

### `scripts/tests/test_guard_shell.py` (1 lines changed)
```
- ("powershell -NoProfile -File scripts/pipeline-status.ps1 -Feature 2", ALLOW, "IR-9"),
+ ("python scripts/pipeline.py status --feature 2", ALLOW, "IR-9"),
```

## Not edited, still naming a script (allowlist)

* `pipeline/decisions/adr/ADR-006-write-pipeline-tools-in-python.md`
* `pipeline/decisions/adr/ADR-012-separate-framework-generated-output-and-product-in-stages.md`
* `pipeline/decisions/adr/ADR-013-retire-the-powershell-pipeline-scripts-before-the-layer-move.md`
* `pipeline/features/feature-2-parts-reservation.md`
* `pipeline/plans/feature-2-plan.md`
* `scripts/check-gates.ps1`
* `scripts/check-plan.ps1`
* `scripts/check-push.ps1`
* `scripts/check-traceability.ps1`
* `scripts/guard-accepted-adr.ps1`
* `scripts/pipeline-status.ps1`

## Problems

none: no edited file still matches the retirement regex
