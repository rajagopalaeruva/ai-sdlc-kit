# Usage hook: design note (draft 2)
Written by: framework session. Status: DRAFT 2. Draft 1 had one independent review (1 Blocker, 7 Major, 9 Minor); all addressed below, no second review unless the owner asks. No code until the owner approves.
Origin: owner decision of 2026-12-12 (usage hook is in loop 1) and the idea recorded in FRAMEWORK-STATE.md (Wickes `usage-log.sh`).

## Problem
The Kiro IDE shows "Est. Credits Used" and elapsed time per turn, but nothing in the repo records them. A run has no cost figure per stage, and `metrics.md` writes tokens as `unavailable`. Kiro does not record tokens, but its session files hold credits, agent time and tool calls per turn.

## What already exists
- `pipeline.py run-summary` (ADR-009, `pipeline_tools/run_summary.py`) reads `~/.kiro/sessions/<workspace id>/<session id>/messages.jsonl`, read-only, finds the session by workspace path (`find_session`), and returns credits (main, delegated, auxiliary), turns and tool counts. It runs by hand, with `--write` to `sdlc-docs/state/runs/summaries/<date>-<label>.md`. It has no hook and no per-turn or per-stage view.
- The Wickes hook `.kiro/hooks/usage-log.sh`: a bash wrapper with an embedded Python script. A Stop hook writes `sdlc-docs/usage-log.md` (per-turn table: credits, running total, agent time, tool calls, status). It reads the session id from the hook JSON on stdin and always exits 0.
- ServiceForge hook sources live in `ai-sdlc/hooks/kiro/*.json`; `aisdlc.py init` copies them to `.kiro/hooks/` (`aisdlc.py:224`). Existing Stop hook for reference: `memory-sync.json`. Hook JSON files are guarded by `guard_protected`.

## Options
| | A: new `pipeline.py usage-log` plus Stop hook (proposed) | B: only add `--by-turn` to `run-summary`, no hook | C: nothing, run `run-summary` by hand |
|---|---|---|---|
| Owner effort | none after install | one command per run | one command per run |
| Reuse | `find_session`, session parsing from `run_summary.py` | full | full |
| New files | `pipeline_tools/usage_log.py`, `hooks/kiro/usage-log.json`, `tests/test_usage_log.py`; edited `run_summary.py` (see below) | none | none |
| Risk | a hook that runs every turn (must never fail or block) | low | low; people forget |
Option B' (not proposed): loop `run-summary --from/--to` over each stage window by hand. No per-turn table, one full file parse per stage.
Proposal: A. It is plain Python, standard library only (ADR-006, ADR-014), so no bash is needed on Windows.
Reuse (review 1, 2): `run_summary.summarize()` parses `messages.jsonl` inline and returns only per-turn statistics, with no timestamps. So `run_summary.py` is edited first: extract `read_turns(folder)` that returns the list of `(start, end, credits, elapsed, tools, status)` per turn plus the format problems, and have `summarize` and `usage_log` both call it. The existing `run_summary` tests must stay green. `find_session` and `_parse_time` are imported as they are.
Totals (review 2): `run-summary` takes the total from `creditSplit` when it exists, otherwise from the per-turn sum. The usage log header shows the same total as `run-summary` and prints the per-turn sum next to it when they differ. A test compares the two.

## Behavior (option A)
- Command: `python ai-sdlc/scripts/pipeline.py usage-log [--session ID|latest]`; it writes the file and prints a one-line result. Hook form: the Stop hook runs `python ai-sdlc/scripts/pipeline.py usage-log --hook` (same `python` launcher as `guard-shell.json`). It reads the hook JSON on stdin. The Stop payload shape is not yet recorded in `docs/evidence` (review 7): before approval I capture one real Stop payload from a throwaway hook and record it; until then the design assumes `session_id` only. `cwd` is not used: the repo is `repo_root()`, as in `find_session`.
- Session lookup in hook mode (review 5, 7): if `session_id` matches `^sess_[0-9a-f-]{36}$`, look in `~/.kiro/sessions/*/<id>/` directly (one glob, no scan of every `session.json`); otherwise fall back to `find_session("latest")`. With two sessions open in one workspace, `latest` can pick the wrong one: the file prints the session id it used.
- Never fails (review 4, 13): in `--hook` mode everything is wrapped in a catch-all, the exit code is 0, nothing is printed, and `SummaryError` or a missing `tool_call` event gives "unavailable: <fixed reason>" or partial data (as with `--force` in `run-summary`). Timeout in the hook JSON is 10 s, as for `memory-sync`. If `messages.jsonl` is over 20 MB the hook skips parsing and the file says "skipped: large session file, run `usage-log` by hand". Measured on this chat's file: 0.21 MB parses in 0.08 s including Python start; the 20 MB cap is an assumption to confirm on the largest session file before approval.
- Output file: `sdlc-docs/usage-log.md` (rewritten each run, not appended; written to a temp file in the same folder, then `os.replace`, with `\n` line endings; an `OSError` is swallowed in hook mode, review 14). Content: session id, updated time, turns, total credits, agent time, latest context use, then the per-turn table of the Wickes version. Only numbers and timestamps are written. Strings that come from outside (turn status, workflow id, stage id) pass an allowlist pattern as in `run_summary._safe`; the stage `note` is never written; error reasons are fixed strings, never exception text or absolute paths (review 15).
- Per-stage table (new, small), rules fixed by review 8 to 10: state keeps only the last attempt's `started` and `completed` (rework resets them), so the window of a stage is `first_started` (or `started` when absent) to `completed`, or to now when the stage is open. Rework time is therefore inside the window. A turn is attributed by its start (end minus `elapsedTime`), once, to the latest-started window that contains that start across all workflows in `sdlc-docs/state/workflows/*/state.json`. A turn that completes a stage starts inside that stage, so it counts there. Turns outside every window go to "outside stages". State times are parsed with `_parse_time` (`Z` and naive). The table is labelled approximate: human waits sit inside windows and a turn can span a stage change.
- `state metrics` is not changed. The owner or orchestrator can copy a stage's credits into the `metrics.md` block by hand; wiring them in is a later item.
- Missing session file, no usage records, unknown format version: the file says "unavailable" and the reason, exit 0.
- The last turn's record may not be saved when the Stop hook fires. The file says so, and `usage-log` run by hand at the end of a run is complete.

