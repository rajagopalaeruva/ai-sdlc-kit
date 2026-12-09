# Wave 0 baseline (2026-12-09)

Recorded before any ServiceForge file moves. Later waves compare against this.
Environment: kiro-cli 3.10.0, Python 3.13.0 (`py`; `python` resolves in the owner's PowerShell but not in the assistant's shell), JDK 17.0.2 active and JDK 21.0.2 installed in `~/.jdks`, `JAVA_HOME` unset, Maven 3.10.0 on JDK 17. ServiceForge branch `main`, last commit `3fe2b5e`.

## 1. Layer manifest

Produced by `scripts/layer_manifest.py` (read-only; lists tracked files plus untracked files that are not ignored). Full list: `layer-manifest.csv`. Rerun: `py scripts/layer_manifest.py ../ServiceForge --csv baseline/layer-manifest.csv`.

| Layer | Files |
|---|---|
| framework | 139 |
| generated | 21 |
| product | 77 |
| mixed | 10 |
| unclassified | 0 |
| total | 247 |

(Updated after the independent re-check: 247 files because ADR-013 was added; the memory tool's `data/` folder counts as generated project data, `config.mjs` is mixed, and the rule set gained a target-layout mode, `--layout v2`, with a cross-layer check.)

Wave 0 acceptance (zero unclassified files): met. The ten `mixed` files each need a decision or a split. Besides the nine below, `tools/memory_pipeline/src/config.mjs` is mixed: it is tool code but hard-codes the ServiceForge namespace, the replay constants and the `pipeline/memory` path (review item DR-18).

| File | Decision needed |
|---|---|
| `pipeline/decisions/adr/_index.md` | Split into a framework index and a product index (review item DR-8) |
| `AGENTS.md`, `CLAUDE.md` | Split into a framework section and a project section |
| `.pushscan-allow` | Framework mechanism with project entries |
| `.claude/skills/build-code-skill/SKILL.md` | ServiceForge-specific; project knowledge or a project-local skill |
| `.claude/skills/migration-safety-skill/SKILL.md` and `scripts/find_consumers.py` | Same; the skill is also renamed to a data-model name in a later wave |
| `pipeline/memory/adr-memory-store.md` | Design evidence or store data; check |
| `pipeline/rules/security-baseline.md` | Framework default, with a project override in `knowledge/security` |

Note: `.claude/agents/*` and most skills are classed `framework`, but they carry ServiceForge wording. Wave 1 scope marks find it.

## 2. Verification commands (from `ServiceForge/`, with `py`)

| Command | Exit | Result |
|---|---|---|
| `status --feature 2` | 0 | Feature 2 parts-reservation, spec Verified, phase 7 Review and merge (complete) |
| `gate --role Developer --feature 2` | 1 | FAIL: spec status is `Verified`; Developer needs `Approved` or `Implemented`. Expected for a finished feature. |
| `plan --feature 2` | 0 | Plan coverage OK: 13 tasks, 17 Must FRs, 5 ADRs |
| `traceability --feature 2` | 1 | FAIL: no tagged test for AC-16, AC-18, AC-19, AC-20 (29 of 33 IDs have a tagged test) |
| `guard-selftest` | 0 | All checks pass |
| `python -m unittest discover -s scripts/tests` | 0 | 173 tests, OK (about 75 seconds) |

Added after the independent re-check (DR-6):

| Command | Exit | Result |
|---|---|---|
| `status --feature 1` | 0 | Spec status `Pre`; phase "None (pre-baked reference, already built)" |
| `gate --role Developer --feature 1` | 1 | FAIL: the spec is a pre-baked reference, not a build target; FAIL: no work plan `pipeline/plans/feature-1-plan.md` |
| `plan --feature 1` | 1 | FAIL: no plan `pipeline/plans/feature-1-plan.md` |
| `traceability --feature 1` | 0 | No failure |
| `npm test` in `tools/memory_pipeline` (Node v26.13.1) | 1 | 171 tests, 160 pass, 7 fail, 4 skipped |

The 7 memory-tool failures are all in the extractor tests that read the real repository (for example "finds decision-log sections, all ADR rows and both rules" expects 6 ADR rows and finds 14). The expectations are hard-coded, and the index already had 11 ADR rows at the last commit, so these failures predate ADR-012 and ADR-013. They are part of the baseline: a stage passes the memory check when the same 7 tests fail and no other test fails. Fixing them is not part of this plan, but Wave 2 (Python port) should replace the hard-coded counts.

Bug records: the Python scripts do not read `pipeline/bugs/`. Only the memory extractor (`bug-dir` source in `extract-sources.json`) and the `next_id.py` script of the bug-analysis skill do. The Bug 1 to 4 mapping is therefore tested through those two, not through `status` or `gate`.

The two exit-1 results for Feature 2 are the baseline. They also occur with the ADR-012 files and index row removed, so they predate this work. "Same before and after" means the same exit code and the same FAIL lines. Because Feature 2 is finished, the Developer gate is a poor regression probe. Wave 1 should add a stable probe (for example a fixture feature) so the gate is tested in a passing state too.

## 3. Uncommitted changes in ServiceForge (36 entries, nothing committed)

| Group | Count | Content |
|---|---|---|
| `.claude/` | 16 | Edits to 5 agent files and 11 skill files |
| Hook and wrapper files | 7 | `.kiro/hooks/*.json` (3) and `.github/hooks/guard.json` switched from `py` to `python`; 3 Copilot prompt wrappers |
| Scripts and tools | 4 | `guard_selftest.py` (accepts `python`, `python3` or `py`), `pipeline.py`, `run_summary.py`, `tools/mcp-server/README.md` |
| Pipeline | 6 | `_index.md` (ADR-012 row), `hook-probe-findings.md` (path removed), `runs/next-session-brief.md`; untracked: `ARCHITECTURE.md`, ADR-011, ADR-012 |
| Other | 3 | `.gitignore` (comment), `AGENTS.md` (launcher edits), untracked root `package-lock.json` |

Observations:

* The launcher switch (ADR-011 Wave 0 action 0.5) is already applied in the working tree and uncommitted. Hooks now run `python`, so they need `python` on the PATH of the process that runs the hook.
* ADR-011, ADR-012 and `ARCHITECTURE.md` are not yet tracked in git.
* A root `package-lock.json` is untracked and unexplained. Check whether it belongs in the repo.
* Git warns that line endings in several files will change from LF to CRLF. Check `.gitattributes` before committing, or the commit will show whole-file changes.
* The ADR guard protects accepted ADRs and the protected-file guard asks on hook and guard edits. A commit of these edits is the owner's decision.

## 4. Independent review of ADR-012

A separate agent reviewed ADR-012 in design mode and added DR-1 to DR-14 to its Design review table: 3 Blockers, 8 Major, 3 Minor. ADR-012 cannot be accepted until the Blockers are resolved.

| ID | Severity | Point |
|---|---|---|
| DR-1 | Blocker | Moving accepted ADRs 000 to 009 conflicts with D5 and ADR-000/007 immutability; stub and numbering rule undefined; `guard-adr` hook not considered |
| DR-2 | Blocker | The ADR overrides ADR-007's placing rule and ADR-000's location rule, but `supersedes` names only ADR-011 |
| DR-3 | Blocker | The layer mapping was incomplete (rules, guardrails, `AGENTS.md`, `.claude`, `.github`, `.githooks`, `.kiro`; project-specific skills). The manifest in section 1 now answers the mapping, and the ADR still needs to cite it. |
| DR-4 to DR-11 | Major | Path-reference count missing (reviewer measured 106 of 242 tracked files containing `pipeline/`, 58 of them in scripts, hooks, `.claude`, `.github` and tools; 14 memory `source_path`); the `git grep` check is not checkable as written; baseline covers only Feature 2; protected-file sequence and rollback undefined; `_index.md` split undefined; memory pointer rewrite thin; Kiro behaviour stated as fact before the spike; options table overstates Option B |
| DR-12 to DR-14 | Minor | See the table in ADR-012 |

The reviewer could not read the template's subfolders (access denied in its sandbox) and did not open the reference-design notes or ADR-011, so its coverage of those is partial.
