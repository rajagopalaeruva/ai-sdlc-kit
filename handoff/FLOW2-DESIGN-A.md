# Flow 2 fix loop, round 1: design note (DRAFT 1)
Written by: framework session, 2026-12-14. For the owner to approve before any code. Evidence for each item is in `RUN-PLAN-4.md` "Premise check". Paths are under `ServiceForge/ai-sdlc/`.

## F4-1: `discovery impact` without `--to`
Cause: `scripts/aisdlc.py:814` creates `--since`, `--to`, `--by`, `--note`, `--at` in one loop with default None; `:695` passes `args.to` (None) to `dc.impact(root, since, to="HEAD", ...)`, so the default never applies and `discovery.py:619` raises `TypeError`.
Change: `:695` passes `args.to or "HEAD"`. Test in `tests/test_s4b.py` (it holds the impact tests at `:214`, `:235`): `impact --since <c>` without `--to` exits 0 and equals `--to HEAD`.

## F4-2: `scan --refresh` keeps the ids of unchanged scan facts (owner option (a))
Today (`discovery.py:583-614`): `--refresh` deletes every scan fact, refuses when any is named in `derived_from` (`:595`), then writes all new facts with new ids.
Design:
- Match each new scan fact to an old scan fact by its key: `source.path` when present, else the claim up to the first space (the unreadable `package.json` fact has no source). Scan paths are unique per fact (repository root `.`, one per top folder, one per build file).
- Compare the claim text (the repository-level fact `.` includes the commit and the file count, so it changes on every commit; that is expected).
  - Same claim: keep the old record untouched (id, source commit, verdicts, approvals). Its source commit stays the older one: the claim is still true.
  - Different claim: keep the id, replace claim, source, evidence and timestamp, status back to `Discovered`. Verdicts and approvals about that id are written to `history/scan-<stamp>.jsonl` and removed from the live files (the existing archive path). Any fact whose `derived_from` names a changed id is listed as "review".
  - No old match: new id.
  - Old fact with no new match (file or folder gone): archived and removed as today. If another fact has it in `derived_from`, refuse as today (`restate those first`), because the claim has no replacement.
- `scan_into_ledger(root, refresh, at, report=None)`: the return value `(n, old)` stays; an optional dict `report` is filled with `kept`, `changed`, `added`, `removed`, `review` (id lists). `aisdlc.py` prints one line per non-empty list: `scan: kept 3, changed 1 (F-0005), added 0, removed 0; review derived facts: F-0050, F-0051`.
- The first scan (no old facts) and the "ledger already has scan facts, use --refresh" error are unchanged.
Tests (`tests/test_s4b.py` or a new `test_flow2.py`): unchanged tree keeps all ids and writes no history; one changed build file changes one fact, keeps its id, archives its verdict, lists a derived fact for review; a deleted folder with a derived fact refuses; a new top folder gets a new id; the F-0008 to F-0010 case on a copy of the real ledger shape (3 held facts, refresh now exits 0).
Not in scope: per-file scanning of facts the scan does not produce (the documents and `derived` facts stay the makers' job; `impact` lists them).

## F4-3: verdict file name
`agents/validator-agent.md:48` says `<yyyy-mm-dd>-<n>.jsonl`. `discovery-001` wrote `discovery-001-<n>.jsonl`, and `discovery.py` reads every `verdicts/*.jsonl`, so both work. Change the text to `<workflow-id>-<n>.jsonl` (for example `discovery-002-1.jsonl`). One line plus `init` to refresh the installed `.claude` copy.

## Orchestrator guide paragraph
`agents/orchestrator-agent.md`, section "Discovery workflow" (lines 89 to 93): add one bullet: for a discovery workflow the generic Audit and metrics rule (line 86) applies to all nine stages: `state audit` at each gate and each `discovery approve`, `state metrics <id> --stage S` after each stage, gate order as in `stages/common/approval-gates.md`. Regenerate the `.claude` copy with `init`.

## Retrieval logging
- `src/cli.mjs` `query` (after `retrieve`, line 82) appends one JSON line to `sdlc-docs/memory/retrieval.log` (path `path.join(STATE_DIR, "retrieval.log")`, constant `RETRIEVAL_LOG_FILE` in `src/config.mjs` next to `SYNC_LOG_FILE`, so `MEMORY_STATE_DIR` redirects it in tests). Fields: `at` (UTC ISO), `caller` (env `MEMORY_CALLER` or `cli`), `namespace`, `features`, `ids` (the `items` ids), `skipped` (ids), `rejected` (count), `tokens`, `budget`. No query text and no record text.
- Write failure never fails the query (try/catch, one stderr line). Append, one line per call, LF.
- Add `retrieval.log` to `sdlc-docs/memory/.gitignore`.
- Tests in `test/cli.test.mjs` (pattern of the existing cli tests): a query writes one line with the listed fields and without the query text; a read-only log folder does not change the exit code.
- Run plan: the query option is `--text "<task text>"`, not a bare argument; event 7 in `RUN-PLAN-4.md` is corrected in the same step.

## Order and checks
1. F4-1, F4-3, guide paragraph (small). 2. F4-2 with tests. 3. Retrieval logging with tests. Targeted tests after each, then one independent review of the round, one full suite (`python -m unittest discover -s ai-sdlc/scripts/tests`, plus the node tests in `ai-sdlc/tools/memory_pipeline` if the suite does not call them; checked when we get there), owner commits by name. Round 2 (`audit-log` memory kind) has its own note after round 1. Tag `fw-run6` only after round 2.
