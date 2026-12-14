# Fix loop 2 (flows 2 and 3): design note (DRAFT 1, not reviewed)
Written by: framework session, 2026-12-14. For the owner to approve before any code. Paths are under `ServiceForge/ai-sdlc/` unless stated. Input: `FINDINGS-4.md` (F4-4 to F4-13) and `FINDINGS-5.md` (F5-1 to F5-23, the open items in its top decision line). Owner decision (2026-12-14): one batch, one new framework tag (name proposed `fw-run8`, owner confirms). F4-9 stays deferred; F4-6 is a tool quirk (no fix).
Status of the checking: items marked "checked" were read in code or config in this session. Items marked "NOT CHECKED" need a code read before the design is final; they are listed again under "Next".

## What exists (checked)
- Agent tools (`.kiro/agents/*.json`, `tools`): `architect-agent` and `reviewer-agent` have `read, grep_search, file_search, write` only (no shell, no web tool). `developer-agent`, `tester-agent`, `bug-agent` have `shell` too. `orchestrator-agent` has `shell` and the sub-agent tools. This is the cause of F5-11, F5-13 and F5-17.
- `discovery run-commands` (`scripts/aisdlc_lib/discovery.py:719`): stores `name, command, cwd, exit_code, seconds, tail` (last 20 lines, `:753`) per command in `RESULTS` = `sdlc-docs/knowledge/discovery/validation-commands.json` (`:25`), a tracked file. It needs a clean tree (`:731-734`). So there is no test count (F5-3, F5-9) and the tracked file is rewritten on every run (F5-1, F4-8).
- Gate card (`scripts/aisdlc_lib/card.py`): `resolve` (`:58`) tracks only `file`, `adr` and `section` outputs; a `product` output gives "not tracked" (`:93`). A stage key `findings:` already names more files to read (`:97-105`, optional files). `CLOSED_WORDS = ("resolved", "rejected", "closed", "withdrawn")` (`:177`); a status that starts with one of them closes the row unless it contains "verify" (`:234`). This is the cause of F5-12 ("Resolved, awaiting owner answer" counts closed) and F5-22 (transformation outputs are `product`, so the card finds no review table).
- Metrics `Credits` line (`state.py:1019-1076`): read from the per-stage table of `sdlc-docs/usage-log.md` at the moment the block is written (header text at `:1000` says it can be stale).
- Usage log (`pipeline_tools/usage_log.py`): hook mode reads at most `MAX_HOOK_SESSIONS = 20` (`:23`); by hand reads all sessions in range. This is the likely home of the F4-12 difference (5 vs 74 sessions). NOT CHECKED beyond that constant.

## Design, by group

