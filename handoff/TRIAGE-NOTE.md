# Triage of open findings FINDINGS-8 to FINDINGS-10 (DRAFT 1, no code, no credits)
Written 2026-12-20 by the framework session. Task 6 of `TASKS.md`. Sources: the three findings files, the ServiceForge log (`git log` to `b660743`), the dated bullets in `FRAMEWORK-STATE.md`, and a grep of `discovery.py` and `stages/discovery/` for `depends_on`. I did not re-run any test for this note. Status words: FIXED (code or text changed and committed), PROCESS (product-session or plan error, not a framework fault), OPEN.

## 1. Table
| Id | Sev | Subject | Status | Where | Proposal |
|---|---|---|---|---|---|
| F8-1 | P3 | scan on a refresh needs `--refresh` | FIXED (no code; RUN-PLAN-8 command corrected) | `584c001` | close |
| F8-2 | P3 | scan output names no files | FIXED | `584c001`, `8156371` | close |
| F8-3 | P2 | maker got no impact list, carried by id range | FIXED | `593e857` (`impact --brief`, carry list) | close; the carry list still had errors in run 10, see F10-2 |
| F8-4 | P3 | maker wrote future timestamps, 2 wrong line ranges | PROCESS | product session | close; `discovery check` already caught it |
| F8-5 | P3 | scan counted 0 frontend test files | FIXED | `584c001` | close (run 10 showed 7) |
| F8-6 | P3 | Human Approved fact superseded by an unapproved one | FIXED by rule | the owner approved "a stale Human Approved fact goes to the owner" (`593e857`) | close |
| F8-7 | P3 | impact counted fresh facts as stale | FIXED | `593e857` (`fresh_skipped`) | close |
| F8-8 | P3 | usage-log two totals, stage split lost turns | FIXED | `bfe565b` | close |
| F8-9 | P3 | maker timestamp ahead of the clock | PROCESS | my brief, not the framework | close |
| F8-10 | P3 | `run-commands` ran 4 commands, plan said 3 | PROCESS | plan read a 12-line view of `project.yaml` | close; template step "list `validation_commands` from the file, not from memory" is optional |
| F8-11 | P3 | `state metrics` accepted a pending stage | FIXED | `584c001` | close |
| F8-12 | P2 | foreground `baseline` and `approve` hang, exit -1 | NOT A FRAMEWORK FAULT (tool console) | note in `PROMPT-product.md` and `RUN-PLAN-TEMPLATE.md` | close; the same exit -1 appeared in this session on `init` and `unittest` while the files were complete, which supports the cause |
| F9-1 | P3 | `usage-log` by hand reads the newest session of the folder | FIXED | `bfe565b` (`--session <id>`, by-hand note) | close |
| F9-2 | P3 | candidate pass has no known-findings list | BY DESIGN | the prompt reads one file | close; owner reads the table beside FINDINGS |
| F9-3 | note | exit -1 on foreground calls | same as F8-12 | | close |
| F10-1 | P2 | `Unknown` facts in neither list | FIXED | `e97f8d0` | close; unproven by a run |
| F10-2 (b) | P2 | changes outside `discovery_roots` not seen | FIXED | `e97f8d0` | close; unproven by a run |
| F10-2 (a) | P2 | claim counts files other than its cited path | PARTLY | `e97f8d0`: claim text in the carry list, `depends_on` field, guide rule in `repository-discovery.md` | keep OPEN until a refresh shows it works; the old facts have no `depends_on`, so the benefit starts with the next refresh |
| F10-3 | P3 | "Added files with no fact" printed 0 | FIXED | `e97f8d0` (folder cover by age) | close; unproven by a run |
| F10-4 | P3 | advice stays "full rediscovery" at ratio 0.01 | FIXED | `e97f8d0` (advice reason) | close |
| F10-5 | P3 | plan wording (`state check`, file path) | FIXED | `RUN-PLAN-10.md`, `RUN-PLAN-TEMPLATE.md` | close |
| F10-6 | P2 | checkpoints cannot be enforced inside a turn | FIXED by rule, not by code | meter read before each sub-agent call and at each stage start (`PROMPT-product.md`, `RUN-PLAN-TEMPLATE.md`) | keep OPEN until a run obeys it; enforcement is the product session's discipline, the framework cannot stop a turn |
| F10-7 | P3 | duplicate `state metrics` block | FIXED | `61a35e4` (`--replace`, duplicate refused) | close |

## 2. What is left
- Two items stay open on evidence, not on work: F10-2 (a) and F10-6. Both close only when a later run shows them working. Neither needs code now.
- Nothing in FINDINGS-8 to FINDINGS-10 needs a fix batch. The one candidate for further code is not a finding: the run 10 total (196.64 credits against 147.69 for run 8) shows that the refresh brief did not lower cost, and no finding asks for a change to that.
- Not read for this note: FINDINGS-1 to FINDINGS-7. `FRAMEWORK-STATE.md` records F7-1 to F7-5 as fixed or closed in `a336290` and `fw-final3`; F6 items in `d62de2a`. I did not re-check them.
- Owner-only items from these files stay with the owner: RV-30..32, PR #9, F-0266, the run 9 credits figure.

## 3. Limits of this triage
Status comes from commit messages, state bullets and one grep, not from reading each diff. "Unproven by a run" means a unit test exists in the log but no refresh has used the change.

## 4. Decision
Accepted by the owner on 2026-12-20: 21 rows closed, F10-2 (a) and F10-6 stay open until a run shows them working.
