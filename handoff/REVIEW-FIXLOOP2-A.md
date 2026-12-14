# Review of FIXLOOP2-DESIGN-A.md (DRAFT 2)

Code read with `git show f7fac32:<path>` only. The working tree of `ServiceForge/` is on `demo/migration-react` (38b13a6), not `framework/loop1-flow1`. Between the two, `ai-sdlc/` and `.kiro/` differ only in `.kiro/agents/tester-agent.json`. No state was changed. Line numbers below are from f7fac32. `fw-run7` is the same commit.

**Verdict: READY_AFTER_FIXES** (Blocker 0, Major 8, Minor 9)

## 1. Citations

About 45 citations were checked. Most are right: `discovery.py` `:25`, `:719`, `:731-734`, `:753`, `:379-400`, `:639-651`; `card.py` `:58`, `:61`, `:93`, `:177`, `:234`, `:308`; `state.py` `:55`, `:993-998`, `:1019-1044`; `aisdlc.py` `:393-399`, `:587`; `usage_log.py` `:23`, `:134-144`, `:156-176`, `:228`; `pipeline.py` `:120-123`, `:155-165`; `guard_shell.py` `:377-384`; `reviewer-agent.md` line 7 and `:42-49`; `test_state.py:609`; the three hook files (PreToolUse, timeout 20, matchers `shell` and `fs_write|str_replace|fs_append|delete_file`); the agent tool lists.

Wrong or stale (Minor, m1):
- Group C item 2: `card.py:97-105` is `:94-102`. The `findings:` read is at `:94` (this one is right).
- Group F, F4-5: `discovery.py:117` is `:118` for the blank-line skip. `_write_facts :154` is `:152-155`, and the write is at `:155`.
- Group C item 3: "approve path (`aisdlc.py:600-640`)": `:600-607` is `resume` and `render`. The approve branch is `:620-652` (apply at `:620-629`, write and warning at `:636-640`, task verify at `:641-652`). `_metrics_warning` is `:471-489`, not `:471-488`.
- Group G: `guard_shell.py:359-366` is `:358-364`.
- "What exists", metrics `Credits`: `state.py:1019-1076` mixes two functions. The reader is `:1019-1044`, the entry writer `:1047-1081`.
- The note's `aisdlc.py` is `scripts/aisdlc.py`, not `scripts/aisdlc_lib/`. The "Paths are under `ServiceForge/ai-sdlc/`" line should say so, since two of the seven modules in the other citations sit in `aisdlc_lib/`.

## 2. Causes against the code

- F4-4: follows. `:639-651` archives, then rewrites, and `effective()` has no claim reference, as stated.
- F4-7: follows (`:676-700`).
- F4-11: the explanation (Stop hook writes the log after the approval turn) is consistent with `usage-log.json` (trigger Stop) and `state.py:1000`. Not reproduced, as the note says.
- F4-12: the code read follows (`others_read` is incremented before any turn is read, `:173`). But see M6: the conclusion "nothing is lost" holds only for the open workflow.
- F4-5: only half explained. The note says so. See M8.
- F5-6: follows for `approve` (`:478` returns None only for `stage-done` on a gated stage). The fix has holes, see M4.
- F5-16: the code claim is right (nothing in the approve branch reads `audit.md`). But FINDINGS-5 says "stage-done printed a warning about the missing metrics block, approve printed nothing". At f7fac32 it is the opposite: `stage-done` on a gated stage returns None (`:478`), and `approve` always warns. The note does not reconcile this. See m3.

## 3. Blocking-level and major issues

