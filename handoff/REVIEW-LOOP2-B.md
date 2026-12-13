# Loop 2 part B: A4 text, memory feature filter, traceability, status phase, ADR scan, Kiro search tools, usage log across sessions

Uncommitted diff in `ServiceForge` (branch `framework/loop1-flow1`, HEAD `ca10312`): 43 modified files, no untracked files. The change implements `LOOP2-DESIGN-B.md` with the owner's answers. The only deviation is F1-2, where Kiro `search` maps to `grep_search` and `file_search` (owner-approved). All 10 generated Kiro agents differ only by those two tools, and A5 follows the design on the mtime filter, gap rule, hook cap, per-workflow table, Credits line wording and `unavailable` cases. Targeted tests pass: 94 Python tests (usage log, next_id, Kiro drift, state metrics, status, traceability) and 27 node tests for `record.mjs`. `aisdlc.py init --check` reports the 71 installed files equal to their sources.

Watch for: (a) the hook cap and mtime filter will not protect a repo with several old workflows, because the filter uses the earliest start of any workflow, so the cap trips and the hook overwrites the log with "large" every turn (likely); (b) a new session with no usage record yet replaces the log with a status-only page and discards the cross-session table (confirmed); (c) the F1-14 documentation items from the design (cli header, architect guide) were not done (confirmed). No blocker.

**Verdict**: NEEDS_CHANGES

## High-level view

The Kiro mapping change is clean and contained. `search` now adds `grep_search` and `file_search` next to `read`, both in `tools` and `allowedTools`. The 10 regenerated agent files all list `search`, so there is no real agent without it to compare. Agents without `search` are covered only by a synthetic test, which does assert they are unchanged.

A5 is implemented as designed and the privacy rule holds: the log and `metrics.md` receive only counts, `_safe` stage and workflow names, a regex-validated "Updated" time and a validated number. The weak spot is cost control. The mtime filter compares against the earliest start of all workflows, so it stops filtering once one old workflow exists, and the hook cap then turns into a permanent "large" state that overwrites the last good log. A second gap is a latest session with no usage records yet, which drops the cross-session table.

The small fixes behave as designed. Memory validation accepts feature 1 to 9999 and `all`. Traceability counts each id once from its first row. `status` reads the stage from `state.json`. `next_id.py adr` scans local and remote refs with read-only git and falls back with a note. The A4 text edits match the design, with the F1-14 documentation lines missing and a few status edge cases noted below.

<details>
<summary>Issues (9)</summary>

1. **Mtime filter too weak (major, likely)** — `usage_log.py:142` uses the earliest start over all workflows. Filter against the ranges of unfinished workflows in hook mode, or also skip sessions whose start is after the latest range end.
2. **Hook overwrites the last good log (major, likely)** — `usage_log.py:287-288` replaces the log with the `large` page on every over-cap turn, which also makes `Credits` `unavailable`. Keep the previous log and only update the `Updated` and status lines.
3. **Empty latest session drops the cross-session table (major, confirmed)** — `usage_log.py:200` returns before the per-workflow table when the latest session has no turns. Render the table whenever the other sessions have in-range turns.
4. **F1-14 documentation missing (minor, confirmed)** — `cli.mjs:6` still shows `--features 1,all` and the architect guide has no `--features 1,2,3,4,5,all` line. Add both.
5. **Status ignores blocked and failed states (minor, confirmed)** — `status.py:78-89` shows "nobody" as the waiting party for `failed` or `blocked` stages and ignores workflow status `blocked`, `abandoned`, `deferred`. Map them to a "HUMAN: unblock" or "abandoned" line.
6. **Short ref names in `next_id.py` (minor, possible)** — `next_id.py:80` uses `%(refname:short)`, which can be ambiguous (branch and tag of the same name) and makes `ls-tree` fail or read the wrong ref. Use the full `%(refname)` and shorten only for display. Check by creating a tag with a branch's name.
7. **Header "Credits used" is the latest session only (minor, confirmed)** — `usage_log.py:194` sits above a table that sums several sessions. Label it "latest session" or add the total.
8. **Cap counts the selected session (minor, confirmed)** — `usage_log.py:152` includes the selected session in the 20 files and 100 MB, so "20 files" means 19 others. Count only the others, or say so in the constants' comment.
9. **Tests miss four cases (minor)** — see "Test coverage" below. Add them.

