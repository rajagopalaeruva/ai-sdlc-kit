# Discovery refresh: design note (F8-7, F8-3)

Status: DRAFT for the owner's decision. No code written. Written after reading `discovery.py` `impact` (lines 686 to 730 of the ServiceForge `main` file at `584c001`).

## Problem

Run 8 (`discovery-003`, a refresh from baseline v2) cost 146.76 credits. The full run `discovery-002` cost 98.77. The refresh saved nothing.

What the numbers say, and what they do not:

- Run 8 wrote 113 new facts (337 total minus 224 live at v2) and superseded 112 of the 224 old ones. The full run wrote 224. So the refresh wrote about half as many facts and cost 49 percent more.
- So fact count is not the cost driver. I cannot say what is. The usage-log stage table for run 8 is unreliable (F8-8: repository-discovery shows 0.20 credits for 1 turn), and no per-stage split exists. Any saving claimed below is therefore a hypothesis, not a measurement.
- The maker was a refresh with no information about what changed (F8-3). A maker that has to find out by itself what changed reads the repository again, which is the cost a refresh is supposed to avoid.

## What `impact` does today (read, not guessed)

`impact(root, since, to, threshold)`:

1. `git diff --name-status -M since..to`, limited to the discovery scope. Renames become D (old path) plus A (new path).
2. For every live fact (not superseded, with a `source.path` other than `.`), count it as `cited`. A fact is stale when any changed path lies under its `source.path` and the change is M or D, or the cited path is a folder (any change).
3. `stale_ratio = stale / cited`. Advice is "full rediscovery" if any path matches `FULL_PATTERNS` or the ratio is at least 0.30, else "selective rediscovery".
4. It also returns docs to update, unseen additions, and memory records whose `source_path` changed.

Step 2 never looks at the fact's own `source.commit`. Every fact has one (`SOURCE_REQUIRED` includes `commit`, and `check` verifies the path and symbol at that commit). A fact the maker wrote at HEAD of the new run still counts as stale because its file is in the changed range.

## F8-7: `impact` counts fresh facts as stale

Observed: 96 stale of ~190 cited, ratio 0.508 at first; after the fix the ratio stayed 0.505 (95 stale). 61 of the 96 were old facts. The rest were the maker's new facts. The advice stays "full rediscovery", so the number cannot show that a refresh worked.

### Proposed change

Judge each fact against the range that happened after it was written, not the whole `since..to` range.

- For a fact with `source.commit` C: if C is `to` or a descendant of `to`, it cannot be stale. If C is inside `since..to`, only changes in `C..to` count. If C is at or before `since`, use `since..to` as today.
- This is slightly stronger than "skip facts whose commit is at or after the changed range". The simple form (skip when C is at or after `to`) fixes the case seen in run 8, where the maker cites HEAD. The `C..to` form also handles a fact written mid-range. Cost of the stronger form: one extra `git diff --name-status C..to` per distinct commit among the facts (a handful in practice; cache by commit).
- Output gains a field `fresh_skipped` (count) so the report shows why the ratio fell. Existing keys stay unchanged.
- Failure mode: a fact whose `source.commit` is not in the repository (a shallow clone, a pruned branch). Then treat it as the old rule (compare against `since..to`) and count it under `unresolved_commit`, not silently.

### Files touched

- `ai-sdlc/scripts/aisdlc_lib/discovery.py` (`impact`, a small helper for the per-commit diff).
- `ai-sdlc/scripts/aisdlc.py` only if the printed report gets the new count (one line).
- Guides and `discovery.yaml`: none.

### Tests (in `test_s4b.py`, next to the existing impact tests at lines 390 to 447)

1. Fact at `to` citing a changed file: not stale, `fresh_skipped` 1.
2. Fact written mid-range, file changed after it: stale. File changed before it: not stale.
3. Fact at or before `since`: same result as today (regression of the existing tests).
4. Commit id not in the repository: old rule, counted as unresolved.
5. Ratio on a ledger mixing old and fresh facts is lower than before and advice flips when expected.

### Cost of building

About one working session: roughly 40 lines of code, 5 tests, targeted class, full suite once (about 280 s), commit and tag. No credits spent on a run.

### What it saves on a refresh

Almost nothing in credits by itself. It is a measurement fix: the ratio and the advice become trustworthy, and the orchestrator can use them to pick selective over full rediscovery (F8-3 depends on this).

## F8-3: the maker got no impact list and carried facts by id range