**M1. G: a hung trace write turns a deny into an allow.** Section G: "The write must never fail or slow a tool call (same pattern as the `usage-log` hook: catch everything, exit 0)". A try/except covers failures, not stalls. A locked file or antivirus scan on Windows blocks `open()` or `write()`. The hook then hits the 20 s timeout, and the guard comment in the repo says Kiro runs the command when a hook times out. A `git push` deny would be lost because of a log write. The usage-log hook is no precedent: it runs at Stop, not before a tool call, and its timeout is 10 s. Resolve: write only after stdout and stderr are flushed, inside a worker thread joined with a budget (for example 0.2 s) and abandoned on expiry. Use `os._exit(code)` or the daemon thread so the exit code is returned. State the budget in the note, and make the `guard-selftest` timing check compare against it. As written, "a timing check" has no threshold.

**M2. G: the allow path looks up the workflow on every call.** "The workflow id is derived by the script: the one workflow with an open stage in `sdlc-docs/state/workflows/*/state.json`". For allow lines this means reading and parsing every `state.json` on the hot path of every tool call. It contradicts "never read on the hot path". The note also never says where `guard-allow.log` lives (the workflow folder, or the repo level). If it is per workflow, the lookup is needed. Resolve: write allow lines to one repo-level file (`sdlc-docs/state/guard-allow.log`) with no lookup, and have the fold attribute lines to stages by timestamp against the `started` and `completed` times already in `state.json`. This also fixes the wrong attribution of the approval wait (after `stage-done`, before `approve`).

**M3. G: the fold and truncate lose lines. The log is unbounded. Tests write into the real trace.**
- "at stage done the script folds it ... and truncates it": a hook can append between the read and the truncate, and that line is lost. Guard-shell and guard-protected plus guard-adr run concurrently on every `fs_write` (two hooks, same matcher), so concurrent appends are routine. Resolve: rename the log to a unique name first, then fold that file and delete it.
- If no stage is ever completed (no open workflow, a long stage), the file grows by one line per tool call with no cap. Resolve: fold also at `stage-start`, or cap at N bytes and count the overflow.
- `guard_selftest._call` (`guard_selftest.py:36-39`) runs the real `pipeline.py` as a subprocess, and `test_guard_*.py` do the same. Without an off switch (an environment variable, or a path override), they will write allow lines and trace events into the real workflow. The "Tests" list has no such switch.

**M4. F5-6 fix leaves holes and breaks existing tests without saying so.**
- Group C item 4: "add it at the next `stage-start` and at `cutover`". `cutover` is a stage of `migration.yaml`, not a command (`state.py` has no `cutover` command). So "at cutover" is either the `stage-start` of that stage (already covered) or it means nothing. Feature, bug, tech-debt and discovery have no cutover. Their last stage never gets a warning, and the last stage of migration (`cutover`) also never does. Resolve: warn also when the workflow turns `done` (`state.py:692`) and in `state check`.
- "any earlier `done` stage with no block": a workflow with one forgotten stage would repeat the warning at every later `stage-start`, and any workflow created before metrics were required warns forever. Resolve: look at the immediately preceding stage only, or warn once per stage.
- `skipped` stages are not `done`, so they are excluded; say so.
- Existing tests assert the old behaviour: `test_state.py:805-807` (approve prints the warning, the gate order text) and `:822` (`_metrics_warning(..., "approve", ...)` returns text). The note lists "metrics warning moved" but not that these assertions must be inverted, and that `_metrics_warning`'s `cmd` contract changes (`:823-827` still hold for `stage-done`). The text still says "(gate order: audit, card, card-review, approve, metrics)", while FINDINGS-5 F5-6 reports the order as "approve, audit, metrics". Pick one order.
- Works with the documented order (audit, card, card-review, approve, metrics, then next `stage-start`): yes, no warning appears in the normal case.