</details>

<details>
<summary>Details</summary>

## Kiro `search` tools and generated agent JSON

`kiro_agent` (`aisdlc.py:124-142`) adds `grep_search` and `file_search` for `search`, after `read`, and `allowedTools` keeps `read` plus those two (`aisdlc.py:154`). Across the 10 regenerated `.kiro/agents/*.json` the diff is uniform: two added entries in `tools` and two in `allowedTools`, and no other line changes. `validator-agent.json` shows the result: `read, grep_search, file_search, write`. Agents without `search` (none in the real set, since all 10 list it) are protected by `test_s1b.py` with synthetic agents: `["read","write"]` stays `["read","write"]` with `allowedTools == ["read"]`, and `["shell"]` stays `["shell"]`. Both `grep` and `glob` are asserted absent.

One thing I could not verify: whether the Kiro permission rules (`fs_read` allow rules, `toolsSettings`) apply to `grep_search` and `file_search`. For the validator, which has `fs_read ./**`, this is moot. If an agent later gets a narrower read scope, the search tools may bypass it (possible; check with a scratch agent that restricts reads).

## A5 usage log across sessions

`find_sessions` returns every session whose `workspacePaths` matches the root. `collect_other_sessions` skips sessions whose `messages.jsonl` was last written before the earliest window start. In hook mode it counts the survivors and, above 20 files or 100 MB, reads nothing and returns `over`. Turns are kept only if they start inside a workflow range, and `attribute` assigns a turn that falls in no stage window to the stage of that workflow that completed most recently before it. This matches the design, including turns before the first start and after the last completion staying `outside stages`, and the gap between two workflows' ranges staying `outside stages`. The per-workflow table carries a `Sessions` column (distinct sessions that contributed to the row) and a `Sessions read: N (range ...)` line. The log states that the gap rule is approximate.

The mtime filter has a practical hole (`usage_log.py:142`). `lo` is the minimum start over all workflows, including finished ones from weeks ago. Once one such workflow exists, nearly every session passes the filter. In hook mode the 20-file cap then trips, `_run` sets `data=None, reason="large"` (`usage_log.py:287-288`), and the log is overwritten with a status-only page on every turn. `state metrics` then writes `Credits: unavailable` until the owner runs the manual command. The design's cap was meant as a safety net behind the filter, and here it becomes the normal path. A fix that keeps the design intact: in hook mode filter against the ranges of workflows that are not `done`, and when the cap trips keep the previous log and only change its `Updated` and status lines.

When the latest session has no usage record yet, `render` returns at `usage_log.py:200` with "the session has no usage records yet". The other sessions were already read and are discarded. The header text itself says the hook can run before the turn's record is saved, so the first Stop hook of a resumed session replaces the cross-session table with a status page. Render the table when the other sessions have in-range turns.

Smaller points: the `Credits used` and `Turns` header lines still describe the latest session only (`usage_log.py:193-195`) while the table below sums several sessions. The selected session is counted in the cap and in `cands` (`usage_log.py:152`), so the cap is effectively 19 other files. The return annotation of `attribute` still says `dict[str, float]` although rows now hold `sessions` as well.

Privacy: output contains the session id label (as before), counts, `_safe` workflow and stage names, and the range times. `dict(t, session=f.name)` is used only to count distinct sessions and is never printed. No message text and no absolute path reach `usage-log.md`.

## Credits line in `metrics.md`

