# Triage of run 11 findings F11-1 to F11-22 and R-4 to R-10 (DRAFT 1, no code, no credits)
Written 2026-12-20 by the framework session, same method as `TRIAGE-NOTE.md`. Task of the "RUN 11 FINISHED" state bullet. Sources: `FINDINGS-11.md`, `HABITTRACKER-REHEARSAL-NOTE.md`, and the ServiceForge code at `6eed185` (files named in the Where column, read for this note). I ran no test. Words: FIX (goes into the `fw-final12` batch), TEXT (process text in `PROMPT-product.md` / `RUN-PLAN-TEMPLATE.md`, step c), DEFER (design, owner decides), CLOSE.

## 1. Where the product session's reading was checked and differs
- F11-6: the "Sub-agents: n, delegated credits x" line exists (`pipeline_tools/trace.py:335`). It is written once, when the workflow turns `done`. Per-stage blocks cannot hold it (the figures come from `usage-log`, which is complete only after the turn ends). So the fix is a doc sentence, not code.
- F11-17: `state approve` already prints "tasks of <stage> not Built, left as they are" (`aisdlc.py` about line 903, A2). The gap is that it only warns after the state is written, and a task set Built afterwards is never Verified (`state task` refuses Verified). The product session set the tasks after the approve; the orchestrator text already says to set them before.
- F11-14: not a gap. `developer-agent.md` already says the agent reports and the orchestrator runs `state task`. Run 11's product session did the order wrong. One real error found on the way: `tester-agent.md` step 4 tells the tester to set plan tasks to `Verified`, which only `approve` may do.
- F11-15: adding `test-report.md` to `findings:` is not enough. No framework text names `test-report.md`; the tester chose it. The card counts only rows with ids `RV-n` or `DR-n` (`card.py` `ROW`), and the tester's rows are `D-1`. The fix needs the stage key, the tester text, and the id rule together.
- F11-2: confirmed, `_card` prints no spec ids.
- F11-10: confirmed. `sync-run.mjs` takes the lock, then reads `EXTRACT_SOURCES_FILE` and logs `ERROR ENOENT`; the log call also creates `sdlc-docs/memory/`.
- R-9: confirmed. `init_new` writes three files; `.pushscan-allow` is not among them. HabitTracker's file has 5 glob lines.

