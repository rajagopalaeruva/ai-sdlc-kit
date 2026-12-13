# Loop 2 design B: A4 text, A5 usage log, part B (memory, ADR numbers, F2-13, F2-14, F1-2)
Status: DRAFT 1, APPROVED by the owner with the recommendations (2026-12-13, see "Owner answers"). Read-only analysis done; no code written, no independent review of the design. ServiceForge checked: branch `framework/loop1-flow1`, HEAD `ca10312`, tree clean (not switched).
Sources: `FINDINGS-2.md`, `LOOP2-HANDOFF.md`, `PLAN.md` section 6, framework code under `ServiceForge/ai-sdlc/`. Paths below are relative to `ServiceForge/ai-sdlc/` unless noted.

## Guard facts checked in `scripts/pipeline_tools/guard_shell.py`
- Line 245: `git push` is denied in every form (IR-1), so `--dry-run` is denied too. Line 255: `git commit --amend` is denied (IR-1). Neither rule changes in this loop.
- `git ls-tree`, `git for-each-ref`, `git rev-list` match no rule (IR-9 allow). `mvn test` is allowed; only `server.port=8080`, `spring-boot:run` without a port and `mvn clean` (ASK) are caught (lines 298 to 308).

## A4 text fixes
All four are text edits (no code). Installed copies under `.claude/` and `.kiro/` follow by `aisdlc.py init`.

| Id | Cause | Change | Files |
|---|---|---|---|
| F2-18 | RUN-PLAN-2 item 7 asked the agent for `git push --dry-run`; the guard denies it by design. | `push-review.md` and `pull-request.md`: the owner runs `git push --dry-run origin <branch>` in his terminal and pastes the output; the agent never runs it. Same sentence in the kit run-plan rule (see F2-1). | `stages/delivery/push-review.md`, `stages/delivery/pull-request.md` |
| F2-19 | The push-review report quoted the owner's author email; `push --strict` then flags the report itself (WARN, exit 1) on R2. Amending is blocked, so the owner had to amend. | `git-push-review-agent.md`: name authors by name only, never quote an email or any value the scanner flags; say "flagged value omitted". `pull-request.md` step for R2: if `push --strict` reports WARN or BLOCK on the R2 report, the agent does not amend (IR-1) and does not make a new commit to hide it (the scan reads history). It tells the owner. The owner either amends R2 in his own terminal while R2 is unpushed and the agent re-scans, or accepts a reviewed WARN and records it in `push-review.md`. | `agents/git-push-review-agent.md`, `stages/delivery/pull-request.md` |
| F2-11 | A tester sub-agent ran Maven in the foreground for 60 minutes, timed out, left 3 test files and no report. | `build-and-test.md` and `tester-agent.md`: run `mvn` detached (`Start-Process` with output redirected to a file), read the file once, at most 3 no-wait checks (PLAN.md section 6), never `Start-Sleep`; write the results so far into the evidence file before any run that can take long; give every sub-agent brief a time limit (proposed 20 minutes) and the detached-run instruction. `orchestration.md` "Delegation to sub-agents": after a timeout the orchestrator (1) runs `git status` and lists side effects (new files, edited plan cells), (2) reads any partial evidence, (3) re-dispatches once with a narrower brief (only the open rows), (4) if that also fails, does the remaining rows itself, and records the timeout in `audit.md`. | `stages/testing/build-and-test.md`, `agents/tester-agent.md`, `docs/orchestration.md`, `agents/orchestrator-agent.md` (one line) |
| F2-1 | RUN-PLAN-2 named a list endpoint that did not exist; nobody checked it against the code. | Process rule in the kit, not in the framework: `handoff/PROMPT-framework.md` and the RUN-PLAN-3 skeleton get a "Premise check" step: before status READY, the framework session greps the code for every endpoint, class and file the scenario names, records the evidence (file:line) in the plan, and corrects the scenario if a premise is false. | kit `handoff/PROMPT-framework.md`, `handoff/RUN-PLAN-3.md` (later) |

