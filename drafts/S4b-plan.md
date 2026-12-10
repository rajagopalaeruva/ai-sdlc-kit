# S4b plan: brownfield discovery (Wave 4). DRAFT for owner review

Status: nothing written to ServiceForge. No script yet. Reply per decision, or "go with recommendations".

## 1. State verified (2026-12-09)
* ServiceForge: `main` at `424b9c0`, tree clean. Kit repo clean. `baseline.py --fast`: MATCHES BASELINE: yes.
* Not re-run this session: the kit unit tests (96) and `init --check`. Run them before the script.
* Open S4a items still open: KADR-001 is `proposed`; live CLI check of workspace detection not done; Reviewer minors.

## 2. What exists and what is missing
* `ai-sdlc/workflows/discovery.yaml` is a draft (0.1.0): three stages (`repository-discovery`, `analysis`, `debt-and-risk`), all `architect-agent` + `reviewer-agent`, no validator.
* `state.py` has `TYPES` including `discovery`, but only `feature` and `bug` get a `state.json` (`STATE_TYPES`, ADR-015 D-1). A discovery run needs this widened.
* `sdlc-docs/knowledge/` already has `architecture, development, discovery, migration, operations, security, technical-debt, testing`. `architecture/decisions/` holds product ADRs 001 to 005; `development/` holds the rules, `stack-conventions.md`, `project.yaml`. `discovery/` is empty.
* No Validator agent. No provenance or confidence anywhere in the framework (the memory tool has none either).
* Reference: section 4.7 (validation, five statuses), 4.6 (outputs), 14 (incremental), 15 (file tree). The template has no discovery guides, so the stage guides are written by hand.

## 3. Proposed scope of S4b
1. Stage guides `ai-sdlc/stages/discovery/*.md` and `workflows/discovery.yaml` 0.2.0 (status active).
2. `validator-agent` (checker, separate Kiro agent, narrow resources and write paths).
3. Facts ledger format, schema and `aisdlc.py discovery check` (provenance validation, citation resolution).
4. `aisdlc.py discovery impact --since <sha>` for incremental rediscovery.
5. `state` support for `discovery-NNN`.
6. Skills: one `discovery-skill` (how to extract, cite and rate a fact).
7. Tests, docs rows (phases, orchestration, ARCHITECTURE, sdlc-core), a KADR-002.
8. The discovery run on ServiceForge itself is NOT part of S4b. It is S4c (see D9).

Same stage protocol: dry run, trial on a copy, clone `--apply`, Reviewer (code mode), owner OK. Script `s4b_discovery.py`, payload and code under `scripts/s4b/`.

## 4. Decisions for you

**D1. Where facts and provenance live.**
* A: sidecar ledger `sdlc-docs/knowledge/discovery/facts.jsonl`, one record per fact (`id`, `claim`, `repo`, `branch`, `commit`, `path`, `symbol`, `line_range`, `timestamp`, `confidence`, `status`, `evidence`, `validated_by`). Knowledge docs cite fact ids inline (`[F-0042]`). A script checks that every cited id exists and every cited path and symbol resolves at the recorded commit.
* B: provenance as inline tables in each markdown file. Readable, but not machine-checkable and drifts.
* Recommend A. Cost: docs are less self-contained; a generated "Sources" appendix per doc mitigates it.

**D2. Status and confidence vocabulary.**
* Statuses exactly as reference 4.7: `Discovered`, `Inferred`, `Validated`, `Human Approved`, `Unknown`.
* Confidence: three levels `high | medium | low` (recommend) instead of a number, because a number would be invented.
* Rules (enforced by `discovery check`): only the validator-agent may write `Validated`; `Human Approved` only through `state audit --by <human>` (same pattern as approvals in S4a); a fact without a resolvable citation can only be `Unknown`; `Inferred` must list the facts it derives from.
* Recommend as stated.