**M5. D item 2: `state credits <id>` is not idempotent, and the stale check has an unstated time format.**
- "appends one block": a second run appends a second block. With the append-only rule there is no way to replace it. Resolve: refuse when a "Credits (final" block already exists (exit 1, with a message), or number the blocks. Add a test either way.
- "warns when the log's `Updated` time is older than the last stage completion": the log writes `- Updated: %Y-%m-%d %H:%M:%S UTC` (`usage_log.py:198`), `state.json` times are `%Y-%m-%dT%H:%M:%SZ`. State.py has to parse both. `credits_from_usage_log` (`:1042`) only keeps the string and does not parse it. Add a malformed-time test (treat as "unknown", warn).
- The rule that `state.py` imports nothing from `pipeline_tools` holds: `credits_from_usage_log` already reads by column name and this extends it. Append-only holds if the block is appended with the same `Lock` and `_touch_checkpoint` as `metrics`. Name both in the note, and say what `state check` does with a `## Credits (final ...)` heading in `metrics.md` (it is not a stage; `_metrics_warning` matches `## <stage>` exactly, so it will not match one).

**M6. D item 1: the fixture test does not cover the case that differs.** The claim "both runs list the same 8 rows ... nothing is lost" holds for `discovery-002`. The hook-mode floor (`_range_start`, `:134-144`) skips sessions older than the start of the open workflow. The table covers all workflows (`windows`). So for an earlier workflow (`discovery-001`) with turns in an older session, hook mode and by-hand give different credits, and the hook rewrites the whole log each turn. The proposed fixture ("two sessions in range and one old session outside any window") does not include a session that has turns in an earlier workflow's window but is older than the open workflow. Add it, and state that finished workflows' rows in the hook-written log can be lower than by hand. This also bears on F4-11 (the unexplained 115.2 against 81.64). Also, when the hook cap is hit (`:168`), `others_read` is 0 and the "files opened" figure reads 0 although nothing was opened; say what the render shows.

**M7. A items 1 and 3: unspecified behaviour that decides whether the feature works.**
- `count` regex "applied to the full output". Maven prints a `Tests run:` line per class and per module, then a total. Say which match is used (last, or sum across matches), and that named groups missing from the match give no `counts` instead of zeros. Add a multi-module fixture, not only "a fake totals line".
- `validation_commands` is read from the committed `project.yaml` through `miniyaml.loads` (`:722-728`), a custom parser. A regex with `\d`, `|`, `:` or `(?P<...>)` may not parse as a plain scalar. Add a test with a real Maven pattern, and say how it is quoted.
- `--out <path>`: no path rule. `discovery.py:742-744` validates `cwd` with `safe_path`, but the note adds none for `--out`. Restrict it to a relative path under `sdlc-docs/` (the clean-tree check at `:731-732` ignores `sdlc-docs/`, which is why it works), reject `..`, absolute paths and existing files outside that folder. Add a test.

**M8. F4-5: the test promises more than the plan delivers.** The plan: "rewrite a file only when its rows changed, and write it with the ending it already has". The test: "keeps each file's line ending and blank lines". `facts.jsonl` is rebuilt from rows (`_write_facts :152-155`) and is rewritten whenever any fact changes, which is what refresh is for. Blank lines (skipped at `:118`) cannot survive that. Either state that blank lines in `facts.jsonl` are lost on purpose and the test only checks line endings, or write a line-preserving update. Also the cause is not explained: the index is LF (`i/lf w/crlf` on the tracked knowledge files), the code writes LF, so a rewrite with identical rows would not show as modified. The note should say the fix may not remove the finding, and that the fixture needs `core.autocrlf=true` to reproduce.

## 4. Minor

