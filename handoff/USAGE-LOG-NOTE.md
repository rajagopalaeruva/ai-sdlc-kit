# Usage log: credit split (F8-8, F9-1) design note

Status: DRAFT 1, 2026-12-18, no code written. For the owner's decision (A or B).
Code read: `ServiceForge/ai-sdlc/scripts/pipeline_tools/usage_log.py` (`render`, `attribute`, `collect_other_sessions`, `_run`) and `run_summary.py` (`read_turns`, `find_session`). Tests: `tests/test_usage_log.py` (63 tests; classes PerTurn, PerStage, MultiSession, Hook, Output, Wiring). Real session files read-only; scratch scripts deleted.

## 1. Why the header shows two totals (F8-8)

`read_turns` returns two independent figures for one session:
- `turns[].credits`: the sum of `usage_summary.promptTurnSummaries[].usage`. Kiro writes this record when a turn ends.
- `split`: the last `creditSplit` session-metadata value (main + delegated + auxiliary). Kiro updates it while the turn runs.

`render` prints `Credits used` from `split` and adds `(sum of per-turn credits: ...)` when the two differ by more than 0.005. The Stop hook runs before the last turn's `usage_summary` is saved, so at hook time the split already holds the open turn and the per-turn sum does not.

Checked on all 25 most recent sessions on this machine: for every finished session the two figures agree to within 0.01 (the 0.01 is `auxiliary`). Example: run 8, `sess_f652f998`, 17 turns, per-turn sum 147.69, split 37.19 main + 110.50 delegated = 147.69. So the two totals are one number read at two moments, not two kinds of credit. The F8-8 case (59.61 against 35.39) is, by this evidence, a mid-run reading with a sub-agent still running (delegated credits count at once, the turn record comes later). I did not see that run's file at that moment, so this part is inferred.

## 2. Why the stage table disagrees with the run total (run 8: 112.13 against 146.76)

Not a rounding or double-count problem. Two rules in the code drop credits:

1. `collect_other_sessions` keeps only the turns of other sessions for which `in_ranges` is true (the turn starts between the earliest stage start and the latest completion of a workflow). Turns outside are thrown away, not listed under `outside stages`. Only the latest (selected) session shows its outside turns.
2. `attribute` places a turn by its start time. A turn that starts before a stage window and runs into it counts as outside.

Run 8, rebuilt from the session file and `discovery-003` state (UTC):

| Turn | Start | Credits | In range | Note |
|---:|---|---:|---|---|
| 1 | 13:55:56 | 0.36 | no | before the first stage start (13:57:31) |
| 2 | 13:56:34 | 34.83 | no | starts 57 s before `repository-discovery`, runs to 14:14: this is the discovery work |
| 3 to 15 | 14:16 to 15:43 | 111.02 | yes | the table |
| 16, 17 | 15:49, 15:50 | 1.47 | no | after `push-review` completed |

111.02 + 0.36 + 34.83 = 146.21, the turn sum in the run 8 report. Adding 16 and 17 gives 147.69, the session total. The table's other 1.11 (112.13 in my earlier note) came from the later session that wrote the log.

Consequence for the measuring run: `repository-discovery` reads 39.18 in the table. Turn 2 (34.83) belongs to it, and turn 6 (13.52, starts 14:28:35, 5 s before `code-analysis`) was given to it by the gap rule although it ran in `code-analysis`. Under B (checked after the build, see the build record below) it reads 60.49 and `code-analysis` 20.57 (was 7.06 + 13.52). The first draft of this note said "about 74"; that was wrong (I added turn 2 and forgot to take turn 6 out). The table cannot be used as a per-stage figure as it stands. This corrects my earlier remark "usable as a rough stage split".

## 3. Why it reads the latest session of the folder (F9-1)

- Hook mode: already reads its own session. `_run` takes `session_id` from the hook's stdin and calls `find_by_id`.
- By hand (`pipeline.py usage-log`, default `--session latest`): `run_summary.find_session` takes the session folder with the newest `messages.jsonl` among those whose `workspacePaths` equal the repo root exactly. It cannot know which session runs the command. A framework session whose workspace is the parent folder finds none, or another one.
- `--session <id>` already works (`find_by_id` does not check the workspace). Nothing tells the agent its id except the session header it was started with; the code cannot find it by itself, and I found no environment variable for it (not looked for beyond the code).

So F9-1 is a labelling and procedure gap, not a missing feature: the log does not say that "latest" may not be the caller, and the run plans do not say to pass `--session`.

## 4. Options

