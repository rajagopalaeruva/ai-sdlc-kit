# Findings, run 9 (candidate LLM pass on `discovery-003`)

Decision (framework session, 2026-12-18): the pass is usable as recommend-only. It cited only existing rows, invented no file and no number, and put each row where the signals say; it explained none of the three causes correctly in the specific, as the design expects (it says where to look, not why). Owner verdict pending.

Cost: approved "cap 10" (estimate 1 to 3). NOT MEASURED by the framework session: `pipeline.py usage-log` run from the worktree and from `ServiceForge/` read other sessions (`sess_1fcdbe94...`, `sess_e8378d7c...`), not this one, so there is no before and after figure. The owner reads the "Est. Credits Used" of the turn in the IDE panel and the figure goes below.
Credits (owner): ______

Output: `sdlc-docs/state/workflows/discovery-003/improvements.md` in the worktree (1402 bytes, LF, no BOM), written by one `general-task-execution` sub-agent, no refusal, no retry. Committed on `final/discovery-003` as `6ccef92` (owner: "yes"), not pushed.

## Checks (RUN-PLAN-9)
| # | Check | Result |
|---|---|---|
| 1 | Credits before and after | not measured, see above |
| 2 | File exists, header, table, last section | worked |
| 3 | Every `Cites` id exists in `candidates.md` | worked (C-1 to C-3, C-5 to C-11; C-4 listed unexplained) |
| 4 | Framework file | worked: all three say `not known, owner to locate`; no row points to a file |
| 5 | Confidence by rule 4 | worked: two medium, one low, no high |
| 6 | At most 10 items, rows without an item listed | worked: 3 items, C-4 listed |
| 7 | Compare with labels | below |

## Check 7: items against the labels
| Item | Rows | Place | Cause | Fix |
|---|---|---|---|---|
| I-1 | C-5 to C-11 | right (7 stages with no audit entry) | not shown; stated as "probably", hedged | partly useful: `state approve` already warns when the entry is missing; "refuse to mark done" is a stronger rule that nobody has asked for |
| I-2 | C-2, C-3 | right (no metrics block for baseline-approval and commit) | wrong in the specific: the real cause is F8-12 (foreground hang during `baseline` and `approve`), not that metrics are "not written for every stage type" | no: generic |
| I-3 | C-1 | right (informational) | says "may mean ... the row does not say which" | review of trace lines is harmless, low confidence as expected |
| C-4 | - | left unexplained, correct (the pass has no source that links it to F8-12 or F7-5) | | |

Summary: place right 3 of 3, cause right 0 of 3, fix usable 1 of 3 (partly). Same shape as the run 5 trial (place right, cause wrong, fix generic). It did not group C-2 and C-3 with C-4, so it never reached `high`, which is the safe direction.

## Findings
- F9-1 (P3, usage-log): `pipeline.py usage-log` picks the latest session of the repository folder it runs in, not the session that runs it; a framework session cannot read its own credits with it. Same family as F8-8. Not built.
- F9-2 (P3, prompt): `improve-from-candidates.md` gives the pass no access to the known-findings list, so a row caused by a known issue (F8-12) gets a generic cause. By design (the prompt reads one file only). Possible use: the owner reads the table next to FINDINGS, no change.
- F9-3 (note): the foreground `usage-log` and `git` calls in this tool again ended with exit -1 after finishing (F8-12); results were read from files.
