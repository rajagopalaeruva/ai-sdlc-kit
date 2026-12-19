# FINDINGS-10: measuring discovery refresh `discovery-004` (run 10)
Decision: STOP, pass with exceptions (owner verdict in chat, 2026-12-19: "stop, pass with exceptions"). All 9 stages done, `state check discovery-004` STATE OK, `discovery check --strict` exit 0, baseline version 3 (workflow discovery-004, commit cdfc98f, 328 facts), no active fact names Angular or Java 17 as current, the counts of events 1 to 6 are recorded. Exception: credits 187.40 (finished turns, plus the last turn) against the approved cap 160; the owner raised the cap to 185 and then 200 in writing. Checkpoint 140 and the stop line 150 were crossed inside the validation turn without a stop (F10-6).Format: id F10-n, severity P1 to P3, stage, stops the run, evidence. Written by the product session as each finding happens.

## Credits (corrected by the framework session, 2026-12-19)
The figures below and in the table (187.40, +39.72) are the product session's count, taken at 17 turns. The framework session re-read the session file `sess_02a036fb` (20 turns): finished turns 196.64, meter 196.65. The extra 9.24 is in the closing turns: push-review 11.82 (table 6.54) and outside stages 5.25 (table 1.29). Stage rows up to `commit` are unchanged. Comparable figures: through `commit` run 10 180.86 against run 8 146.21 (+34.65); whole session 196.64 against 147.69 (+48.95). The final figure against the cap of 200 is 196.64. The conclusion (no saving claimed) does not change.

## F10-1 (P2, repository-discovery, does not stop the run)
The refresh brief does not look at facts without a source path (status `Unknown`). They are in neither the stale list nor the carry list, and some of them hold text that is wrong after the refresh.
Evidence: `sdlc-docs/refresh-brief.md` (run 10, 125 stale, 70 carry) leaves 31 of the 226 facts in neither list; two of those (F-0006, F-0134) are in the whole-repository section, so 29 facts appear nowhere in the brief. Seven of them had wrong or outdated text:
- F-0172 (specs unread; found at debt-risk review: the Feature 2 and 3 specs state there is no access control, now F-0332 and F-0333), F-0045 (Node range "Angular 17.3 requires ..."), F-0164 ("The pom fixes Java 17 ... Spring Boot 3.2.5"), F-0159 ("The frontend has no tests at all"), F-0102 and F-0230 (counts of 13 and 25 test files), F-0197 and F-0198 (answered by F-0223 and F-0225 but never superseded).
The maker found them only because the product session grepped the whole ledger for `Angular`, `Java 17` and `13 test`. The brief's rule "carry only what is in the carry list" does not cover them.
Suggestion for the framework session: list `Unknown` facts in a third section ("no source, review the note") or in the whole-repository section.

