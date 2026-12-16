# Memory with/without experiment plan (step 5, 2026-12-15)
Status: STOPPED after one run per arm on 2026-12-16 by the owner's choice; result in section 13. Earlier status: owner CONFIRMED the plan on 2026-12-15 (injection route, base `fw-exp1`, spec v3.0, brief only, checklist, pass criteria, stop rules). Plan step 2 is BUILT in the ServiceForge working tree (section 12), awaiting the full suite and a commit say. The credit cost is NOT approved. No tag, branch or experiment run exists.
Source: PLAN.md section 3b. Design inputs: `PROGRESSIVE-DISCLOSURE-NOTE.md`, `design-check` I2.

## 1. Question
Does injecting memory at the architect stage change what the architect finds and decides, and what does it cost in credits and tokens?

## 2. The injection gap (I2)
- `design-check` I2 passes only if a file in `.kiro/hooks/` contains `cli.mjs query` (`injectionHooks()` in `design-check.mjs`). The five hooks are three `PreToolUse` guards, plus two `Stop` hooks (memory sync, usage log). None queries.
- Today nothing injects memory. `architect-agent.md` step 1 says only "if the memory store is queried (...)". The architect has no shell, so it never does. Runs 8 and 9 had no injection.
- `agentSpawn` or `userPromptSubmit` hooks are not proven to reach a delegated sub-agent in Kiro IDE.
- Fix (owner approved): new `pipeline.py memory-brief --role Architect --feature N`.
  - Runs `cli.mjs query --extracted --brief --features 1,2,3,4,5,all --as-of <spec approval date>` with `MEMORY_CALLER=arm-on`.
  - Query text is built from the spec (title plus FR/NFR/AC lines), not typed by hand.
  - Prints the block and writes it to the run folder (`memory-block.md`) with its sha256.
  - The orchestrator pastes the block verbatim into the architect delegation prompt, as it does for the `next_id.py adr` number.
  - `architect-agent.md` gets one sentence: use the injected block, do not query.
  - I2 is widened to pass when the orchestrator or stage steering names `memory-brief`. A real-hook probe is optional and later.
- Build cost: framework code and tests only (no LLM credits), in a separate approved step.

## 3. Frozen inputs
| Input | Value |
|---|---|
| Framework | New tag `fw-exp1` on `framework/loop1-flow1`: `368057e` plus the `memory-brief` commit. Tagging only when the owner says. Local until the owner publishes. |
| Why not `fw-run9` | `d8f941f` is before `c8281ba` (brief, `show`, `design-check`, golden runner). It has no brief format. |
| Spec | `sdlc-docs/state/workflows/feature-004/spec.md` v3.0, Approved 2026-12-11, from branch `demo/sla-tracking` (SLA tracking). Copied into a scratch branch `exp/memory-arch` cut from `fw-exp1`. |
| Reference result | ADR-018 (accepted 2026-12-11) and `design/adr-recheck.md` on `demo/sla-tracking`. The architect produced a real ADR for this spec, so there is output to score. Kept out of the arms' reach. |
| Memory store | Copy of `memory_store.extracted.json` (145 records), hash recorded. Records are dated up to 2026-12-14, so `--as-of 2026-12-11` is mandatory. It excludes later migration ADRs 020 to 024 and any record about feature 004 itself. |
| Sync | Memory-sync Stop hook disabled for the experiment, so the store does not change between runs. Re-enabled afterwards. |
| Open check | The spec went through rework cycles (v1 to v3). Confirm with the owner that v3.0 is the version to freeze. A v1.0 spec is closer to what the first architect pass saw. |