### Option A: report fixes, attribution unchanged
- Header: one total, "Credits used (finished turns)" = per-turn sum. One extra line only when the meter is ahead: "Open turn, not yet recorded: X". Main/delegated figures shown on a second line.
- Table: turns of other sessions that fall outside the ranges are kept and shown in `outside stages` (for a session with at least one turn in range, all its turns are read; a session with none adds nothing). A total row, and a line "Sessions read sum: X; table total: X".
- F9-1: by hand with `latest`, the header says "latest session of this folder, not necessarily yours; use --session <id>". Run-plan template line: pass `--session`.
- Run 8 result with A: table total 147.69, but `repository-discovery` still about 39 and `outside stages` 36.67. Totals reconcile; the stage split is still wrong.

Files touched: `usage_log.py` (`render`, `collect_other_sessions`), `pipeline.py` (help text), `test_usage_log.py`; kit `RUN-PLAN-TEMPLATE.md` (one line).
Tests: about 5 new (one total plus open-turn line; outside turns of an in-range session listed; table total equals sessions read; by-hand latest message; hook output unchanged), 2 or 3 existing header assertions edited.
Cost of building: about 25 tool calls, no credits spent on a run. Risk low.

### Option B: A plus attribution by largest overlap
- Everything in A.
- A turn counts once, in the stage window it overlaps longest (turn start to turn end). With no overlap, the current rules apply unchanged (human wait goes to the stage completed most recently before it; before the first start or after the last completion is outside). This puts turn 2 in `repository-discovery` (it overlaps 16.7 of 17.6 minutes) and turns 1, 16, 17 stay outside.
- The "counted once" invariant and the F2-20 wait rule stay. Credits are not split by time inside a turn; a turn that spans two stages still goes to one.
- Run 8 result with B (from the numbers above): table total 147.69, `repository-discovery` 60.49 (the draft said about 74, wrong), outside 1.83 (turns 1, 16, 17).

Files touched: as A, plus `attribute` in `usage_log.py` (about 15 lines changed).
Tests: A's, plus about 3 new (turn starting before a window goes to the window it overlaps most; ties resolve to the later-started window as today; no-overlap rule unchanged), and the start-time cases in PerStage and MultiSession edited where a turn straddles a boundary (count unknown until run).
Cost of building: about 35 tool calls, no credits spent on a run. Risk medium: this changes attribution for every earlier log, and a turn that really spans two stages is still approximate.

## 5. Recommendation

B. The measuring refresh run exists to compare per-stage credits with run 8, and run 8 puts about 35 credits in the wrong place under the start-time rule. A makes the total reconcile but leaves that error in the biggest stage. The extra code is one function and a few tests. If the owner prefers the smallest change, A is safe, and the per-stage figures for RUN-PLAN-10 would then be taken by hand from the session file (turn list as above), as the plan template already allows.

Not covered by either option: credits inside one turn cannot be split by stage (Kiro records no finer data); the hook still cannot see the open turn, so the last by-hand run stays needed (the header already says so).

## 6. Build record (owner chose B, 2026-12-18)

Built on ServiceForge `main` (593e857), uncommitted, CRLF kept:
- `usage_log.py`: `_largest_overlap` (new) and `attribute` (largest overlap first, then the old start-time rule, then the old gap rule); `collect_other_sessions` (all turns of a session that has one turn in range); `render` (one `Credits used` line = sum of finished turns; line `Not in a finished turn yet: X (session meter ...)` only when the meter is ahead by more than 0.005; `Note: this is the latest session of this folder ...` when the session was not found by id; `**Total**` row; new table text); `_run` passes `unpinned`.
- `pipeline.py`: `--session` help text.
- `tests/test_usage_log.py`: 63 tests (56 before): the F8-8 header test replaced by three, three attribution tests, two multi-session tests (including the run 8 shape).
- Kit `RUN-PLAN-TEMPLATE.md`: Refresh run paragraph gains the `--session <id>` and Total-row sentences.

Check against the real run 8 session (`sess_f652f998`, rendered to a temp file, the owner's log not touched): header `Credits used: 147.69`; `discovery-003`: repository-discovery 60.49, code-analysis 20.57, architecture-runtime 22.46, validation 22.22, debt-risk 12.16, baseline-approval 4.93, commit 3.02; Total row 282.64 over 5 sessions, because the worktree also holds `feature-004` workflows whose date range overlaps.
The `**Total**` row is skipped by the readers `credits_from_usage_log` and `credits_final_entry` (they match the Workflow column against a workflow id).