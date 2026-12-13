# Usage log

Written by `python ai-sdlc/scripts/pipeline.py usage-log` (Stop hook `usage-log`) from the session's
`usage_summary` records in `~/.kiro/sessions/`. Credits only: Kiro does not record tokens. This file is
rewritten each run and is git-ignored. The hook can run before the last turn's record is saved, so run
the command once by hand at the end of a run.

- Session: `sess_11cb2e82-6e2f-4925-9e5f-36a643b6d7a0`
- Updated: 2026-12-13 16:59:02 UTC
- Turns: 7
- Credits used: 9.00 (sum of per-turn credits: 6.72)
- Agent time: 4.0 minutes
- Latest context use: 6.6%
- The lines above and the per-turn table describe the latest session only; the table per workflow and stage adds the other sessions in range.

## Per workflow and stage (approximate)

A turn is counted once, by its start time, in the latest-started stage window that contains it. Windows run
from the first start of the stage to its completion (rework time is inside). A turn that starts between two
stages of a workflow (a human wait, the approval, the commit work) is counted in the stage that completed most
recently before it. This rule is approximate. Turns before the first start or after the last completion of every
workflow are listed as `outside stages`. The latest session is read in full; the other sessions of this
repository add the turns that start inside a workflow's date range.

Sessions read: 5 (range 2026-12-10 04:16:22 to 2026-12-13 16:56:57 UTC)

| Workflow | Stage | Sessions | Turns | Credits | Agent time (s) | Tool calls |
|---|---|---:|---:|---:|---:|---:|
| discovery-002 | architecture-runtime | 2 | 3 | 7.50 | 269 | 45 |
| discovery-002 | baseline-approval | 2 | 8 | 7.02 | 196 | 26 |
| discovery-002 | build-test-deploy | 2 | 7 | 38.99 | 1164 | 148 |
| discovery-002 | code-analysis | 1 | 3 | 32.07 | 1045 | 166 |
| discovery-002 | commit | 1 | 6 | 4.64 | 168 | 23 |
| discovery-002 | debt-risk | 1 | 2 | 4.88 | 141 | 24 |
| discovery-002 | repository-discovery | 2 | 3 | 1.04 | 40 | 5 |
| discovery-002 | validation | 1 | 2 | 2.63 | 73 | 9 |

## Per turn

| Turn | Ended (UTC) | Credits | Running total | Agent time (s) | Tool calls | Status |
|---:|---|---:|---:|---:|---:|---|
| 1 | 2026-12-13 16:50:46 | 2.08 | 2.08 | 71 | 12 | success |
| 2 | 2026-12-13 16:51:34 | 0.46 | 2.54 | 12 | 1 | success |
| 3 | 2026-12-13 16:52:21 | 0.40 | 2.94 | 18 | 2 | success |
| 4 | 2026-12-13 16:53:17 | 0.44 | 3.38 | 10 | 1 | success |
| 5 | 2026-12-13 16:54:07 | 0.38 | 3.76 | 17 | 2 | success |
| 6 | 2026-12-13 16:55:24 | 0.82 | 4.58 | 25 | 4 | success |
| 7 | 2026-12-13 16:57:17 | 2.14 | 6.72 | 85 | 13 | success |