## 2. Table
| Id | Sev | Subject | Decision | Where (checked) | Proposal |
|---|---|---|---|---|---|
| F11-1 | P3 | ba, architect, reviewer sub-agents have no shell (cannot run `lint_spec`, `gate`) | DEFER | `ai-sdlc/agents/*.md` tool lists | Least privilege by design; the orchestrator ran the scripts. Owner decides whether makers get a shell. |
| F11-2 | P3 | card at requirements lists no AC or EC ids | FIX | `card.py` `_card` | Card prints a line "Spec ids: AC-1..AC-n (n), EC-1..EC-m (m)" read from `spec.md` when the stage output is a spec. Test. |
| F11-3 | P3 | `usage-log` shows 0 finished turns at the start of a run | CLOSE | by design, the hook writes at the end of a turn | The "Not in a finished turn yet" line is the reading. |
| F11-4 | P3 | approve left spec Status `In Review` | CLOSE | `_spec_status_warning` (F6-1) printed the warning | Works as designed. |
| F11-5 | P2 | no checker sub-agent at design-review, no `Sub-agents` line | CLOSE | `feature.yaml` `checker: null`; line is F11-6 | Duplicate of F11-6. |
| F11-6 | P2 | metrics.md blocks show no `Sub-agents` line | FIX (text) | `trace.py:335`, state-and-audit guide | One sentence in `stages/common/state-and-audit.md` and the metrics example: the line is in the "Trace summary" written when the workflow is done; per-stage blocks show `unavailable` until the turn ends. No code. |
| F11-7 | P2 | `spec-change` resets every later stage, extra gate for unchanged artifacts | DEFER | `state spec-change` design (F7-3) | Owner decides; a "carry over unchanged stage" option is a design change. |
| F11-8 | P3 | `card-review` refused before `state card` was re-run | CLOSE | works as designed | |
| F11-9 | P3 | sub-agent "high load" failure, edits had landed | CLOSE | process, F8-12 style | Product session checked the files before re-dispatching; no second call. Delegated credits were still charged (17.32 to 18.79). |
| F11-10 | P3 | memory-sync hook runs and logs ENOENT when memory is off | FIX | `memory_pipeline/src/sync-run.mjs` | Exit 0 at once, before the lock and the log, when `EXTRACT_SOURCES_FILE` does not exist. Node test added. `hook.test.mjs` sets `MEMORY_SOURCES_FILE`, so existing tests are unaffected. |
| F11-11 | P2 | developer wrote tests the plan gave to an independent writer | DEFER | developer-agent and plan rules | Owner decides: forbid test-file writes for the developer, or accept and have the tester review (it did, N-5). |
| F11-12 | P3 | one unconfirmed Playwright ECONNREFUSED on a cold start | CLOSE | environment, 3 reruns passed | Not reproducible. |
| F11-13 | P3 | GET and POST share one route, `act()` warning | CLOSE | product code, not the framework | |
| F11-14 | P3 | developer does not run `state task` | CLOSE | `developer-agent.md` and `orchestrator-agent.md` already split it | See F11-17 for the order problem. |
| F11-15 | P2 | test stage card NOT CHECKED, defect table in `test-report.md` | FIX | `feature.yaml` test stage, `tester-agent.md`, `card.py` `ROW` | Add `findings: [test-report.md]` (no version bump, same as run 7 for `review`); tester text: write the defect table to `test-report.md` of the workflow folder with columns ID, Severity, Status and ids `RV-n`; fix step 4 (no `Verified`). Test: a test stage card counts a Major from `test-report.md`. Check `workflows --check` and the history copy test first. |
| F11-16 | P2 | cost estimates for tester and review too low | TEXT | `PROMPT-product.md`, `RUN-PLAN-TEMPLATE.md` | Largest earlier call of the same kind times 1.5, narrow brief (attempt 2: 1.84 against 12.18). |
| F11-17 | P2 | approve before tasks are Built leaves them never Verified | FIX | `aisdlc.py` approve, `state.py` `verify_tasks` | Refuse `state approve` when a task of that stage is `Todo` or `Doing`, unless `--accept-open-tasks "<reason, 15 characters or more>"` (reason to `audit.md`, like `--accept-not-ready`). Refusal comes before the write. Orchestrator text: set tasks Built before the approve. Tests for refusal, override, and a stage with no tasks. |
| F11-18 | P2 | PowerShell edits corrupted text (backtick escapes, ANSI writer) | TEXT | `PROMPT-product.md`, `RUN-PLAN-TEMPLATE.md` | UTF-8 writers (`[IO.File]`, never `Set-Content` in Windows PowerShell 5), single-quoted strings. |
| F11-19 | P3 | code-review-agent's update script emptied RV rows | CLOSE | agent reported and rebuilt; card counted 0 open, 6 resolved, 4 carried | Process. |
| F11-20 | P2 | main-session turns cost 1 to 2 credits each, 45 percent of the run | TEXT | `PROMPT-product.md`, `RUN-PLAN-TEMPLATE.md` | State it in the estimate rule; fewer, larger turns per gate. |
| F11-21 | P3 | `gh auth` works while `origin` is a local bare repo | FIX (text) | `stages/delivery/pull-request.md` step 4 | Give the `gh pr create` command only when `git remote get-url origin` is a GitHub URL; otherwise record `not_configured`. |
| F11-22 | P3 | pull-request guide expects only 3 modified files | FIX (text) and TEXT | `pull-request.md` step 1 | Guide: tracked changes may include `metrics.md`; untracked run files are listed, not blocking. Product text: the run plan names the expected `git status`. |
| R-4 | P3 | `product-exclusions.txt` mixes framework and project entries | DEFER | `ai-sdlc/config/` | Design: split the file, or say "merge by `git diff`". |
| R-5 | P3 | one regex cannot give test totals for pytest, Vitest, Playwright | DEFER | `count` in `project.yaml` | Design: accept partial counts. |
| R-6 | P3 | `discovery scan` names no frameworks for `e2e/` and dev tools | DEFER | `discovery.py` | Minor. |
| R-7 | note | Playwright download, Vite host (scaffold) | CLOSE | environment | |
| R-8 | note | some kit text says the kit has no remote | TEXT | state "Where things are" (line 179); `README.md` line 3 not checked | Correct the kit text in step (c). |
| R-9 | P2 | first push of a new install blocked by framework fixtures | FIX | `aisdlc.py` `init_new`, `push.py`, `INSTALL.md` section 5 | `init --new` writes a starter `.pushscan-allow` with the 5 glob lines HabitTracker uses (never overwritten); the header says the lines are framework fixture paths. INSTALL says so for an existing project (`init --new` keeps the file if present; add the lines by hand otherwise). Test in `test_init_new.py`. |
| R-10 | note | delivery stages need an `origin` remote with `origin/HEAD` | FIX (text) | `INSTALL.md` section 5 | One line: the delivery stages need `origin` with `origin/HEAD` set; a local bare repository is enough. |

## 3. What the fix batch touches
Code: `aisdlc.py` (init_new, approve), `card.py`, `sync-run.mjs`. Workflow: `feature.yaml` (test stage `findings:`). Agent text: `tester-agent.md`, `orchestrator-agent.md` (so `init` must run). Guides: `build-and-test.md`, `pull-request.md`, `state-and-audit.md`, `metrics.example.md`. Docs: `INSTALL.md`, `CHANGELOG.md`, `VERSION`.

## 4. Limits
I read the code paths named above and not every caller. F11-15 depends on a check I have not yet made: that a `findings:` entry for a missing file is skipped without a parse problem (`card.resolve` lines 94 to 101 say it is, the docs agree). Tests that compare `feature.yaml` with `history/feature-0.5.0.yaml` may fail when the stage key is added; I find out in step (b).

## 5. Decision
Open: the owner's word on each row.
