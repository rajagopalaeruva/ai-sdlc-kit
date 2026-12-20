# AI SDLC plan (re-plan of 2026-12-10)

Replaces the wave plan of 2026-12-09 (kept in `archive/PLAN-wave-plan-2026-12-09.md`; history in `archive/SESSION-BRIEF-2026-12-09.md`).
Current state: `handoff/FRAMEWORK-STATE.md` and `handoff/PRODUCT-STATE.md`. Read those, not this file, to resume.

## 1. Goal

One unified AI SDLC with three workflows, and one scenario run for each:

| # | Workflow | Scenario | Definition status |
|---|---|---|---|
| 1 | New feature | run 1 SLA tracking (feature-004), run 2 work order list filter (feature-005), run 3 paging of technician jobs (feature-006, done) | `feature.yaml` 0.5.0 (delivery stages, `findings:` key) |
| 2 | Brownfield discovery | ServiceForge: `discovery-001` done once before this plan; run 4 = `discovery-002` rescan after a one-file change (`handoff/RUN-PLAN-4.md`) | `discovery.yaml` 0.3.0 |
| 3 | Modernization | Java 17 to Java 21 only | `migration.yaml` 0.2.0 draft: stages assessment, poc, transformation, validation, delivery, cutover; guides only for the 3 delivery stages |

Done means: each flow completes its scenario with gates and evidence, and the known gaps are recorded. It does not mean zero findings.

## 2. Two sessions, one loop

| | Framework session | Product session |
|---|---|---|
| Opened in | `ai-sdlc-kit/` (git, no guards) | `ServiceForge/` (guards on) |
| Reads first | `handoff/FRAMEWORK-STATE.md` | `handoff/PRODUCT-STATE.md` and the current `handoff/RUN-PLAN-<n>.md` |
| Does | Fixes, KADRs, stage scripts, run plan for the product | Runs one scenario with the guards active |
| Writes | Framework files, `FRAMEWORK-STATE.md`, `RUN-PLAN-<n>.md` | `PRODUCT-STATE.md`, `FINDINGS-<n>.md`, the workflow folder |
| Never | Runs product scenarios | Edits framework or protected files |

Loop: framework session prepares `RUN-PLAN-n` -> product session runs it and writes `FINDINGS-n` -> product session decides continue or stop by the rules below -> framework session triages findings into fixes -> new framework tag -> `RUN-PLAN-(n+1)`.
The owner moves between sessions. The handoff files carry the state, so any session can be a new chat. A2A between agents is deferred.

Stop rules (product session): stop on a guard bypass, lost or corrupted state, a wrong gate result, or a missing stage. Log and continue on wording, cosmetic and tool-friction findings. At most 3 framework-fix loops per flow, then the owner decides.

Client: Kiro IDE for both. Before the first product run, run `guard-selftest` from an IDE chat to confirm the guards fire there. If the IDE fails that, or cannot call checker sub-agents, switch to kiro-cli and record it.

## 3. Order of work