**D3. Who makes the facts.**
* A: reuse `architect-agent` as maker for all discovery stages, add `discovery-skill` (recommend; no new agent to maintain).
* B: new `discovery-agent` maker with a read-only tool set and write access only to `sdlc-docs/knowledge/**`. Cleaner permissions, one more agent and its generated V3 file.
* Recommend A, revisit if the architect's write paths are wider than needed.

**D4. Deterministic extraction before the model.**
* A script step (`aisdlc.py discovery scan`) produces the mechanical facts: file inventory, build files, declared dependencies and versions, test file counts, git SHA and branch, language mix. These are `Discovered`, confidence `high`, with provenance filled by code, not by the model.
* The model adds `Inferred` facts (components, flows, patterns) on top.
* Recommend A. Cost: parsers for the stack files in ServiceForge (`pom.xml`, `package.json`, YAML); keep it to those and list others as `Unknown`.

**D5. Stage list (replaces the 3-stage draft).** Proposed, each stage has a guide:
1. `repository-discovery` (maker, scan + inventory, writes `repository-structure.md`, `technology-stack.md`, `project-overview.md`)
2. `code-analysis` (modules, APIs, database model, coding standards, patterns)
3. `architecture-runtime` (current architecture, component/dependency and data-flow diagrams, integration map, runtime behaviour from config and code)
4. `build-test-deploy` (build and test instructions, coverage, deployment definitions)
5. `debt-risk` (security baseline, dependency risks, debt inventory, improvement backlog)
6. `validation` (validator-agent, see D6; writes `confidence-and-gaps.md`, `discovery-report.md`)
7. `baseline-approval` (human approval, `approval: true`; records the baseline version in `discovery-version.json`)
* Reviewer-agent stays as checker on stages 1 to 5 as in the draft; stage 6 checker is the validator. Question: is a reviewer pass on every stage too heavy for a discovery run? Option: reviewer only on 3 and 5. Recommend all five for the first run, then trim on evidence.

**D6. Validator agent: what it may do.**
* Resources: read the repo (product roots), read `facts.jsonl` and the docs; write only `discovery/validation-*.md` and update `status`/`validated_by` fields through `aisdlc.py discovery validate` (not by free-text edit of the ledger).
* Checks per reference 4.7: modules vs structure, dependency map vs sources, APIs vs implementation and tests, DB model vs schema and migrations, documentation vs code, contradictions, missing information.
* Running build and tests: only commands in `project.yaml` (new key `validation_commands`), run on a clean tree, no network. Decision: allow this (recommend; reference 4.7 asks for it, and the baseline tests already run locally) or limit the validator to static checks for S4b.
* The validator is a separate agent so the maker cannot grade itself. Same Wave 1.5 caveats apply: tool names from the spike, `trustedAgents` for the orchestrator extended to `validator-agent` (checkers only).

**D7. What discovery writes into `sdlc-docs/knowledge/`.**
* Files from reference section 15 that discovery can honestly produce: `project-overview.md`, `technology-stack.md`, `repository-structure.md`, `architecture/{current-architecture,component-diagram,service-dependencies,data-flow,integration-map}.md`, `development/{coding-standards,design-patterns,build-instructions}.md`, `testing/{test-strategy,test-coverage,test-execution}.md`, `operations/deployment.md` (monitoring and recovery only if evidence exists, else a stub with `Unknown`), `security/{security-baseline,dependency-risks}.md`, `technical-debt/{debt-inventory,improvement-backlog}.md`, `discovery/{discovery-report,confidence-and-gaps}.md`, `discovery/discovery-version.json`.
* Not produced: `target-architecture.md` and everything in `migration/` (migration workflow, later).
* Collision rule: discovery never overwrites a file that has no discovery header (human-owned). The existing `development/stack-conventions.md` and `data-model-conventions.md` stay as they are; discovery files cite them. `architecture/decisions/` is untouched.
* Question: put `project-overview.md`, `technology-stack.md`, `repository-structure.md` at the root of `knowledge/` (as in the reference) or under `knowledge/discovery/`? Recommend the reference layout (root).