## F10-2 (P2, repository-discovery, does not stop the run)
The carry list holds facts that are wrong now. Seven of its 70 facts were found false at the current commit (reviewer pass and the maker's own grep): F-0079, F-0099, F-0119, F-0122, F-0148, F-0170, F-0195. All seven were superseded by the maker. Two causes:
(a) The claim counts or describes things in other files than its `source.path`, so "no changed file under the cited path" cannot see the change.
- F-0170 cites `ServiceForgeApplication.java` (unchanged) and says "the seven endpoints are GET and POST only"; there are eight and one is PATCH (`JobStatusController`). Now F-0308.
- F-0079 cites an unchanged test file and says "Of 13 test files, two were read"; there are 35. Now F-0313.
- F-0099 cites `MockDataStore.java` (unchanged) and says no code edits a job except `bookJob`; `changeJobStatus` does. Now F-0312.
- F-0119 (reservation flow in Angular class names), F-0122 ("components read err.error.message") and F-0195 ("the frontend environment file must be edited") cite unchanged backend files but describe the frontend that was replaced. Now F-0309, F-0310, F-0311.
(b) The brief lists only changed files inside the discovery roots. `sdlc-docs/knowledge/development/stack-conventions.md` changed since 67395df (git diff: 13 lines; now "React ... Vitest with Testing Library ... Playwright"), but it is outside the roots, so the facts citing it stayed on the carry list. F-0148 ("the frontend has no test runner") is false now; reviewer RV Blocker B-1 caught the first draft of the maker's claim about it. Now F-0314 and F-0315.
Not corrected, carried on purpose: F-0141, F-0219 and F-0222 (validation-commands.json, unchanged) describe the build of the earlier frontend and are true as a record of that run; F-0300 (Unknown) says what they do not cover. F-0019 quotes a comment that names the old frontend framework; true as a quote, F-0299 says it is outdated.
Same class as F8-7 (the brief counts by path, not by claim), plus the roots limit in (b).
## F10-3 (P3, repository-discovery, does not stop the run)
Section "Added files with no fact" printed 0 although files such as `SlaCalculator.java`, `SlaJobMapper.java`, `ClockConfig.java`, `frontend/src/App.tsx` and the whole `frontend/src/components` folder were added.
Evidence: brief line "## Added files with no fact (0)" next to "A backend/.../SlaCalculator.java" in the changed list. The cause is probably that facts citing a folder (`backend/src/main/java/com/serviceforge`, `frontend/src`) count as covering every file below it. The section cannot find new code in a folder that already has a fact.

## F10-4 (P3, repository-discovery, does not stop the run)
After the refresh, `discovery impact --since 67395df --brief` prints "Stale facts: 2 of 197 cited (ratio 0.01, threshold 0.3). Advice: full rediscovery." The advice stays "full rediscovery" with a ratio far below the threshold. Probably the full triggers (pom.xml, package.json files changed since the baseline) force it. The two stale facts are the two Human Approved facts the maker may not rewrite (F-0204, F-0205). Run 8 reported the same advice after its maker (ratio 0.508, F8-3).
Evidence: output of the command after the maker pass (not written to a file).

## F10-5 (P3, plan wording, does not stop the run)
The "Session start checks" of RUN-PLAN-10.md name `state check` without a script, and `discovery-version.json` without a path. `state check` is `aisdlc.py state check` (`pipeline.py state check` is not a command, exit 2); the file is `sdlc-docs/knowledge/discovery/discovery-version.json`. Not a framework defect.

## Notes, not findings
- The first `discovery scan --since 67395df --refresh` result was lost from the tool output (display glitch); the repeat printed "scan: kept 7, changed 0, added 0, removed 0". The change (5 scan facts F-0006 to F-0010 rewritten, F-0231 and F-0232 added, history file `scan-20261219T061424Z.jsonl`) is in the files. The F8-2 check ("the scan lists paths") could not be done on the repeat run (nothing changed).
- `usage-log` shows only finished turns; the open turn is listed apart ("Not in a finished turn yet", session meter). A stage row can only be read after the turn that did the stage has ended. Known from the header text, not a defect.

## Event 5 note (Human Approved facts)
Stale Human Approved facts reached the owner as the rule requires; the maker did not rewrite them. F-0204 ("13 test files", 35 at HEAD) was not carried wrong: the owner superseded it with F-0290 (35 files). F-0205 (describes the removed Angular files) was an absence claim about contents with a current counterpart; the owner had it superseded by F-0264 (no new fact). Its "no spec files" part has no match in F-0264 (now 7 test files, F-0266). Replacements stay unapproved until baseline-approval.

## F10-6 (P2, validation, did not stop the run; process)
Checkpoint 140 and stop line 150 were crossed inside one turn (validation) without a stop. The product session read the meter only after `stage-done`; two validator sub-agents cost about 15 of the turn's 30.66. Then the gate presentation turn passed the cap 160. Evidence: PRODUCT-STATE.md Run 10, entries "Stage validation" and "CAP 160 EXCEEDED". Cause: a stage-level reading cannot enforce a mid-stage checkpoint; the meter must be read before each sub-agent call.

## F10-7 (P3, code-analysis, does not stop the run)
`metrics.md` of discovery-004 holds two `## code-analysis` blocks. The first `state metrics` call's output was lost in the tool display, and the call was repeated. Same class as F8-12 (foreground output lost), with a non-idempotent command. Evidence: `grep '^## ' sdlc-docs/state/workflows/discovery-004/metrics.md`.

## Notes on the stage rows
- `architecture-runtime` has no row: both it and `build-test-deploy` ran in one turn, which is counted in the later window (27.17 in `build-test-deploy`). The pair is compared together, as in run 8.
- The `validation` row (39.18, 2 turns) includes the turn that presented the baseline-approval gate (8.52), because that turn started before `baseline-approval` was started.

## Comparison with run 8 (event 10)
Per-stage credits from `pipeline.py usage-log --session` (run 8: session sess_f652f998; run 10: sess_02a036fb). Run 10 values are final for every stage; the last turn (R2, this table) lands in no stage row.

| Stage | Run 8 | Run 10 | Difference |
|---|---:|---:|---:|
| before the first stage | 0.36 | 1.29 | +0.93 |
| repository-discovery | 60.49 | 52.67 | -7.82 |
| code-analysis | 20.57 | 18.26 | -2.31 |
| architecture-runtime + build-test-deploy (not comparable: run 10 ran no commands) | 22.46 | 27.17 | +4.71 |
| debt-risk | 12.16 | 24.50 | +12.34 |
| validation (run 10 includes the gate turn) | 22.22 | 39.18 | +16.96 |
| baseline-approval | 4.93 | 11.33 | +6.40 |
| commit | 3.02 | 6.46 | +3.44 |
| push-review (and after) | 1.47 | 6.54 | +5.07 |
| **Total** | **147.68** | **187.40** | **+39.72** |

| Measure | Run 8 | Run 10 |
|---|---|---|
| Brief / impact before the maker | none (impact measured after the maker: 105 files, 96 stale, ratio 0.508) | 105 files, 125 stale of 195, ratio 0.641, carry 70, fresh_skipped 5, unresolved_commit 0 |
| Maker used the carry list | no (id range) | yes, by file; 7 of 70 carried facts were wrong (F10-2) |
| Facts before, after | 224, 337 | 226 (after the scan), 328 |
| New, superseded | 113, 112 | 102, 85 |
| Confirmed in place | not counted per fact | 56 stale facts, source commit moved |
| F-0072, F-0073 (run 8 RV-1 Major) | wrong, fixed in rework | right at once (F-0277, F-0278) |
| F-0204 (Human Approved, 13 vs 35 files) | carried wrong, superseded in rework | not carried wrong; reported to the owner, superseded by F-0290 on the owner's decision |
| Frontend test files in the scan (F8-5) | 0 (wrong) | 7 |
| Reviewer Blockers / Majors (all stages) | see FINDINGS-8 | 5 Blockers, 10 Majors, all fixed; 3 of the Blockers were the maker's own claims, 2 were the stale Human Approved facts |
| Validator verdicts in the run | see FINDINGS-8 | 100 (0 contradicted) |

Reading: the brief changed the quality of repository-discovery (right counts at once, no carried Human Approved error, a per-file trail). It did not lower the total: repository-discovery and code-analysis cost 10.13 less, but debt-risk, validation and the delivery stages cost 44.21 more, mostly in reviewer and validator sub-agents (delegated 44.16 in total) and their fix passes. One run per arm cannot separate this from model variance; no saving is claimed.