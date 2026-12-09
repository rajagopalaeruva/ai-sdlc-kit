# S4a plan: integrate the owner's SDLC template (draft, 2026-12-09)

Status: draft for owner review. No script written. ServiceForge untouched (`main` at `9ebcaf1`, tree clean).
Source: `codebase/templates/kiro_sdlc-templates/` (24 files, never edited). PLAN.md section 3, row 3 ("template integration (S4)").

## 1. What the template is, and where it collides with what we built

| Topic | Template | Framework today (after S3b) | Collision |
|---|---|---|---|
| Delivery | One session switches roles (`Role switch: A -> B`) | Maker in the orchestrator, checkers (Reviewer, Tester) as separate custom agents | Template wording must not weaken the checker rule: review and test are independent only in separate agents (PLAN.md risk list) |
| Loading | Every file `inclusion: manual`, pulled in with `#[[file:...]]` | Wave 1.5: manual steering and `#[[file:]]` do **not** load in the CLI | The template cannot be installed as-is for the CLI |
| State | One `sdlc-docs/sdlc-state.md`, `audit.md`, `metrics.md` | Per workflow: `state/workflows/<type>-NNN/{state.json,state.md,audit.md,metrics.md}` (ADR-015) | Template paths and shape replaced; its content rules (append-only audit, honest metrics) kept |
| Stage names | Requirements, Design, Implementation, Testing, Deployment, Maintenance | `phase`: planning, design, development, testing, review (workflow YAML) | Rename in the mapping, not in the template text |
| Gates | Exactly two choices at every stage | Script gates plus human approval only at listed points (`phases.md`) | Keep the two-choice format for human gates only |
| Artifacts | `sdlc-docs/requirements/`, `design/`, `implementation/`... | `sdlc-docs/state/workflows/<id>/` and `sdlc-docs/knowledge/` | Replaced |
| Stack facts | None | Neutral framework, project facts in `sdlc-docs/knowledge/development/` | Template is already neutral; keep it so (product-token check) |

## 2. What we take from the template (new capability, not in the framework yet)

1. Workspace detection: greenfield or brownfield, resume check before starting.
2. Workflow planning: for each conditional stage record EXECUTE or SKIP with a reason; depth levels (minimal, standard, comprehensive) that never remove safety, tests, audit or gates.
3. Conditional stages: user stories, solution design, technical design per unit, deployment, maintenance.
4. Question files instead of chat questions (`question-format`).
5. Content validation (diagrams and structured markup checked before writing).
6. Tool adapters (Jira, Git, CI, MCP optional) and code-index rules (verify freshness, fall back to search).
7. Honest metrics (`unavailable`, never estimated) and a rework cap (default 2 cycles per stage; security fixes exempt). Wave 6 later enforces the cap from `policies.yaml`; S4a only records it.
8. Definition of done with `BLOCKED` or `PARTIAL` instead of `DONE`.
9. The template's checker script idea (`validate-template.py`) becomes a framework check.

Already covered by the framework and **not** taken: single-file state, audit format (ours is `audit.md` per workflow, same append-only rule), manual-steering install.

## 3. Design

### 3.1 Where the template content lives
`ai-sdlc/stages/` (framework, neutral, scope `framework`). Plain relative paths replace every `#[[file:...]]`. No steering `inclusion: manual` front matter; these are plain guides.

```
ai-sdlc/stages/
  README.md                  # modified-copy notice, author, mapping, what changed
  common/                    # from template common/ (8 files, paths and state rules rewritten)
  planning/                  # workspace-detection, requirements-analysis, user-stories, workflow-planning
  design/                    # solution-design, technical-design
  development/               # code-generation
  testing/                   # build-and-test
  review/                    # deployment, maintenance (optional, see D3)
  examples/                  # state, audit, metrics examples rewritten to the v2 shape
```

### 3.2 How an agent reaches it
* The orchestrator agent gets `file://ai-sdlc/stages/common/*.md` in `resources` (about 15 KB, loaded at start). Stage guides are read on demand by the stage that needs them.
* Each stage in `workflows/*.yaml` gains an optional `guide:` field (path under `ai-sdlc/stages/`) and `conditional: true` plus `criteria:` for the optional stages. The agent generator and `workflows --check` validate that the guide exists.
* Nothing depends on `#[[file:]]` or manual steering, so it works in the CLI and the IDE.
* Checkers do not receive the common rules by resource (keeps their context small); their agent files stay as they are.

### 3.3 State and audit
* `state.json` schema gets (ADR-015 amendment, versioned): `project_type` (greenfield or brownfield), `depth`, `stage_selection` (list of stage id, `execute`/`skip`, reason), `units` (name, status), `rework` (per stage count and cap). `state.md` is rendered from it as today.
* `state.md` and `audit.md` rules in `common/state-and-audit.md` are rewritten for the per-workflow folder. Audit stays append-only and verbatim.
* Existing six workflows must still pass `state check` unchanged (new fields optional).

### 3.4 Workflow changes (feature, bug only; migration and discovery wait for S4b and Wave 5)
* `feature.yaml` 0.3.0: add stage `workspace-detection` (maker orchestrator, no checker, no approval) and `workflow-planning` (human approval) before `requirements` work continues; add conditional stages `user-stories`, `solution-design`, `technical-design`. Existing stage ids and order of the seven phases stay; `workflows/history/feature-0.2.0.yaml` already holds the old version.
* `bug.yaml` stays 0.2.0 apart from the `guide:` links (patch 0.2.1). Bug route is not a template flow.
* Deployment and maintenance: see D3.

