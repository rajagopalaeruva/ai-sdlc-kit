# Run plan N: <flow>, <project or scenario> (DRAFT)

Template made 2026-12-14 from RUN-PLAN-1 to 5 (step 4 of the final pass). Copy it, fill every `<...>`, delete the lines that do not apply. Plans 1 to 5 are history and are not rewritten. Sections marked (owner) are done by the owner, not by an agent.

## What this run is
One paragraph: the flow, the scenario, what the run must prove, and which earlier plan it reuses (give a rename table if sections are reused, as in plans 3 to 5).

## Premise check
Checked against the code on <date>, ServiceForge `<branch>` at `<commit>`, tag `<fw-runN>`. List each claim of the scenario that was verified (file, symbol, count) and each one that was not.

## Inputs
Task text, spec or evidence files, base commit or tag, ports (never 8080), memory sources.

## Session start checks
`pipeline.py guard-selftest`; `aisdlc.py state check <workflow>` (`pipeline.py state check` is not a command); `aisdlc.py init --check` (INIT OK); `git status` (only the untracked files the plan names); the framework tag exists.

Memory store (F7-1, a memory-on run only): the store file `sdlc-docs/memory/memory_store.json` is git-ignored, so a new worktree does not have it. Before the session starts, copy it from the main checkout (or run `cli.mjs sync` from a tree that has the sources, see `stages/migration/cutover.md` step 6). The session start then reports the record count (the length of `records` in the file: `python -c "import json;print(len(json.load(open('sdlc-docs/memory/memory_store.json'))['records']))"`) and one `pipeline.py memory-brief --feature <N> --role Architect` call that must print a non-empty block. Count 0, file missing, or an empty block: stop and tell the owner before any stage starts; the owner decides memory off or fix the store. A run that is memory-off says so in "Inputs".

Refresh run (discovery from an earlier baseline, F8-3): before `repository-discovery` the orchestrator runs `discovery impact --since <baseline commit> --brief --out sdlc-docs/refresh-brief.md`, reads the header line (stale facts, carry count, fresh skipped), and gives the file to the maker. The run records the stale and carry counts. The maker carries facts by the carry list, never by id range. Credits are read per stage with `usage-log` run by hand at the end of each stage, not only at the end of the run (F8-8). Pass `--session <id>` of the session that runs the stage: the default `latest` reads the newest session of the folder, which may be another one (F9-1). The header total is the sum of finished turns; the table's Total row adds up to it, so the stage rows can be taken as they are (a turn that spans two stages is still counted whole in one).

## Owner steps before the run (owner)
1. Publish: strict scan of the outgoing range, `git push --dry-run`, the real push, `git ls-remote`. Record the result under "Owner decisions".
2. Kit files (this plan, state files) committed by the owner.
3. Product config, only when the run changes folders, build commands or test folders (migration, new test tool). Do all of it in one owner commit, by file name:
   - `project.yaml`: `validation_commands` (no `-q` on a test run, or a `count` pattern; `cwd` folders must exist), `discovery_roots`, `discovery_exclude`, `tester_write_paths`.
   - `.gitignore`: an entry for every new folder that holds installed packages, build output or test output (F5-18).
   - After a `tester_write_paths` edit: `python ai-sdlc/scripts/aisdlc.py init`, then `init --check` must print INIT OK, and commit the regenerated `.kiro/agents/tester-agent.json` as a second commit (F5-19).
   - Then `python ai-sdlc/scripts/aisdlc.py migration check-config`: no error (F5-23), and warnings read and either fixed or noted (F5-9, F5-18).
4. Repeat step 3 before the `validation` and `commit` stages of a migration (the old frontend or build folder is gone by then, F5-23), together with the folder move and `AGENTS.md`.

## Git steps (owner)
Per block: branch, push and tag commands. The framework session never pushes or tags.

Expected `git status` at the pull-request stage (F11-22): name the tracked files that may be modified (`state.json`, `state.md`, `audit.md`, `metrics.md` of the workflow) and the untracked run files (findings, run plan, product state, logs). The guide `delivery/pull-request.md` allows exactly these; anything else stops the stage.

## Stages and gates
Copy from the workflow file (`<flow>.yaml` `<version>`): stage, maker, checker, approval. Note the date it was checked.

## Events and checks
One numbered line per event or fix check. The run records "worked", "failed" or "not exercised", with evidence.

## Forced events
Events the owner plants (a rejection, a spec change, a stop) and what must happen.

## Pass criteria
Measurable lines only (counts, exit codes, files that exist).

## Stop rules
When the run stops and asks: a refused write, a failing guard, port 8080, a needed commit not named here. At most 3 no-wait checks per long job; no `Start-Sleep`.

Checkpoints (F10-6): read the session meter (the `Not in a finished turn yet` line of `pipeline.py usage-log --session <id>`) before each sub-agent call and at the start of each stage. Stop before the call if the running total plus the estimated cost of the call would pass the next checkpoint. A reading after `stage-done` is too late: one stage can span a checkpoint.

Cost estimates (F11-16, F11-20): estimate each sub-agent call as the largest earlier call of the same kind in the run times 1.5 (the first call of a kind: ask the owner), and write a narrow brief for it (named files, rows and checks). Add the main-session turns: each costs 1 to 2 credits and they were 45 percent of run 11. The plan states the estimate per stage and the checkpoints; a broad brief is the main cause of an estimate that is too low (run 11 tester: 12.18 against 5 to 8, narrow repeat 1.84).

PowerShell edits (F11-18): a session that edits files in Windows PowerShell uses UTF-8 writers (`[IO.File]::WriteAllText`, not `Set-Content`) and single-quoted strings, then reads the file back.

Discovery commands (F8-12): run `discovery baseline`, `discovery status` and `state approve` detached with stdin redirected. A foreground exit -1 is checked in the files (`discovery-version.json`, `history/<n>/facts.jsonl`, the stage status in the state file) before it is reported as a failure.

## What to record
Findings go to `FINDINGS-N.md` as they happen (id, severity P1 to P3, stage, evidence). Usage log and credits at the end of each block.

## Known issues the run should not report as new
List finding ids.

## Owner decisions (<date>)
Answers to open points, one line each.
