# Loop 2 handoff: run 2 findings for the framework session
Written by: product session (chat 8), 2026-12-12. Read by: framework session. Source of truth: `FINDINGS-2.md` (rows, evidence, fix-check table, run summary). This note only groups the findings by proposed fix.

## Run 2 result
Feature-005 (wo-list-filter) ran all 12 stages on `fw-run3`. Delivery done: C d2415aa, R1 5c1d398, R2 6806725, PR #3 open (owner merges). `state check` STATE OK, traceability OK with `--waive "AC-12,AC-19,EC-12"`. No guard bypass, no lost state, no port 8080. Loops used: 1 of 3. Findings: 20 ids (P1 2, P2 9, P3 9).

## Fix-check results (fw-run3)
Worked: F1-9, F1-10, F1-11, usage hook (with limit F2-20), first_started metric, spec change, rework cap.
Failed: gate card (3 human gates), F1-3/4/5 stale resume checkpoint (chats 2 to 4), F1-2 memory retrieval (architect reads whole file).
Not exercised: F1-6 (no GET /api/jobs existed, F2-1), F1-12 (user-stories was executed).

## Proposed loop 2 scope, in priority order
| # | Fix | Findings | Why |
|---|---|---|---|
| 1 | Gate card reads the right review source and never prints "ready" when it cannot parse | F2-2 (P1), F2-9 (P1), F2-16, F2-12, F2-6, F2-4, F2-8, F2-10 | Stop rule "wrong gate result" fired 3 times; owner decided from the reviewer files. Card reads fixed cells of plan.md or spec tables, not the stage's review file (design-review, review), drops rows, says "0 run(s)", crashes on non-ASCII (needs PYTHONIOENCODING=utf-8). |
| 2 | A way to set plan task status Built and Verified | F2-7, F2-15, F2-17 | No command sets it; `state check` goes red after approve of test and review; plan rules forbid the orchestrator editing plan.md. Needs a command or a documented hand-edit rule. |
| 3 | Usage log across sessions | F2-20 | Log covers one session; run 2 spans 7 chats, so no run total or per-stage credits. Human-wait turns land "outside stages". |
| 4 | Push-review and pull-request friction | F2-18, F2-19 | Guard blocks `git push --dry-run` that the run plan asks for; push-review report quotes the owner email, so `push --strict` flags R2 and guard blocks `commit --amend`. Tell agent to omit author emails; plan says the owner runs the dry run. |
| 5 | Tester-agent time limit | F2-11 | Sub-agent timed out at 60 min, left files behind, no report. |

## Defer (P3, wording or cost)
F2-1 (run plan premise: no GET /api/jobs), F2-3 (lint cannot take a withdrawn FR), F2-5 (maker/checker agents have no shell; ADR number collision 018/019 with demo/sla-tracking), F2-13 (traceability counts IDs after spec evidence section, lists waivers twice), F2-14 (`status` shows wrong phase while stage is test), F1-2 memory (give architect a search tool).

## What the framework session needs to do
1. Fill the triage table in `FINDINGS-2.md` (decision, fix reference).
2. Fix the loop 2 scope above, publish a new tag, and set "Tag that includes it" on the fixed rows.
3. Write RUN-PLAN-3 from the new tag. Product session starts with the start checks again.

## Owner items, not for the framework session
Review and merge PR #3; renumber ADR-018/019 at merge if they collide with demo/sla-tracking (and their ADR-016/017 citations).