## 4. Arms
| Arm | Setup | Runs |
|---|---|---|
| OFF | No memory block in the delegation prompt. The memory sentence is not in the architect prompt. Store file moved aside, so a stray query returns nothing. | 3 |
| ON | `memory-brief` block pasted in. Brief format only (see 7). Same store copy, same `--as-of`. | 3 |
| Search tool (F1-2) | Only if ON gains little because records are missed (see 8). Not budgeted. | 0 |
| Confirmation | One full SLA workflow rerun pair (OFF and ON), after the main result. | 1 pair |
Each run starts from the same scratch branch state (spec only, no ADR 018, no feature-004 state), in a fresh session. Order is interleaved (OFF, ON, OFF, ON, OFF, ON) to spread any drift in the model or service.

## 5. Known-records checklist (`handoff/known-records-feature-004.json`, CONFIRMED by owner 2026-12-15)
Built from the ADR-018 text, which cites these earlier records: ADR-016 (7 times), ADR-017, ADR-005, ADR-001, and "Feature 1" and "Feature 3" decisions. Candidate must-have ids in the extracted store:
- `mem-x-adr-016`, `mem-x-adr-017` (dated 2026-12-10, before the as-of date)
- `mem-x-adr-005`, `mem-x-adr-001`
- `mem-x-rule-booking-conflicts`, `mem-x-rule-api-error-contract` (rules the design touches; owner to confirm)
Each entry lists the id and match strings (for example `ADR-016`, a title phrase) so a citation is an exact string match. Must-not ids: any superseded record, any record dated after 2026-12-11, any record about feature 004. The list is drafted by a script from ADR-018, then confirmed by the owner before any run. It is frozen before the first run and is not changed after the results are seen.

## 6. Scoring script (`score_arm.py`, no LLM)
Inputs per run: the run's ADRs, `decisions.md`, `plan.md`, `memory-block.md` (ON only), `retrieval.log`, the Kiro session file and `usage-log.md`.
Recorded per run:
- credits (main and delegated lines separately, if the split exists; else the total)
- tokens (estimated from the session file; Kiro records credits only, so flagged as estimates)
- files opened, files searched, tool calls, turns, elapsed time
- records cited (checklist ids found in the ADR text), recall of must-haves, must-not hits
- records injected and records cited from the injection (ON), to show how much of the block is noise
- ADR count, and whether any ADR is missing a decision ADR-018 makes (manual note, not scored)
Output: one JSON row per run and one summary table per arm (mean and range of the 3 runs).
The script is tested on a fixture (ADR-018 itself should score full recall, an empty ADR zero).

## 7. Format
Brief only in the LLM runs. The offline golden set (tune queries, JSON store, today) gives full 0.528 and brief 0.778 mean recall, with no query worse, so the format comparison is free and already done. A full-format arm would add 3 runs (about 50% more) and is only added if the owner asks. Note for scoring: the architect has no shell, so it cannot run `show`. Detail means `read` on the source file, and that shows up in files opened.
Hold-out queries stay unscored until tuning is finished.

## 8. Pass criteria (draft, owner confirms)
- ON mean recall exceeds OFF mean recall by at least 0.20.
- No must-not hit in any ON run.
- ON mean credits at most 20% above OFF mean credits.
- Range across the 3 runs is reported. If the ranges of ON and OFF overlap fully, the result is "no clear difference", not a pass.
- Trigger for the F1-2 search arm: ON mean recall below 0.70 because must-have records are missing from the injected block (read from `memory-block.md`, not guessed).

## 9. Stop rules
- Stop and report if a single run costs more than twice the pilot cost.
- Stop if the OFF arm already scores 0.80 recall or more after its 3 runs. Memory then adds little for this spec.
- Stop if the injected block is empty or its hash differs between ON runs.
- Stop if an architect run writes outside its allowed paths, or touches `main`, any tag, or port 8080.
- Stop at any gate failure that is not the run's own result. Report it, do not work around it.
- No retries of a failed run without the owner.