### 3.5 Agents and docs touched
* `orchestrator-agent.md`: role-isolation paragraph (from the template, adapted: announce the stage and owner; checkers are separate agents), question-file rule, two-choice gate wording for human gates, resume rule, definition of done. Short; points to `stages/common/`.
* `ba-agent.md`: points to `planning/requirements-analysis.md` and `user-stories.md` instead of duplicating (only if its body already repeats that content; no behavior change otherwise).
* `docs/phases.md`, `docs/orchestration.md`, `ARCHITECTURE.md`: one new section each (stage guides, conditional stages). No rewrite.
* `steering/sdlc-core.md`: one row in "Where framework things live".

### 3.6 Checks added
* `aisdlc.py stages --check`: required guides exist, every `guide:` resolves, no `#[[file:` or `inclusion: manual` left, no old template paths (`sdlc-docs/requirements/`, `sdlc-state.md`), every relative link resolves (adapts `validate-template.py`).
* Drift test covers the generated agent files as before (orchestrator resources changed).
* Product-token check applies to `ai-sdlc/stages/` (no new exclusions).
* Tests for the new schema fields and for `stages --check`.

### 3.7 Provenance
`ai-sdlc/stages/README.md`: "Modified copy of the Kiro SDLC Lifecycle Template by Rajagopal Aeruva (DR-22), original at `templates/kiro_sdlc-templates`, changes listed." `docs/evidence/template-mapping.md`: file by file, taken or not, and why.

## 4. Decisions needed from the owner (recommendation first)

| # | Question | Recommendation |
|---|---|---|
| D1 | Install route: plain guides read by agents (3.2) or also install the template as `.kiro/steering/sdlc/` manual steering for the IDE? | Plain guides only. One copy, one behavior in CLI and IDE. Revisit if the IDE needs `#sdlc` invocation. |
| D2 | Keep the two-choice gate text for all human approvals? | Yes, for human gates only; script gates print results. |
| D3 | Deployment and maintenance stages: phase for them? The reference says release and operate are not applicable for this repo. | Copy the guides to `stages/review/` marked `status: draft`, not wired into any workflow until a project needs them. |
| D4 | Conditional-stage criteria: take the template's wording unchanged? | Yes, then tune after Demonstration 1. |
| D5 | Add `workspace-detection` and `workflow-planning` as real stages to `feature.yaml` (a version bump, existing runs unaffected)? | Yes, 0.3.0. For existing feature-001 and feature-002 the stages are recorded as `skipped (predates 0.3.0)`; no state edit, the checker tolerates a missing selection. |
| D6 | New framework ADR for the state fields and stage guides (first `KADR-001`, or an amendment of ADR-015)? | KADR-001 "Integrate the lifecycle template as stage guides", references ADR-015; drafted before the script. |
| D7 | Scope marks for `stages/` files: framework for all, `project` for none? | Framework for all. |
| D8 | Rework cap: record only in S4a (enforcement Wave 6)? | Yes. |

## 5. Stage mechanics (same protocol as S3)

1. Draft KADR-001 and answer D1 to D8 (this review).
2. Script `ai-sdlc-kit/scripts/s4a_template.py` with payload `scripts/s4a/`: dry run and report `baseline/s4a-dry-run.md` (file map, edits, schema diff); `--target DIR` plain copy; `--repo DIR --apply` on a clone; `--apply` (clean main, baseline, tag `pre-S4a`, branch `stage/S4a`, staged not committed, log `baseline/s4a-apply.log`).
3. Edits in ServiceForge: new `ai-sdlc/stages/**`, edits to `workflows/feature.yaml`, `bug.yaml`, schema, `aisdlc.py` and `aisdlc_lib`, orchestrator agent, three docs, steering core, tests; installed copies via `init`. No guard or `.github/` files; no product files.
4. Reviewer (code mode) on the script, fixes, owner OK, owner or assistant `--apply`, commit on `stage/S4a`, fast-forward merge.
5. After merging: commit the kit (this repo) with the script and logs.

## 6. Acceptance (section 5 commands unchanged plus the new ones)
* Baseline matches; all Python tests pass (319 plus new); `init --check`, `paths --check`, `layer_manifest --layout v2`, `policy --validate`, `scopes --check`, `agents --check`, `workflows --check`, `state check` on the six workflows all exit 0.
* `stages --check` exits 0 and fails on a planted `#[[file:`.
* Live check from the CLI: orchestrator starts a throw-away feature, runs workspace detection and workflow planning, writes `stage_selection` to a scratch `state.json`, stops at the gate (harness like `spike/s3b_live.py`, on a scratch copy only).
* No product token under `ai-sdlc/stages/`.

## 7. Risks
* Orchestrator context grows by about 4k tokens (common rules). Accepted; measured in Wave 7.
* The template's single-session role switching can read as permission for the maker to review itself. The orchestrator text states that review and test stay in the checker agents.
* Feature 0.3.0 adds two stages before requirements; gate commands (`gate --role ...`) are unchanged, so scripts keep working.

## 8. Not in S4a
Discovery stage set, Validator agent and provenance (S4b, Wave 4); migration stages (Wave 5); stage-level limits and budgets (Wave 6); Copilot (ADR-010).
