# Flow 2 fix loop, round 2: design note (DRAFT 1)
Written by: framework session, 2026-12-14. For the owner to approve before any code. Paths are under `ServiceForge/ai-sdlc/` unless they start with `sdlc-docs/`. Owner decision (2026-12-14): `audit.md` memory records hold the stage, the timestamp and the `AI Response` text only. The `User Input` text is never read into a record.

## What exists (checked)
- `tools/memory_pipeline/src/extract.mjs:289`: `const KINDS = { "decision-log": fromDecisionLog, "adr-index": fromAdrIndex, rule: fromRule, "bug-dir": fromBugDir }`. `extractAll` (`:292`) calls `KINDS[src.kind]` and throws `unknown source kind` for anything else. Each reader returns `{ out, skipped }`. `bug-dir` is the model: one `dir` entry covers every `<dir>/bug-N/bug.md`.
- `sdlc-docs/memory/config/extract-sources.json` (path from `src/config.mjs:27`): seven sources, no audit source.
- Entry format written by `scripts/aisdlc_lib/state.py:993` `audit_entry`: `## <stage>`, `**Timestamp**: <ISO>`, `**User Input**: ...`, `**AI Response**: ...`, `**Context**: ...`, `---`. A one-line value is `"text"`; a multi-line value is a `> ` quote block (`state.py:987`, so no value line can start with `## ` or be `---`). The stage is collapsed to one line. Real files: `sdlc-docs/state/workflows/{bug-001..004,feature-001..003}/audit.md` (feature-003 has 58 entries). Hand-written older entries may lack `Context`.
- Filter `src/retain.mjs` (`evaluate`): summary 25 to 600 characters, noise, secret, e-mail, hedge words, duplicate summary and a source check (the file exists and the `#anchor` equals the slug of a heading in it, `record.mjs` `checkSource`). The record schema (`record.mjs:4`) has four `type_tag` values; no new one is needed.

## Design
New reader `fromAuditLog(src, ctx)` and `KINDS["audit-log"]`. Config entry: `{ "kind": "audit-log", "dir": "sdlc-docs/state/workflows", "defaultDate": "2026-12-10", "dateNote": "..." }`. It reads `<dir>/<workflow-id>/audit.md` for every workflow folder (a folder without `audit.md` is silently not a source; no skip line, since most older workflows have none). New workflows are picked up with no config change.

Parsing, one entry at a time:
1. An entry starts at a `## ` line whose next line starts with `**Timestamp**:`. Other `## ` lines (none expected) are ignored.
2. Timestamp: the first 10 characters must be a real date (`tsOf`); otherwise the entry is skipped with reason `no valid timestamp`.
3. Response: the text after `**AI Response**:` up to the line that starts with `**Context**:` or `---` (a `> ` block loses its `> ` prefixes; surrounding quotes are removed). The `User Input` lines are skipped by position and never stored, hashed or logged.
4. `stripMd`, then `shorten` to 550 characters minus the stage prefix. Summary: `<stage>: <response>`. A response under 25 characters, or one that cannot be cut at a sentence boundary, is skipped with a reason (`response too short`, `response does not fit`).

Record fields:
| Field | Value |
|---|---|
| `id` | `mem-x-audit-<workflow-id>-<nnn>`, `nnn` = entry number in the file, 3 digits. The file is append-only, so numbers do not move. A workflow id longer than the 100-character id limit is skipped. |
| `type_tag` / `status` / `importance` | `episode` / `current` / `1` (a log line ranks below decisions, rules and bugs) |
| `feature` | the number for `feature-NNN`; `"all"` for `bug-`, `discovery-`, `tech-debt-` and other workflows |
| `source_task` | the workflow id |
| `source_path` | `<dir>/<workflow-id>/audit.md#<slug of the stage>`; no anchor when the slug is empty |
| `timestamp` | the date part of the entry timestamp |
| `keywords` | `terms` of the stage and the workflow id |
| `source_hash` | `hash(configKey + workflow id + number + stage + timestamp + response)`; a change in `User Input` or `Context` does not change the record |
| `origin` / `supersedes` / `namespace` | as `base(ctx, src)` |

Source anchor: `checkSource` needs the slug to equal a heading slug in the file. The slug is made from the same stage text that is written as the heading, so it matches.

Not changed: `EXTRACTOR_VERSION` stays 4 (the existing kinds extract exactly as before; the new records are new). `record.mjs`, `retain.mjs`, the stores and the CLI are not touched. The file header comment of `extract.mjs` ("four ... kinds") becomes five.

## Risks, named
- The `AI Response` text can repeat what the human said. The decision removes the raw words, not every paraphrase. The retain filter still discards secret-like text, e-mail addresses, hedged text and exact duplicates; each discard is reported by `sync` as today. The orchestrator guide already says not to write credentials or personal data into the audit.
- Volume: every usable entry becomes a record (64 timestamps across the seven real files today). Many entries are routine ("Gate presented"). Importance 1 keeps them below the other records in a query. If retrieval gets noisy, the next step is a stage allow-list in the config entry; not built now.
- Two entries with the same response text in different stages differ by the stage prefix, so they are not duplicates; identical stage and response are, and the second is reported as discarded.

## Tests (`test/audit.test.mjs`, new, in the style of `bugs.test.mjs` with temporary repo roots)
1. One entry in a temp `audit.md` gives one record with the fields above (`feature` 3 for `feature-003`, `"all"` for `bug-001`).
2. The `User Input` text, in both one-line and block form, appears in no record field (summary, keywords, hash input checked by changing only `User Input` and expecting an equal `source_hash`).
3. A response written as a `> ` block is joined; a `**AI Response**:` line inside the `User Input` block is not taken (it carries the `> ` prefix).
4. Skips with a reason: invalid timestamp, response under 25 characters.
5. Determinism, and ids unchanged after an appended entry.
6. A real-repo check: `extractAll` on the real config yields audit records whose `source_path` files exist and which pass `ingest`, except those the filter discards for its stated reasons (listed, not hidden).
7. An existing test, `extract.test.mjs:98` ("every candidate passes ... `assert.deepEqual(res.discarded, [])`"), runs on the real config and would now see audit entries. It is changed to apply the check to the candidates of the other kinds and to leave audit records to test 6. No other existing test changes.
8. `unknown source kind` still throws.

## Docs
- `extract-sources.json` `_about`: one sentence for `audit-log`.
- `stages/common/state-and-audit.md` (audit section, after "Do not write credentials..."): one sentence that the memory extractor reads the stage, timestamp and `AI Response` of each entry and never the `User Input`.

## Order and checks
1. Reader, config entry, `audit.test.mjs`, targeted `node --test test/audit.test.mjs test/extract.test.mjs test/bugs.test.mjs`. 2. Docs lines. 3. One independent review (sub-agent, short brief). 4. One full suite (`python -m unittest discover -s ai-sdlc/scripts/tests`; `node --test test/` in `ai-sdlc/tools/memory_pipeline`; 7 node failures from Wave 6 repo data are known). 5. Owner commits by name. 6. Tag `fw-run6`: owner says who creates it; owner publishes.
Run plan wording to fix in step 6: `RUN-PLAN-4.md` event 8 says the record's `source_path` ends in `discovery-002/audit.md`; with the anchor it contains that path before the `#`.