## 10. Cost estimate (credits)
No architect-stage credit figure exists in the repo: `metrics.md` for feature 004 says tokens unavailable, and the usage log is git-ignored. Figures below are assumptions and are replaced by a measured number from the pilot.
| Item | Basis | Credits |
|---|---|---|
| Pilot: one OFF run | measured, becomes the unit cost U | assume 4 to 10 |
| Main: 6 runs (3 OFF, 3 ON, pilot counts as OFF 1) | 6 x U | 24 to 60 |
| Confirmation pair (full SLA OFF and ON) | not estimated: needs the credits of the original SLA run from its usage log, which was not read | ask before this step |
Reference points: loop 2 part B review 7.44 delegated credits; that session 32.26 credits over 12 turns, median 0.49 per turn.
Approval is requested per stage: (a) build and test `memory-brief` and the scoring script (no experiment credits), (b) pilot run, then the owner sees U and approves the remaining 5 runs, (c) confirmation pair after the main result.

## 11. Steps and who does them
1. Owner confirms: checklist, spec version, pass criteria, stop rules.
2. Framework session builds `memory-brief`, widens I2, writes `score_arm.py` and `known-records.json` (tested, committed by name on owner say, no tag).
3. Owner says tag: `fw-exp1`; scratch branch `exp/memory-arch` created.
4. Pilot (OFF run 1), scored by the script. Owner approves the cost of the rest.
5. Runs 2 to 6, interleaved. Script scores each. Report table and the pass or fail by section 8.
6. If passed: confirmation pair. Then make brief the default injection format (owner decision 2026-12-15).
7. Remind at the end (also carried in the state file): usage-log credit split (main, delegated, auxiliary lines) and the sub-agent cost demo (baseline 7.44 delegated credits).

## 12. Built in plan step 2 (ServiceForge working tree, uncommitted)
- `ai-sdlc/scripts/pipeline_tools/memory_brief.py` and `pipeline.py memory-brief --role Architect --feature N --as-of YYYY-MM-DD [--features ...]`.
  - `--as-of` is required (no guessing of the approval date). Query text is the spec title plus the intent, scope, out-of-scope and dependency rows, cut at 1200 characters.
  - Feature filter: every other `feature-NNN` folder plus `all`, so the feature's own records never come back.
  - Fixed flags: `--extracted --brief --json`, `MEMORY_CALLER=arm-on`. The store folder follows `MEMORY_STATE_DIR` when set (use it for the frozen store copy).
  - Prints the block plus one footer line (`as-of`, filter, record count, tokens, first 16 hex of sha256). Writes `memory-block.md` next to the spec. An empty block exits 3 and writes nothing (stop rule).
  - Live check on feature 3 (as-of 2026-11-30): 10 records, 355 tokens, exit 0. The scratch `memory-block.md` and the extra `retrieval.log` line were removed.
- I2: `injectionHooks()` accepts single files and the pattern `pipeline.py memory-brief`; `cli.mjs design-check` also scans `ai-sdlc/agents/orchestrator-agent.md`, which has a new row "Before dispatching the Architect, only when the run plan says memory is on". Live `design-check`: I2 PASS, 10 pass, 1 warn, 1 info, 1 skip, 0 fail (before: 1 fail).
- `architect-agent.md` step 1: use a passed block as given, name record ids in the ADR, do not query. `sdlc-core.md` lists the command; `aisdlc.py init` regenerated the copies (3 files written).
- `ai-sdlc/scripts/score_arm.py` (`score` and `summarize`), no model calls. Row fields: arm, run, recall, cited, missed, must-not hits, and for ON also injected count, injection recall (misses in retrieval) and share of the block that was cited (ignored records). Credits, tokens, files opened and tool calls are passed in and stay null when not given. `summarize` checks the pass criteria of section 8 and the stop rule on OFF recall.
- Tests: `test_memory_brief.py` (9), `test_score_arm.py` (14), one new node test in `design-check.test.mjs`.