Open check for coding: read `pipeline_tools/push.py` to see whether author emails in commit metadata (not only file text) are scanned. If yes, the F2-19 text must also say that the owner's own commits can trigger the WARN and how it is reviewed.

## A5 usage log across sessions (F2-20)
Current code: `pipeline_tools/usage_log.py` reads one session (`--session`, default latest). `stage_windows()` builds one window per stage from `first_started` to `completed`; `attribute()` puts a turn in the latest-started window that contains its start time, else `outside stages`. `state metrics` (`aisdlc.py:551`, `state.py:1016 metrics_entry`) has no credits line.

### Design
1. **All sessions in the workflow date range.** New `find_sessions(root)` in `run_summary.py` (same match as `find_session`: `workspacePaths` equals the root, `messages.jsonl` exists) returning every match. The range of a workflow is the earliest stage `first_started` (or `started`) to the latest `completed` (or now when a stage is open). Skip a session whose `messages.jsonl` mtime is before the range start (cheap filter, no read). Read the rest with `read_turns`, keep turns whose start lies in the range of at least one workflow.
2. **Human-wait turns go to a stage (F2-20).** Rule, applied after the window rule fails: a turn that starts inside a workflow range but in no stage window belongs to the stage that most recently completed before the turn starts (the stage whose gate the human is deciding, or the commit and PR work that follows it). A turn before the first stage start, or after the last completion, stays `outside stages`. A turn in a gap between two workflows' ranges is `outside stages`. The rule is approximate and the log says so.
3. **Log layout.** `usage-log.md` keeps the per-session header lines but the main table becomes per workflow: `| Workflow | Stage | Sessions | Turns | Credits | Agent time (s) | Tool calls |`, plus a line `Sessions read: N (range <from> to <to>)`. The per-turn table covers the latest session only (as now) to keep the file small. Credits stay credits (Kiro records no tokens).
4. **Credits per stage in `metrics.md`.** `state metrics` reads the per-stage table of `sdlc-docs/usage-log.md` by header name (no import of `pipeline_tools` from `aisdlc_lib`; the log is the interface) and writes one new line in each stage block: `- Credits: 3.42 (from usage-log at 2026-12-12 15:31 UTC, 4 sessions)`. The time is the log's `Updated` line. `unavailable` when the log is missing, has no row for this workflow and stage, or cannot be read. The text in `state-and-audit.md` and the `metrics.md` header says: the line can be stale, because turns after the block is written (the approval turn, rework, later stages that are redone) can belong to the stage; run `pipeline.py usage-log` by hand first for a fresh number. `metrics.example.md` gets the line.
5. **Hook cost.** The Stop hook runs on every turn. Reading every session each time is too slow with 156 session folders. In hook mode: use the range filter above, read at most 20 session files and 100 MB in total, otherwise write a `large` reason (the existing `MAX_HOOK_BYTES` pattern) and ask for the manual run. By hand: no limit.
6. Output stays numbers and allowlisted names only (no message text, no absolute paths), as in the current design.

### Tests (new, in `tests/test_usage_log.py` and `tests/test_state.py`)
Two fake sessions in a temp Kiro home with turns in different stages; a turn between stage-done and the next start (assigned to the finished stage); a turn before the first stage (outside); a session outside the range (not read); the hook cap; metrics line with a log, without a log, with a log without that stage; stale wording present.