Status 2026-12-20 (replaces the dated table below, which is kept as history): all three flows ran at least once and the final pass is done. Feature flow: runs 1 to 3, then run 7 (SLA tracking on the React stack, `feature-004`, PR #9). Discovery: runs 4, 8 and 10 (`discovery-002`, `-003`, `-004`), run 9 a candidate LLM pass. Migration: run 5 (`migration-001` to `-003`, Java 21, Spring Boot 4, React). Run 6 was the greenfield run on a scratch project. Frozen tags `fw-final` to `fw-final8` (last `fw-final8`; `main` is ahead by the portability commit `b660743`, untagged). Findings of runs 8 to 10 are triaged (`handoff/TRIAGE-NOTE.md`): two stay open, F10-2 (a) and F10-6. Portability to a Python and React repo is checked and fixed (`handoff/PORTABILITY-NOTE.md`). Remaining work is in `handoff/TASKS.md`: kit packaging (this file, `README.md`, `INSTALL.md`), the sub-agent cost demo (needs the owner's written cost approval), the memory experiment decision, housekeeping, owner items.

Update 2026-12-13: "loop" now means a framework-fix loop inside one flow (at most 3 per flow), not one flow. Each flow is: run, findings, fix loop, new tag, next run.

| Flow | Runs | Fix loops | Status (2026-12-13) |
|---|---|---|---|
| 1 feature | run 1 `fw-run2`/feature-004 (PR #2), run 2 `fw-run3`/feature-005 (PR #3), run 3 `fw-run4`/feature-006 (PR #4); owner reviews and closes the PRs without merging, main integration after the final pass | loops 1 and 2 done (`fw-run3`, `fw-run4`); no loop 3 (owner, 2026-12-14); F3-19 and F3-20 fixed in `fw-run5` (`9f22eff`); F3-13, F3-16, F3-17, F3-18 stay deferred | done (time-box: moved to flow 2 with P2/P3 findings open) |
| 2 discovery | none yet; `RUN-PLAN-4.md` READY (DRAFT 1 reviewed once) | fix loop 1 of flow 2 done: round 1 (F4-1 `impact --to`, F4-2 refresh keeps ids, F4-3 verdict name, guide paragraph, retrieval logging; `d2c94f2`), round 2 (`audit-log` memory kind; `de0ddaf`), tag `fw-run6` on `de0ddaf` | RUN-PLAN-4 READY; next: product session runs `discovery-002` on `fw-run6` |
| 3 migration | none yet; `RUN-PLAN-5.md` READY (reviewed once; three runs in one plan: `migration-001` Java 17 to 21, `-002` Spring Boot 3.2.5 to 3.5.x to 4.x, `-003` Angular 17 to React, in that order, each its own workflow, branch, rollback tag and PR) | framework build done (`d37022c`: `migration` state type, `migration.yaml` 0.3.0 active, guides in `stages/migration/`, `FLOW3-DESIGN-A.md`); `cutover.md` record commit R3 (`f7fac32`); tag `fw-run7` on `f7fac32`, created locally, owner publishes | RUN-PLAN-5 READY; next: owner publishes `framework/loop1-flow1` and `fw-run7`, then the product session runs `migration-001`. `discovery-003` (baseline refresh) deferred to the next plan |
| final pass | order (owner approved 2026-12-14, base open): (1) publish `fw-run8` and `fw-run9`, product-config fixes (F5-9, F5-18, F5-19, F5-23); (2) migration stack stays on `demo/migration-*` (cutover is a tag, no merge to `main`) and is the base for the final pass; (3) feature scenario again on the migrated stack (SLA tracking, the old feature-004 branch is the reference); (4) `discovery-003` last, once, after (3) | not started; open: which commit is the base of the final-pass feature run (tip of `demo/migration-react` plus the framework tag) |

Rule for deferred items: pull one in when the next flow exercises it or a goal's "done" claim depends on it; otherwise it stays deferred.

The numbered list below is the original order (kept for history; items 3 and 4 are now flows 2 and 3):

1. **Loop 0, settle the base.** Owner decides the merge of `framework/wave9-followups` into `main` (nothing pushed) and tags the result `fw-run1`. Framework session checks that it can edit `ServiceForge/ai-sdlc` from the kit session and how protected files are changed (owner-run script path).
2. **Loop 1, flow 1 (feature).** Framework: delivery stage (KADR-003, WF-1, WF-5), spec change and rework cap 2 per target stage (KADR-007, group 5), `metrics.md` writer (ST-6), finish group 4 guards. Product: run the feature scenario. One memory-retrieval check.
3. **Loop 2, flow 2 (discovery).** Product: validator-agent live call check, selective rediscovery test (change one file, re-scan), `audit.md` and `metrics.md` for discovery. Re-run discovery on the frozen framework tag.
4. **Loop 3, flow 3 (migration).** Framework: `migration.yaml` 0.3.0 (assessment, poc, transformation, validation, delivery stages, cutover; rollback is a procedure and a poc output) with stage guides in `stages/migration/` (built, `d37022c`). Product (owner decision 2026-12-14): three runs from one plan, each its own workflow and branch: Java 17 to 21 (JDK 21 in `~/.jdks`, `JAVA_HOME` only on that branch), then Spring Boot 3.2.5 to 4.x via 3.5.x, then Angular to React (Playwright parity). See `handoff/FLOW3-DESIGN-A.md` and `handoff/RUN-PLAN-5.md`.
5. **Final pass.** Run each scenario once more on one frozen tag. This is the Wave 9 demonstration.

## 3b. End state and final-pass additions (owner, 2026-12-14)

End state of the kit: three workflows plus the memory pipeline; usable for greenfield, brownfield and migration projects; deterministic with low token use; improvable iteratively; failures can be troubleshot and flows understood. Decisions:

- Greenfield stays a non-goal as a workflow. It is the feature flow on an empty repo with discovery skipped, proven once on a small scratch project (this also tests use outside ServiceForge).
- Token and gain claim for memory is measured with and without the memory pipeline. Main experiment: architect stage only, same frozen spec and base, memory off and memory on (injection only), 3 runs each, scored by a script against a checklist of known records, plus credits and tokens. Confirmation: one full SLA rerun pair. The architect search tool (F1-2) is a third arm only if injection gains little because records are missed.
- Retrieval golden set: about 10 queries (feature design, discovery, migration, bug history), each with must-have and must-not ids; tune on 6, hold out 4; node test with a threshold.
- Memory refresh: the Stop hook already syncs after each turn; add an explicit `memory stale` check at workflow done (cutover for migration) and a manual sync after the docs update of a migration.
- Stores: JSON stays the supported default; Chroma and Qdrant (podman, ports 8000 and 6333) are compared on the golden set.
- Improvement proposals are recommend-only: a script builds `candidates.md` from audit, metrics, state, guard and retrieval logs; one LLM pass proposes causes and fixes citing the rows; the owner approves; checked by replay on runs 1 to 5 (recall of known FINDINGS). Needs the group G trace first.
- Group G items 3 to 5 and the `metrics.md` trace summary are in the final pass.
- Memory demo is built against the two Module B references (B1 architecture, B2 design to build); see `handoff/FRAMEWORK-STATE.md`.

## 4. Scope by the 12 platform goals

| # | Goal | Now | Deferred |
|---|---|---|---|
| 1 | Unified SDLC | feature, discovery, migration (0.3.0, built) | Greenfield workflow (explicit non-goal in this pass) |
| 2 | Automated discovery | validator call check, rediscovery test | Reviewer mode for discovery documents |
| 3 | Technology transformation | Java 17 to 21, Spring Boot 3.2.5 to 4.x, Angular 17 to React (owner decision 2026-12-14) | baseline refresh after the migrations (`discovery-003`) |
| 4 | Reusable agents and skills | done | fix only what runs expose |
| 5 | Resumable execution | fix ST-3, ST-4, ST-10 when flow 1 needs them | |
| 6 | Knowledge retention | one retrieval check | memory fed from `knowledge/`, provenance fields, 7 failing memory tests (Wave 6) |
| 7 | Context efficiency | same retrieval check | token budgets (policies are `null`, Wave 7) |
| 8 | Deterministic quality | group 4, group 1, group 5 | |
| 9 | Iteration control | rework cap per target stage | per agent and skill policies, gate enforcement of `max_iterations` |
| 10 | Observability | `metrics.md` writer | OpenTelemetry export, budget against actual (run measurement is Wave 5 in ADR-011; OpenTelemetry is in no wave; traces, `usage-log` and `metrics.md` are built) |
| 11 | Security | built guards, group 4 | group 3 agent write limits (AG-12), prompt-injection rule, redaction, approval audit log |
| 12 | Extensibility | proven by adding migration | extraction and distribution (Wave 8) |

The final claim for goals 6, 7 and 10 is "designed and partly implemented", not "achieved".

## 5. Deferred list (single place)

- P1 group 2+6 (approval fields, `artifacts` hashes) and group 3 (agent limits): only if a run hits them. Note: since F1-13 no command writes `artifacts`; only the 7 older imported or migrated workflows have entries, so "changed after approval" is checked for those only. Decide before the final pass whether that claim is needed.
- Pulled into feature fix loop 2 (owner, 2026-12-13): F1-2 (architect memory search tool), F2-14 (`status` wrong phase at `test`), F2-13 (traceability counts IDs after the spec evidence section, lists waivers twice).
- Still deferred from FINDINGS-2: F2-1 (run plan premise, a process rule in A4), F2-3, F1-1, F1-7, F1-8, `gh` guard rule and PR-from-flow (owner edits).
- GD-8 and the GD-3 leftovers (guard hardening). KADR-006 text change needs the owner's OK.
- P2 and P3 findings in the evidence file, unless a run is blocked.
- ADR-010 Copilot guard. A2A between agents. Bug and tech-debt workflows.
- Wave 6 to 8 items in section 4. Waves renumbered later.
- Open housekeeping: KADR-001 status, ADR-015 index copy (verify), (done 2026-12-20: the kit's reference copy of `ai-sdlc/` was retired). Done 2026-12-20: KADR-001 and KADR-002 accepted, ADR-015 index row checked (accepted in file and index, no second copy), `ARCHITECTURE.md` observability row follows ADR-011 (wave 5) and the plan no longer says wave 7.

## 6. Working rules (cost and safety)

- Each tool call re-reads the chat. Keep chats short: one committed group or one loop, then a new chat from the state file.
- A chat can close at any time. Update the state file after each approved step, commit or stage gate, record chat decisions in it in the same turn, and write each finding when it happens. After about 60 tool calls or at the end of a loop, write the state and open a new chat.
- No polling loops. Start long runs detached with output to a file, read the result once, at most 3 no-wait checks. No `Start-Sleep` (the IDE shell cuts waits of 2 s or more).
- Full suite: `python -m unittest discover -s ai-sdlc/scripts/tests` (~150 s), once before a commit. Targeted classes first.
- Edit with `str_replace`, not PowerShell string replacement. Read with offset and limit.
- Sub-agents only for independent review (one per artifact version, short brief), long read-only triage, and test runs that return a short summary.
- Maker writes, an independent agent reviews. The owner approves. Commit only when the owner says, staging files by name. Never port 8080. Report a refused write verbatim.
- Do not switch, push, merge, tag or delete branches without the owner.