### Open risks found while building
1. Leakage by file search: the scratch branch cut from `fw-exp1` holds ADR files 020 to 024 (migration, dated 2026-12-13), which `as-of` hides from memory but the architect can still `grep` or `read`. This affects both arms equally, but it can raise OFF recall or add must-not hits. Option for the owner: delete those ADR files and their index rows on the scratch branch only. Default: leave them and read must-not hits as the signal.
2. ADR numbering: `next_id.py adr` on the scratch branch will not give 018. The checklist does not depend on the number.
3. `retrieval.log` records every query. ON runs add lines with caller `arm-on`; the scorer does not use the log yet. Use `MEMORY_STATE_DIR` per run if a clean log is wanted.
4. Credits, tokens and files opened are not read from the Kiro session by `score_arm.py`. They are passed as flags from the usage log after each run (usage-log credit split is the deferred item).

## 13. Result (2026-12-16): stopped after one run per arm (owner chose option 3)
Base: tag `fw-exp1` (`1aef94b`), branch `exp/memory-arch` (`0bef7f6`), SLA spec v3.0, frozen store sha256 `29FBE2A9...6761`, as-of 2026-12-11. Run artifacts: `AINativeEng\experiment-store\run-off-1\` and `run-on-1\` (outside the repo).
| | OFF run 1 | ON run 1 (as shipped: 10 candidates, 500 tokens, brief) |
|---|---|---|
| Credits | 10.71 (main 0.61, delegated 10.09, aux 0.01) | 9.80 (main 0.48, delegated 9.31, aux 0.01) |
| Time, tool calls | 393 s, 36 | 346 s, 32 |
| Recall of the 6 checklist records | 0.333 (adr-016, adr-017) | 0.167 (adr-016) |
| Injected records / of them in checklist / cited | none | 9 / 2 / 1 (cited share 0.111) |
| Must-not hits | 0 | 0 |
Findings:
1. The block reached the architect (brief 2179 against 677 characters, hash equal to the dry run) and changed no decision. Both runs chose an injected `Clock`. ADR-025 differs (response-body advice against Jackson module), which is variation between runs on a spec with several valid designs. ON text cites no block record except `adr-016`, which OFF cites too.
2. The architect finds the relevant ADRs by file search (OFF also found adr-017 and adr-004). Five of the nine injected records are feature 1 to 3 audit and bug records that do not bear on an SLA design.
3. Why the block misses records (offline, no credits): the store returns only the top 10 candidates by relevance before the rerank (adr-017 would rank 3rd but is outside the 10); rule-booking-conflicts, rule-api-error-contract, adr-001 and adr-005 have low keyword relevance and rank 17 to 36; the 500-token brief budget fits 9 to 11 records. Sweep on this spec: limit 10 / budget 500 finds 2 of 6; 20 / 500 finds 3; 20 / 800 finds 4; 30 / 1500 finds 6 with 30 records (almost the whole store).
4. The wide variant (20 candidates, 800 tokens) was chosen before looking at more runs and checked on the golden-set tune queries (hold-out not scored): shipped 10 / 500 mean recall 0.778; 20 / 500 0.695; 10 / 800 0.778 with one must-not violation; 20 / 800 0.695 with one must-not violation and about 16 other records per query against 8. It does not help on the golden set, so it was not run on the product.
Pass criteria (section 8) were not evaluated: n=1 per arm, no overlap or gain test possible. Not claimed: that memory never helps. Claimed: as shipped, injection added nothing measurable on this spec; the architect's own file search covers the records an SLA design needs.
Credits spent: 20.51 of the estimated 64. The confirmation pair and the search-tool arm (F1-2) were not run.
Possible next steps (owner decision, none started): (a) F1-2 architect search tool, justified by findings 2 and 3 only if a spec exists where file search misses records; (b) a spec whose decisions are less visible to grep (for example a decision recorded only in an audit or bug record) as the next test of injection; (c) lever C (extractor keywords) stays skipped as the owner decided; (d) DONE 2026-12-16: brief is the default for the CLI (golden tune 0.778 against 0.528; hold-out G10 1.00 against 0.33). Owner decided on 2026-12-16 to SKIP (b) until a real run shows the architect missing a decision that sits only in a bug or audit record (that would also be the case for (a)).