## Part B
### F1-14 memory feature filter (`tools/memory_pipeline/src/record.mjs:7`)
Cause: `FEATURES = [1, 2, "all"]` is a fixed list; `validateRecord` (line 58) discards any record whose `feature` is 3 or higher with `bad feature: N`. `extract.mjs` produces features from the source config (line 106) and from "Affected feature N" in bug files (line 262), so a feature 3, 4 or 5 record is dropped at sync. Related: `cli.mjs:85` and `core.mjs:25` default the query filter to `[1, "all"]`, so a query for a later feature does not see features 2 to 5 unless `--features` is given.
Fix: `feature` is valid when it is a positive whole number or `"all"` (drop the list; keep an upper bound of 9999 to refuse junk). Tests in the existing node suite: feature 3 and 12 accepted, 0, -1, 1.5, "2", null refused. Query default: leave as is (changing it changes the replay premise that the existing experiments pin); document `--features 1,2,3,4,5,all` in the cli header and in the architect guide. The source file `sdlc-docs/memory/config/extract-sources.json` lists only feature-001 and feature-002 decisions; feature-003 to 005 are not sources. That is a project config change on branches that hold those files, so it is **not** in this fix (question Q4).
Run: `node --test` in `tools/memory_pipeline` (read `package.json` first). The python full suite does not run these.

### F2-5 ADR number collision
Cause: `skills/bug-analysis-skill/scripts/next_id.py adr` takes the highest number in the two ADR folders of the current checkout only. Two open branches both take the next number (ADR-018 on `demo/sla-tracking` and on `demo/wo-list-filter`). The "makers have no shell" half of F2-5 is by design (decision: not a bug).
Fix: for `adr`, also read the ADR file names on other branches without a checkout: `git for-each-ref --format=%(refname) refs/heads refs/remotes`, then `git ls-tree -r --name-only <ref> -- <the two ADR folders>`, parse `ADR-(\d+)-`. Next number = highest over the checkout and all refs plus one. Output gets one extra line (and a `seen_on` key with `--json`) naming the branch that holds the highest number when it is not the checkout. If `git` is missing or fails, fall back to the checkout alone and print `other branches not checked`. Read-only git commands (guard: allowed). A `--no-git` flag keeps the old behaviour for tests. Limit: a branch cut and numbered later on another machine and not pushed stays invisible; the owner still checks at merge (known in `FINDINGS-2` owner items). Update the architect guide line 81 and the skill's `SKILL.md` line 33 text (3 copies of `next_id.py` via `init`).
Tests: temp git repo with two branches that each hold different ADR numbers.

### F2-13 traceability (`pipeline_tools/traceability.py`)
Cause: line 31 counts every table row that starts with `| AC-n |` or `| EC-n |` anywhere in the spec, including the test evidence rows in section 14, so ids are counted twice and `waived` gets the id twice (73 became 76).
Fix: keep the first row per (kind, number) and ignore later rows; the priority comes from the requirements table (first occurrence). This avoids depending on section names, so legacy and older specs behave the same. `ids` then equals the number of distinct ids. Tests: spec with an evidence section repeating `AC-12`, waive list printed once, count 73 stays 73.

### F2-14 `status` shows the wrong phase (`pipeline_tools/status.py`)
Cause: the phase comes from the spec status word and the plan status (`Approved` with plan `Approved` gives "5 Build"). Nothing sets spec status to `Implemented` in the 12-stage flow, so at `test` and later it still says Build.
Fix: when `<workflow>/state.json` exists and is readable, read `current_stage` and that stage's `phase` and `status` and print them as the phase (`Current phase : test (in_progress)`), and set owner and next action from a small stage table in `status.py` (maker per stage and one-line next action, for the 12 feature stages; unknown stage: print the stage and `see state resume`). Add a line `Spec status` unchanged. Without state.json (legacy features) the old logic stays. The `gate` and `tasks` lines stay. Tests: state at `test`, at `review`, no state.json (old output unchanged), unreadable state.json (falls back).
Check before coding: the allowed values of stage `phase` in state.json (`state.py:22` lists the key; its content is read at coding time).