## Files touched (estimate)
New: `ai-sdlc/scripts/pipeline_tools/usage_log.py`, `ai-sdlc/scripts/tests/test_usage_log.py`, `ai-sdlc/hooks/kiro/usage-log.json`. Edited: `run_summary.py` (extract `read_turns`), `pipeline.py` (subcommand and docstring), `steering/sdlc-core.md` (command list), one line in `orchestrator-agent.md` or the delivery guide (run `usage-log` at the end of a run), generated copies via `init`. The hook JSON is a guarded file: if the write is refused I report it verbatim and the owner makes that edit. `.gitignore` or `.pushscan-allow` are not touched.

## Tests (targeted first)
Fixture session folder under a temp `KIRO_HOME` with `session.json` and `messages.jsonl`: credits sum per turn; header total equals `run-summary` total, also with a `creditSplit`; per-stage join (turn inside window, outside, two overlapping windows across two workflows, stage without `completed`, stage with `first_started` and a reset `started`, mixed `Z` and naive times, a turn that completes a stage); malformed JSON lines skipped; session with no `tool_call`; no session found; no usage records; invalid or empty stdin in `--hook` mode exits 0 and prints nothing; a `session_id` without the `sess_` prefix falls back to `latest`; two sessions in one workspace; non-numeric usage ignored; over-20 MB file skipped; privacy markers (a marker in a message, a stage `note`, a status string and an exception message must not appear in the file); file rewritten, not appended, `\n` endings, read-only or locked target does not fail the hook; `usage-log.json` valid, one hook, trigger `Stop`, source and `init` copy identical (`init --check`); `guard-selftest` and the existing `run_summary` tests still pass; `state.json` bytes unchanged. Evidence: one recorded Stop payload under `docs/evidence`.
Existing projects only receive the hook after `init` is run again.

## Risks
- Kiro changes its session format. Mitigation: reuse the format check in `run_summary.py` and write "unavailable", never a wrong total.
- A Stop hook runs every turn: cost is one file read of `messages.jsonl`. For a long session this file is large. Mitigation: timeout 10 s, direct session lookup, 20 MB cap (see Behavior).
- Credits in a stage window include human waiting time only if the turn spans it. Labelled approximate.

## Changes made while coding (owner approved draft 2 on 2026-12-12)
- `run_summary.read_turns` is a new function; `summarize()` is unchanged (not refactored to share it), to keep the existing run-summary tests and behavior untouched. The two parse the same record types separately.
- Stop payload evidence already exists: `docs/evidence/memory/hook-probe-findings.md` (Kiro CLI): `session_id` (with `sess_` prefix), `hook_event_name`, `cwd`. The IDE payload is not verified: the IDE hook falls back to `latest` when `session_id` is missing.
- A changed Kiro format version gives the numbers plus a "Warning:" line (like `run-summary --force`), not "unavailable".
- `elapsedTime` and credits are clamped to finite, non-negative values (elapsed at most 7 days); `pipeline.py` in `--hook` mode reads at most 64 KB of stdin, skips the read on a terminal, and returns 0 on an argument error (argparse may still print its usage text to stderr). An import error at the top of `pipeline.py` cannot be covered.
- A real `os.replace` failure keeps the old log and leaves no temp file.
- The 20 MB cap stays an assumption (largest session file not measured).

## Owner answers (2026-12-12)
1. Option A (new subcommand plus hook). 2. `sdlc-docs/usage-log.md` is ignored, not committed (add to `.gitignore`; an owner edit if guarded). 3. Per-stage table is in scope. 4. Hook ships `enabled: true`.
Design approval to start code: pending.

## Out of scope
Tokens (Kiro does not record them), writing credits into `metrics.md`, cost in money, other IDEs, memory items.
