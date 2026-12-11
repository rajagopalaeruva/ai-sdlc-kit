# AI SDLC plan (re-plan of 2026-12-10)

Replaces the wave plan of 2026-12-09 (kept in `archive/PLAN-wave-plan-2026-12-09.md`; history in `archive/SESSION-BRIEF-2026-12-09.md`).
Current state: `handoff/FRAMEWORK-STATE.md` and `handoff/PRODUCT-STATE.md`. Read those, not this file, to resume.

## 1. Goal

One unified AI SDLC with three workflows, and one scenario run for each:

| # | Workflow | Scenario | Definition status |
|---|---|---|---|
| 1 | New feature | SLA tracking (owner may pick another small feature) | `feature.yaml` 0.3.0, no delivery stage yet |
| 2 | Brownfield discovery | ServiceForge | `discovery.yaml` 0.2.0, `discovery-001` done once |
| 3 | Modernization | Java 17 to Java 21 only | `migration.yaml` 0.1.0 draft, no stage guides |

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

1. **Loop 0, settle the base.** Owner decides the merge of `framework/wave9-followups` into `main` (nothing pushed) and tags the result `fw-run1`. Framework session checks that it can edit `ServiceForge/ai-sdlc` from the kit session and how protected files are changed (owner-run script path).
2. **Loop 1, flow 1 (feature).** Framework: delivery stage (KADR-003, WF-1, WF-5), spec change and rework cap 2 per target stage (KADR-007, group 5), `metrics.md` writer (ST-6), finish group 4 guards. Product: run the feature scenario. One memory-retrieval check.
3. **Loop 2, flow 2 (discovery).** Product: validator-agent live call check, selective rediscovery test (change one file, re-scan), `audit.md` and `metrics.md` for discovery. Re-run discovery on the frozen framework tag.
4. **Loop 3, flow 3 (migration).** Framework: thin `migration.yaml` (assessment, compatibility, PoC, transform, validate, cutover, rollback) with stage guides. Product: run Java 17 to 21 on its own branch (JDK 21 in `~/.jdks`, `JAVA_HOME` only on that branch).
5. **Final pass.** Run each scenario once more on one frozen tag. This is the Wave 9 demonstration.

## 4. Scope by the 12 platform goals

| # | Goal | Now | Deferred |
|---|---|---|---|
| 1 | Unified SDLC | feature, discovery, migration (thin) | Greenfield workflow (explicit non-goal in this pass) |
| 2 | Automated discovery | validator call check, rediscovery test | Reviewer mode for discovery documents |
| 3 | Technology transformation | Java 17 to 21 | Spring Boot 4, Angular to React |
| 4 | Reusable agents and skills | done | fix only what runs expose |
| 5 | Resumable execution | fix ST-3, ST-4, ST-10 when flow 1 needs them | |
| 6 | Knowledge retention | one retrieval check | memory fed from `knowledge/`, provenance fields, 7 failing memory tests (Wave 6) |
| 7 | Context efficiency | same retrieval check | token budgets (policies are `null`, Wave 7) |
| 8 | Deterministic quality | group 4, group 1, group 5 | |
| 9 | Iteration control | rework cap per target stage | per agent and skill policies, gate enforcement of `max_iterations` |
| 10 | Observability | `metrics.md` writer | OpenTelemetry, traces, token monitoring (Wave 7) |
| 11 | Security | built guards, group 4 | group 3 agent write limits (AG-12), prompt-injection rule, redaction, approval audit log |
| 12 | Extensibility | proven by adding migration | extraction and distribution (Wave 8) |

The final claim for goals 6, 7 and 10 is "designed and partly implemented", not "achieved".

## 5. Deferred list (single place)

- P1 group 2+6 (approval fields, `artifacts` hashes) and group 3 (agent limits): only if a run hits them.
- GD-8 and the GD-3 leftovers (guard hardening). KADR-006 text change needs the owner's OK.
- P2 and P3 findings in the evidence file, unless a run is blocked.
- ADR-010 Copilot guard. A2A between agents. Bug and tech-debt workflows.
- Wave 6 to 8 items in section 4. Waves renumbered later.
- Open housekeeping: KADR-001 status, ADR-015 index copy (verify), retire the kit's reference copy of `ai-sdlc/`, `ARCHITECTURE.md` wave number for observability (says 5, plan said 7).

## 6. Working rules (cost and safety)

- Each tool call re-reads the chat. Keep chats short: one committed group or one loop, then a new chat from the state file.
- A chat can close at any time. Update the state file after each approved step, commit or stage gate, record chat decisions in it in the same turn, and write each finding when it happens. After about 60 tool calls or at the end of a loop, write the state and open a new chat.
- No polling loops. Start long runs detached with output to a file, read the result once, at most 3 no-wait checks. No `Start-Sleep` (the IDE shell cuts waits of 2 s or more).
- Full suite: `python -m unittest discover -s ai-sdlc/scripts/tests` (~150 s), once before a commit. Targeted classes first.
- Edit with `str_replace`, not PowerShell string replacement. Read with offset and limit.
- Sub-agents only for independent review (one per artifact version, short brief), long read-only triage, and test runs that return a short summary.
- Maker writes, an independent agent reviews. The owner approves. Commit only when the owner says, staging files by name. Never port 8080. Report a refused write verbatim.
- Do not switch, push, merge, tag or delete branches without the owner.