### F1-2 architect memory search tool
Cause (from the run evidence, not yet proven in code): `aisdlc.py:133` maps both `read` and `search` to the single Kiro tool `read`, and the generated `.kiro/agents/architect-agent.json` has `"tools": ["read","write"]`. In both runs the architect reported no grep or search tool (run 1: "needed loading"; run 2: only line-range reads) and read the whole `decisions.md`. The Claude mapping (`CLAUDE_TOOL`, line 105) does give `Grep` and `Glob`, so the gap is Kiro only.
Options:
- A (proposed): in `kiro_agent`, map `search` to the Kiro tools for grep and glob in addition to `read`, and add them to `allowedTools` (read-only). Cost: the generated JSON of every agent that lists `search` changes (9 agents), and the tool names must be right. **I could not confirm the Kiro tool names from the docs in this session (two fetches returned nothing).** Coding must start with a live check: one scratch agent with the new names, ask it to grep a file, and read the result once. If the names are wrong, A is dropped.
- B: the orchestrator runs the memory query (`node src/cli.mjs query --text ...`) and puts the hits in the architect brief. Needs node and a built store on the machine; adds a step to every adr stage.
- C: do nothing and accept friction (P3).
Recommendation: A with the live check; fall back to C and record "Kiro tool names unverified" if the check fails. B is a later memory item (retrieval logging belongs to flow 2).
Tests: `test_s1b.py` style check that the generated Kiro JSON contains the new tools for `search` agents and not for agents without it; `init --check`.

## Order of work after approval
1. A4 text (no code), then part B small fixes (F1-14, F2-13, F2-14, F2-5), then F1-2 (live check first), then A5.
2. Targeted tests per piece, one independent review of the whole diff, fix, one full suite, owner decides the commit (files by name).
3. Update `FRAMEWORK-STATE.md` after each approved step. Open a new chat after about 60 tool calls.

## Questions for the owner
- Q1 (A5): is the rule "a turn in a gap goes to the stage that most recently completed" acceptable, or should human-wait turns have their own line per workflow?
- Q2 (A5): hook cap of 20 files and 100 MB, then a manual run. Acceptable?
- Q3 (A4 F2-11): sub-agent time limit 20 minutes in the brief, one narrow re-dispatch, then the orchestrator does the rest. Acceptable?
- Q4 (F1-14): feature-003 to 005 decisions are not memory sources. Leave to the product session (project config), yes or no?
- Q5 (F1-2): option A with a live check first, yes or no?
- Q6 (F2-5): scanning other branches in `next_id.py`, yes or no (alternative: only a text note to renumber at merge)?

## Owner answers (2026-12-13): approved with the recommendations
DESIGN APPROVED for coding (draft 1, no independent review of the design; the code gets one review).
- Q1 yes: gap turns go to the stage that most recently completed; turns before the first start or after the last completion stay `outside stages`; the log says the rule is approximate.
- Q2 yes: the mtime filter (skip sessions whose `messages.jsonl` was last written before the range start) applies in hook and manual mode and is the first defence; the 20 files and 100 MB cap is the safety net in hook mode only.
- Q3 yes: the 20-minute limit is a number in each sub-agent brief (the orchestrator may raise it for a known slow suite), one narrow re-dispatch, then the orchestrator does the rest; the timeout goes into `audit.md`.
- Q4 yes: leave feature-003 to 005 memory sources to the product session; add one line about it to the RUN-PLAN-3 notes.
- Q5 yes: F1-2 option A, gated: the live check of the Kiro tool names comes first; if the names are wrong, drop A and record F1-2 as deferred. Review must check that agents without `search` stay unchanged in the generated JSON.
- Q6 yes: `next_id.py adr` scans other branches (read-only git, fallback to the checkout, prints the branch that holds the highest number, `--no-git` for tests).

## Notes on the source files
- `FINDINGS-2.md` has two `## Findings` tables (the first is empty). Not changed here; the product session owns that file. The triage table is now filled.
- A full read of `FRAMEWORK-STATE.md` was cut at 30000 characters; the first bullet and the loop 2 bullets were read.
