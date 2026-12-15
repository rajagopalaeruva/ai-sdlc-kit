# Progressive disclosure for memory injection (design note, 2026-12-14)

Status: built as opt-in in ServiceForge `framework/loop1-flow1` (uncommitted); owner approved the design and the build. Default injection is still the full format.

## Why

B1 asks for just-in-time loading with a token ceiling. The injected block holds at most 500 estimated tokens (characters / 4), and the lowest-importance records may only use 400. In the full format each line carries the whole summary plus source path, status and date, so 3 to 4 records fit. On the golden set, ranked-in records were skipped for budget (for example `adr-004`, `migration-002-003`).

## Design

- `query --brief`: one line per record, `- [id] <first sentence, at most 160 characters>`, plus ` (superseded)` or ` (proposed)` when the record is not current. The header adds `brief; detail: cli.mjs show --id <id>`, so the agent knows how to ask for more.
- `show --id <id> [--namespace ns]`: prints one record in full (type, feature, status, date, importance, source file, summary). Reads the extracted store.
- Ranking and filters are unchanged. Only the rendering and the budget fill differ. The full format stays the default (`disclosure: "full"` in `core.mjs`), so existing callers and tests did not change.
- CLI only. The architect search tool (F1-2) is a later option, built only if injection misses records.

## Measured (golden set, tune queries only, mean recall; hold-out not scored)

| Store | Full | Brief |
|---|---|---|
| JSON | 0.528 | 0.778 |
| Qdrant (`memory_golden`, same 145 records) | 0.583 | 0.917 |

A candidate limit of 20 did not help (JSON 0.528 alone, 0.695 with brief) and is not adopted. In brief mode the block is 6 to 9 records that are neither must-have nor optional (informational "other" count), so precision is low; the with/without experiment should watch it.

## Open items

1. Make brief the default injection format: decide after the experiment plan. Hold-out queries are scored once, after tuning is finished.
2. No stage-start injection hook exists (`design-check` I2 fails). Without a hook the agent has to remember to query (and to pass `--extracted` and `--as-of`, F4-13). The "memory on" arm of the experiment needs a deterministic injection.
3. `show` calls are not logged, so the retrieval log cannot tell whether the agent fetched detail. Add a log line (fetch id, caller) if the experiment needs it.
4. The first sentence can hide the key fact in records whose first sentence is a label (audit lines start with "stage: ..."). Check on the held-out migration query (G10) before making brief the default.
5. Remaining misses (JSON brief): `rule-booking-conflicts` (G1), `adr-001` (G2, found by Qdrant), `migration-003-004` (G9). Extractor keywords (lever C) were skipped by the owner.

## How to try

```
node ai-sdlc/tools/memory_pipeline/src/cli.mjs query --text "<task>" --extracted --as-of YYYY-MM-DD --brief
node ai-sdlc/tools/memory_pipeline/src/cli.mjs show --id <id>
node ai-sdlc/tools/memory_pipeline/src/cli.mjs golden --split tune --brief
node ai-sdlc/tools/memory_pipeline/demo/roundtrip.mjs
```