### A. Evidence tools (F5-1, F5-3, F5-9, F4-8)
1. Counts. Add an optional `count` pattern per command in `project.yaml` `validation_commands` (a regex with named groups `tests`, `failures`, `skipped`); `run-commands` applies it to the full output and stores `counts` next to `tail`. No pattern: no `counts` key (unchanged). The framework ships no Maven-specific code; the product config carries the pattern. This gives the "numbers measured by a command" that the migration plan asked for.
2. `-q` hides the Maven totals line (F5-9). Product config change, not framework: the `backend-tests` command drops `-q`. The `validation` and `assessment` guides say "the command must print totals, or carry a `count` pattern that matches".
3. Tracked results file (F5-1, F4-8). Add `run-commands --out <path>`: write the results to that path instead of `RESULTS`. Guides use `--out <workflow folder>/commands.json` (untracked until the workflow's own record commit), so the stage no longer dirties a tracked product file. Default behaviour unchanged. The clean-tree rule stays.
4. Stale surefire reports (F5-3, F5-17 note). Guide text only: count from the Maven totals line of a fresh run or the `counts` field, never from the report folder.

### B. Who measures and who fetches (F5-11, F5-17, F5-13)
Options: (A) give `architect-agent` `shell` and a web tool; (B) the orchestrator or product session measures and fetches, saves it as `evidence-input.md` in the workflow folder, and the architect writes the assessment from it.
Recommendation: B. A write-capable agent with network access reads untrusted pages and can act on them (prompt-injection path); the orchestrator already has `shell`. Cost: one more file and one more guide step, and the architect must say "not provided" instead of "unavailable". Change: `stages/migration/assessment.md` (and the discovery guides that have the same need) gain a "Step 0: evidence input" and the compatibility-report rows must cite a line of that file. No change to `.kiro/agents/*.json`.
Reviewer (F5-13): add a "migration mode" section to the reviewer guide (checklist: sourced rows, measured counts, parity evidence, no absolute local paths, rollback point exists). No tool change; the reviewer still has no shell, so parity checks rest on the evidence files. NOT CHECKED: where the reviewer modes are defined (design mode and code mode exist).

### C. Gate card and state (F5-12, F5-22, F5-16, F5-6, F4-9)
1. F5-12: a status that contains "awaiting" stays open, like "verify" (`card.py:234`): `closed = carried or (status.startswith(CLOSED_WORDS) and not any(w in status for w in ("verify", "awaiting")))`. One line and two tests.
2. F5-22: no code. Add `findings: [transformation-notes.md]` to the `transformation` stage in `workflows/migration.yaml` (the loader already reads `findings:`); bump to 0.3.1 and add `workflows/history/migration-0.3.1.yaml`. NOT CHECKED: whether the 0.3.0 loader accepts `findings:` (the comment at `card.py:63` says "workflow 0.5.0"), and the test pin on the stage ids (`test_state.py:609`; ids do not change).
3. F5-16: `state approve` warns when the stage has no audit entry yet (warning, not an error, so existing runs and tests keep working). NOT CHECKED: the code path in `state.py`.
4. F5-6: warning wording only ("no metrics block" printed when the documented order is followed). Print it from `stage-done`/`approve` only when the stage is already `done` and the block is still missing. NOT CHECKED.
5. F4-9 stays deferred.

### D. Usage and credits (F4-11, F4-12, deferred demo)
Causes not yet confirmed. Plan: (1) F4-12: compare hook vs by-hand session ranges (`usage_log.py:134-137`, `MAX_HOOK_SESSIONS`) with a fixture; (2) F4-11: the `Credits` line is read once; add a `state metrics --refresh-credits <stage>` that rewrites only that line (append-only audit stays), or accept "unavailable" and fill from the final usage-log in `cutover`. Needs the owner's choice after the code read. The credit split (main / delegated / auxiliary) and the sub-agent cost demo belong here and stay deferred as agreed.

### E. Guide and wording fixes (no code)
| Finding | Guide or doc | Change |
|---|---|---|
| F5-7 | `migration/poc.md` | "no tracked changes", not "tree clean" (the workflow folder is untracked). |
| F5-8, F5-14 | `migration/poc.md`, `targets/java-21.md` | Force a recompile before counting a build: delete the named class files one at a time (guard IR-2 blocks the recursive delete), or use a fresh worktree. |
| F5-10 | `migration/cutover.md` | R3 file list adds `gates/ledger.json`, `gates/cutover-1.card.md`, `gates/cutover-1.snapshot/`. |
| F5-18, F5-19, F5-23 | `RUN-PLAN` template / migration guides | Owner steps: `.gitignore` entries for the new folders, run `init` after a `tester_write_paths` edit and commit the regenerated file, update `validation_commands` before the commit stage. |
| local-path rule | `poc.md`, `transformation.md`, `rollback.md` template | No absolute local paths in artifacts, gate snapshots or diffs. |
| stacked push-review base | `delivery/push-review.md` | The base comes from the brief's explicit range when the block is stacked (`pipeline.py push --range`), not from `origin/HEAD`. |
| F4-10 | `delivery/commit.md` | A discovery or migration run may already hold commit C and R1; the stage records the real count instead of assuming one commit. |
| F4-13 | `docs` (memory) | `query` flags for the extracted store and `--as-of` are listed in the event text. |

### F. Policy and design decisions for the owner
- F4-4: `discovery scan --refresh` removes verdict lines of an earlier workflow (`discovery-001`). Options: (1) keep earlier verdict files untouched and write the refresh verdicts to the new workflow (recommended; the old evidence stays); (2) accept the removal and rely on git history. NOT CHECKED: the code that rewrites the files.
- F4-5: the refresh rewrites line endings (CRLF warning, 4 blank lines lost in `facts.jsonl`). Plan: write files with the line ending they already have. NOT CHECKED.
- F4-7: `impact --since HEAD~1` misses drift older than the scoped edit. Options: (1) guide change: the first rescan after a long gap uses `--since <baseline commit>` (recommended, no code); (2) a new `discovery stale` check comparing doc content with facts of newer commits (a larger change, defer). NOT CHECKED: how `impact` selects docs.

### G. Trace of a run (owner request 2026-12-14, approved as a group)
What exists (checked): `audit.md`, `metrics.md`, the gate ledger, `usage-log.md` (credits, agent time and tool calls per stage from Kiro's session files, numbers and allowlisted names only, ADR-009) and `retrieval.log`. The guards (`pipeline_tools/guard_shell.py`, `guard_protected.py`, `adr_guard.py`) write no log of their allow, ask and deny decisions; sub-agent cost is not split out; no record links a stage to its commit or tag except text in `audit.md`. Run 5 findings were typed by the product session from the chat, which is how the text damage in `FINDINGS-5.md` arose.
Design: a local, append-only `trace.jsonl` per workflow folder, written by the scripts (not by the model), git-ignored; at `cutover` a summary is copied into `metrics.md`. Event types, in build order:
1. Guard decision: rule id, tier (allow, ask, deny), tool name, command name only. No arguments, no text, no paths outside the repo (the ADR-009 allowlist). The write must never fail or slow a tool call (same pattern as the `usage-log` hook: catch everything, exit 0). NOT CHECKED: how the hook entry points in `.kiro/hooks/guard-*.json` pass the workflow id; a decision with no known workflow goes to a repo-level `sdlc-docs/state/trace-unassigned.jsonl`.
2. Command run (`run-commands`): name, exit code, seconds, `counts` (group A).
3. Stage start and done, with the gate card hash and the approval time, written by `state.py`.
4. Sub-agent dispatch: agent name, start, end, credits when the session file has them (also serves the deferred credit split and the sub-agent cost demo). Depends on the F4-11/F4-12 code reads.
5. Git facts: commit hash and tag per stage, from `state delivery` and the cutover record.
Fields are OTel-shaped (`trace_id` = workflow id, `span` = stage, `attrs`) so an exporter can be added later. OpenTelemetry itself is not adopted: the framework is standard library only and the SDK is a pip install; there is one machine and a few runs. Whether Kiro exposes OTel hooks was not checked.
Tests: a guard decision writes one line and a failing write does not change the decision or the exit code; no argument text reaches the file; `trace.jsonl` is ignored by git (`.gitignore` entry through `init`).

## Risks, named
- Group G touches the guard hooks, the hot path of every tool call: it ships only with the "never fails" test and a timing check in `guard-selftest`. If either fails, G items 1 and 2 are dropped from this loop and the rest stands.
- Group A item 1 adds a project.yaml key; an old `project.yaml` without it still works (no `counts`).
- Group C item 2 changes a workflow definition: a new history file and tests; a migration run that already holds `migration.yaml` 0.3.0 is not affected (the three finished workflows keep their recorded version).
- A framework change moves the tag: `fw-run8` is new; RUN-PLAN-5 stays pinned to `fw-run7`. A rerun needs a new run plan (not part of this loop unless the owner asks for a rehearsal).

## Tests
Python (`scripts/tests/`): `run-commands` with `count` and `--out` (temporary repo, a command that prints a fake totals line); card closure with "awaiting"; `findings:` on the `transformation` stage; approve warning. Node: none unless F4-13 touches the memory CLI. Checks: `workflows --check`, `stages --check`, `init --check`, `guard-selftest`, targeted tests, then the full suites detached (last baseline: python 650 OK, node 185 with 7 known failures).

## Owner questions
1. B (orchestrator measures and fetches, no tool change for architect and reviewer): yes or option A?
2. `run-commands --out` (guides use a path in the workflow folder): yes?
3. "awaiting" keeps a row open: yes?
4. F4-4 option 1 (earlier verdicts untouched)?
5. F4-7 option 1 (guide only)?
6. Tag name `fw-run8`, and no rerun plan in this loop?

## Owner answers (2026-12-14): all six as recommended
1. B: the orchestrator or product session measures and fetches; no agent tool change. 2. `run-commands --out`: yes. 3. "awaiting" keeps a row open: yes. 4. F4-4 option 1 (earlier verdicts untouched; if the code change turns out large, bring it back to the owner). 5. F4-7 option 1 (guide only). 6. Tag `fw-run8`, no rerun plan in this loop. Group D (credits) has no decision yet. Added by the owner the same day: trace and log detail for the product session, approved as group G (local `trace.jsonl`, no OpenTelemetry; items 1 and 2 first).

## Next
Code reads still needed before this note is final: F4-4/F4-5 (`discovery.py` refresh), F4-7 (`impact`), F4-12 (`usage_log.py` ranges), F5-16 and F5-6 (`state.py` approve and stage-done), loader and `findings:` for 0.3.0, reviewer mode text. Then one independent review of this note, owner approval, build, tests, tag.