`credits_from_usage_log` (`state.py:1019`) reads the per-stage table by header name, requires `Workflow`, `Stage`, `Sessions` and `Credits` columns, validates the credits and session numbers by regex and the `Updated` time by a character class, and returns `unavailable` for a missing or unreadable log, a log without a table (including the `large` status page), a missing row, or a bad number. The path `folder.parent.parent.parent / "usage-log.md"` (`aisdlc.py:564`) resolves to `sdlc-docs/usage-log.md` for `sdlc-docs/state/workflows/<id>`. The block gains `- Credits: 3.42 (from usage-log at <time>, N sessions)`, and the stale wording is in the `METRICS_HEADER`, `state-and-audit.md` and `metrics.example.md`. Only validated numbers and a validated time end up in `metrics.md`. Note that existing `metrics.md` files keep their old header, because the header is written only for an empty file.

## Memory feature filter

`isFeature` accepts `"all"` or an integer from 1 to 9999. The tests cover 1, 2, 3, 5, 12, 9999 and `"all"` as accepted, and 0, -1, 1.5, 10000, `"2"`, `"ALL"`, `NaN`, `{}`, `[3]` as refused, and all 27 node tests pass. `FEATURES` is removed with no remaining importer. The query default (`[1,"all"]` in `cli.mjs:85` and `core.mjs:25`) is deliberately unchanged, but the design asked for `--features 1,2,3,4,5,all` to be documented in the cli header and the architect guide. `cli.mjs:6` still shows `--features 1,all` and no guide mentions the flag (confirmed). Without it, a feature 3 record is stored and never returned by default, and nobody is told how to see it.

## Traceability, status phase and ADR scan

Traceability keeps the first row per (kind, number), so ids are counted once and the waived list holds each id once. The new test fails on the old behavior: evidence rows `AC-1`, `AC-2`, `EC-1` repeating, `ids == 3`, `waived == ["AC-1"]`, and the priority taken from the first row. Two residual effects: a matrix table placed before the requirements table would supply the priority from its last cell (possible), and a real duplicate id inside the requirements table is now silently merged (possible).

`status` takes the phase from `state.json` and ends the Draft/Approved status-word logic for any workflow with a readable state. The stage table matches the 12 stages and gate roles in `feature.yaml`. For `failed` or `blocked` stages `waiting_on` is "nobody" (`status.py:89`), and workflow status `blocked`, `abandoned` or `deferred` is not read (`status.py:78`), so such a workflow still shows an owner and a next action. The old "unrecognised spec status" exit code 2 is bypassed when `state.json` exists, which is intended.

`next_id.py adr` takes the highest number over the checkout and every local and remote ref, prints the branch when it holds a higher number than the checkout, supports `--no-git`, and falls back with `other branches not checked (git failed)`. It uses `%(refname:short)` instead of the full refname from the design (`next_id.py:80`). A tag and a branch with the same name can make the short name resolve to the wrong object (possible). Each ref runs `git ls-tree -r` with a 30 s timeout, so a repository with hundreds of remote branches can be slow. All three copies (`ai-sdlc`, `.claude`, `.kiro`) are byte-identical.

## A4 text fixes

The open check from the design, whether `push.py` scans author emails in commit metadata, is not answered in the diff or in the text. Nothing in the diff falls outside the approved scope.

## Test coverage

Not tested: a latest session with no turns while other sessions have in-range turns (the gap in finding 3); an old session combined with the hook cap (old files must not count toward the cap); an open stage (completed is now) with a gap turn; an unreadable or malformed other session. The cap test with `MAX_HOOK_SESSIONS = 1` passes because the selected session is counted, so it does not pin the "20 files" meaning.

## Files

Behavior: `ai-sdlc/scripts/pipeline_tools/usage_log.py`, `run_summary.py`, `aisdlc_lib/state.py`, `aisdlc.py`, `status.py`, `traceability.py`, three `next_id.py` copies, `record.mjs`. Text: `ai-sdlc/agents/*`, `docs/orchestration.md`, `stages/**`, `skills/adr-generation-skill/SKILL.md`. Generated copies: `.claude/**`, `.kiro/**`. Tests: `test_usage_log.py`, `test_state.py`, `test_s1b.py`, `test_s2.py`, `test_pipeline_tools.py`, `record.test.mjs`. Full diff: `git diff` in `ServiceForge`.

</details>