Observed: the maker had no git output and no impact list. It carried "about 141" facts forward by id range. The reviewer found three carried facts wrong: F-0072 and F-0073 (Major, RV-1), and F-0204 (Human Approved, says 13 test files, there are 35). The stage guide `repository-discovery.md` mentions refresh only for how verdicts of replaced facts are archived; it says nothing about `impact`, the changed-file list, or how to choose what to carry.

### Proposed change

Two parts.

1. Hand-off before the stage. Before `repository-discovery` on a refresh, the orchestrator runs `discovery impact --since <baseline commit>` and `git diff --name-status` for the same range, and gives both to the maker in the prompt (or a file the maker reads first). The maker's stage guide says: use only this list to decide what to touch.
2. Carry by file, not by id. A live fact is carried unchanged when its `source.path` has no changed path under it (the same test `impact` uses, with F8-7's fresh-fact rule). A fact whose file changed is re-read and either confirmed with a new commit, restated, or superseded. The guide forbids carrying by id range.

### Option 1: guide text and run-plan step only (no new command)

- Guide `repository-discovery.md` gets a "Refresh" section: inputs (impact output, changed-file list), the carry rule by file, and "do not carry by id range".
- `discovery.yaml` gets the refresh inputs listed on the stage (I have not yet read the yaml's schema, 142 lines; I would check the `inputs` field and `stages --check` before editing).
- RUN-PLAN-TEMPLATE gets a refresh step: the orchestrator runs the two commands and pastes the output.
- Depends on the person or orchestrator doing it every time. Nothing enforces it.

### Option 2: guide text plus one new command that produces the hand-off

- Everything in Option 1, plus `discovery impact --brief` (or `--write <file>` under `sdlc-docs/`) that prints or writes one file: the changed files, the stale facts grouped by file (id, status, one-line claim), and a "carry list" of live facts with no changed file under their path. The orchestrator hands this file to the maker. The file is the same format every time, so the run plan does not depend on what someone pasted.
- Not proposed: a guard that rejects a ledger where a stale fact was left untouched. `check` cannot tell "re-read and still correct" from "carried by mistake" without a new commit field on the fact, and the reviewer already catches it. Revisit only if carry errors recur.

### Files touched

- Option 1: `ai-sdlc/stages/discovery/repository-discovery.md` (CRLF), `ai-sdlc/workflows/discovery.yaml` (CRLF), `ai-sdlc/skills/discovery-skill/*` if it describes the refresh, the kit `RUN-PLAN-TEMPLATE.md`. Then `aisdlc.py init` and `stages --check`.
- Option 2 adds: `discovery.py` (new function reusing the `impact` result), `aisdlc.py` (flag and printing), tests.

### Tests

- Option 1: `stages --check`, `init --check`, and the existing guide/yaml tests. No behavior test exists for prose; the proof is run 9 or a later refresh.
- Option 2: `--brief` output on a small fixture repo (grouping by file, carry list excludes stale facts, superseded facts excluded, empty change range), plus the F8-7 tests.

### Cost of building

- Option 1: about half a session. Option 2 (with F8-7): about two sessions in total. No credits for the build.

### What it saves on a refresh

Unmeasured. The mechanism: the maker stops re-reading the repository to find what changed and stops guessing what to carry. Run 8 had 105 changed files and 61 old stale facts, so the maker legitimately had work. I cannot say the credits would fall below 98.77. What it does buy is fewer wrong carried facts (three Major or Approved errors in run 8). Verifying a saving needs another refresh run; run 8 is the only baseline.

## Options and recommendation

| | A | B |
|---|---|---|
| F8-7 (`impact` skips fresh facts) | yes | yes |
| F8-3 guide, `discovery.yaml`, run-plan step | yes | yes |
| `impact --brief` hand-off file | no | yes |
| Build effort | ~1.5 sessions | ~2 sessions |
| Credits for the build | 0 | 0 |
| Enforcement | by the run plan only | by a generated file, same every time |
| Proven saving | none until a refresh run | none until a refresh run |

Recommendation: B. F8-7 must be built either way, because F8-3's carry rule uses the same stale test. The extra half session for `--brief` removes the manual paste step that failed in run 8, and the carry list by file is easier to review than prose. If you want the smallest change, A is safe and `--brief` can be added later without changing anything else.

Open questions for the owner:

1. A or B.
2. Is a refresh run (to measure the saving) wanted after the build? It would cost credits; I would write a run plan and ask first.
3. Per-stage credits for run 8 are not available. If the product session's usage log has a turn-level split, it would tell us where the 146.76 went before we build anything.