**D8. Incremental rediscovery.**
* `aisdlc.py discovery impact --since <sha>`: runs `git diff --name-status`, maps changed, renamed and deleted paths to facts through their citations, marks those facts `stale` in a report (does not edit the ledger), lists docs that cite them, lists memory ids whose source path changed (read-only), and says `full` rediscovery is advised when a build file, a schema/migration, or more than N% of cited files changed.
* Re-analysis itself is done by the agent on the listed scope; the baseline version in `discovery-version.json` increases and the previous ledger is kept in `discovery/history/`.
* Decision on N: recommend 30%. Decision on memory: read-only listing now, invalidation through the existing memory tool in a later step. Recommend as stated.

**D9. Split S4b and S4c.**
* S4b: framework changes only (above). S4c: the discovery run on ServiceForge as the demonstration, on a branch such as `discovery/serviceforge-baseline`, output committed after your review.
* Scope of the S4c run: ServiceForge product roots only (backend, frontend, root build and config), excluding `ai-sdlc/`, `sdlc-docs/`, `.kiro/`, `.claude/`. Confirm the roots, or I read them from `consumer-roots.txt`.
* Recommend the split: the run produces many files and needs your review as a separate step.

**D10. Workflow state.**
* Widen `STATE_TYPES` to include `discovery` (state.json, state.md, audit.md under `state/workflows/discovery-001`). Schema stays version 1 with optional fields `baseline_version` and `base_commit`. Recommend yes. Alternative: no state for discovery, only the ledger. Not recommended: the approval stage needs the audit trail.

**D11. ADR.** KADR-002 (status proposed) for D1, D2, D6. Pending question from S4a: accept KADR-001 first? It is independent; I would not block on it.

## 5. Risks
* Citation checks resolve paths and symbols with text search, not a parser. Symbols may be missed in Java generics or Angular decorators; a failed resolution gives `Unknown`, not a false `Validated`.
* The validator's build and test runs depend on JDK 17 and Node being present; failures must be reported as `Unknown`, not as validation failures of the facts.
* The ledger for a repo this size can reach a few thousand lines. `discovery check` must be fast (one pass, one `git cat-file` batch).
* Guards: new write paths for the validator and for knowledge files need protected-pattern review. Protected files touched (like `sdlc-core.md`) are owner-run as before.

## 6. Acceptance for S4b
* `discovery check` passes on a fixture ledger and fails on: missing citation, unknown id, `Validated` written by a non-validator, `Inferred` with no sources, bad status.
* `discovery impact` on a fixture repo with add, modify, rename, delete cases.
* `workflows --check`, `stages --check`, `agents --check`, `state check`, `init --check`, kit and framework tests, baseline all pass; `kiro-cli agent validate` exit 0 for the new V3 agent.
* Live CLI check (moved into S4c if it needs the real run): orchestrator calls `validator-agent` and gets a reply.

## 7. Owner decisions (fill in or "go with recommendations")
| # | Decision | Recommendation |
|---|---|---|
| D1 | Ledger vs inline provenance | A, sidecar `facts.jsonl` |
| D2 | Status and confidence rules | 5 statuses, 3 confidence levels, rules as listed |
| D3 | Maker agent | A, reuse architect-agent plus `discovery-skill` |
| D4 | Scan script before the model | A, yes |
| D5 | Stage list and checkers | 7 stages, reviewer on 1 to 5 |
| D6 | Validator may run build and tests | yes, only `validation_commands` from `project.yaml` |
| D7 | File set and root placement | reference layout, no overwrite of human files |
| D8 | Incremental: threshold and memory | 30%, read-only memory listing |
| D9 | Split into S4b and S4c, roots | split, roots from `consumer-roots.txt` |
| D10 | State for discovery runs | yes |
| D11 | KADR-002 | yes, not blocked on KADR-001 |

## 8. Owner answers (2026-12-09)
Go with recommendations for D1 to D11 (as in section 7).