- **m1.** Stale citations (section 1).
- **m2. B: the injection path moves, it does not go away.** The orchestrator (has `shell`) fetches pages, and the architect (has `write`) reads `evidence-input.md`. Resolve: the guide says the file is data, each fetched item carries its source URL, text is quoted verbatim, and the architect treats it as data. Option B is still better than giving `architect-agent` a web tool.
- **m3. F5-16.** `state audit --stage S` takes free text (`audit_entry` `:995`), so the check `## <stage>` can warn when the audit heading was written as "Requirements review". The orchestrator guide (`orchestrator-agent.md:86`) says `--stage S`, so it will mostly match; say that it is an exact match on the stage id and add a test with a different heading. Also reconcile the F5-16 finding with the code (section 2).
- **m4. `.gitignore` contradiction.** G says "`trace.jsonl` is ignored by git (`.gitignore` entry through `init`)". Group E says `.gitignore` entries are owner steps (F5-18, F5-19, F5-23), and `scripts/` has no code that writes `.gitignore`. Nothing in the note ships that entry. `*.log` is already ignored, so `guard-allow.log` is covered. `trace.jsonl` and `trace-unassigned.jsonl` are not. Resolve: say who adds the entry, and add it to the RUN-PLAN owner steps if it is manual.
- **m5. G: "at `cutover` a summary is copied into `metrics.md`".** Only migration has a cutover stage. Discovery, feature and bug workflows get no summary. Name the equivalent point (the last `stage-done`, or `state credits`).
- **m6. Stale lines.** "Owner answers (2026-12-14)" still says "Group D (credits) has no decision yet", and answer 4 (F4-4 option 1) is replaced by answer 7. Both are explained in round 2, but the Owner questions list still carries question 4 as option 1, and group F still describes option 1 as a medium change. Mark them superseded.
- **m7. G event content.** (a) The guard's own failure path (`guard_shell.py:381-383`: a failing guard blocks risky words, else allows) is a decision worth one line, and it is not in the event list. (b) `tool_name` is in the payload (`guard_selftest.py:43,47`), but no guard code reads it, so the tool name is new parsing; the Copilot format (`--format copilot`) may carry another field name, and `to_copilot` is not covered by the tests listed. (c) "command name only" needs a rule: take the basename of the first word, since a command can be a local path or contain a user name. `Decision.reason` strings are static (checked in `guard_shell.py:246-270`), so the rule id and reason are safe. (d) The tier for `guard-adr` has to come from the returned text (`pipeline.py:123`), because `adr_guard.guard` returns a string or None, not a `Decision`.
- **m8. Open point of group G, my answer.** A separate `guard-allow.log` is acceptable, because the log is written with a single append and never read on the hot path, but only with the changes in M2 and M3. It is a line per call in a file, which is the opposite of the owner's "counted, not listed" (answer 8) only in storage, not in the trace. Say that in the note so the owner can confirm. If M1 to M3 cannot be settled, drop the count (the note already offers that).
- **m9. D item 2: turns after the last stage completion are not counted.** `usage_log.py:223-224`: turns after the last completion go to `outside stages`. The "final" block for the last stage (approval, commit work) will still be lower than by hand. Say so in the block text, or add one `outside stages` row.

## 5. Requirements and tests not covered

- Owner answer 8 (allow counted, not listed): covered in form, see m8.
- Owner answer 2 and F5-1 (stage must not dirty a tracked file): `--out` covers it only if the guides use it and `RESULTS` is not written; the test list has no check that the default path is not touched when `--out` is given.
- Missing tests: `run-commands` with a multi-module Maven output (M7); `--out` path rejection (M7); `state credits` run twice, with a bad `Updated` time, and with no `usage-log.md` (M5); F5-6 on the last stage and on a skipped stage (M4); G concurrency (two processes appending), fold during an append, selftest isolation (M3); hang or slow write at the guard with the decision still emitted (M1); `guard-adr` (tier from text) and the Copilot format (m7); hook versus by-hand with an earlier workflow (M6); F5-16 with a differently named audit heading (m3).
- Adding `workflows/history/migration-0.3.1.yaml` follows the existing convention: the current version is also kept in history (`feature-0.5.0.yaml`, `migration-0.3.0.yaml`). The "Checks" line covers it (`workflows --check`).

## 6. Counts

Blocker 0, Major 8 (M1 to M8), Minor 9 (m1 to m9). **READY_AFTER_FIXES**: fix M1 to M8 in the note before the build starts. M1 to M3 gate group G; per the note's own Risks section, G items 1 and 2 are dropped if they cannot be met.
