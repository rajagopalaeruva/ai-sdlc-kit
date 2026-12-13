# Flow 3 (migration), design note A (DRAFT 1)
Written by: framework session, 2026-12-14. For the owner to approve before any code. Paths are under `ServiceForge/ai-sdlc/` unless they start with `sdlc-docs/`. Code was read on `demo/discovery-rescan` (`84c25e5`); `git diff fw-run6 HEAD -- ai-sdlc` is empty, so it equals `fw-run6`.
Owner decisions (2026-12-14): three workflows `migration-001` (Java 17 to 21), `migration-002` (Spring Boot 3.2.5 to 4.x, via 3.5.x), `migration-003` (Angular 17 to React), in that order, from one run plan and one framework tag. React after Boot 4. Flow 3 starts before the flow 2 fix loop 2 (parked).

## Correction to an earlier statement
In the chat I said the three-workflow route needs no engine change. That was wrong. `state init migration 1` is refused: `aisdlc_lib/state.py:21` has `STATE_TYPES = ("feature", "bug", "discovery")` and `new_state` (`:657-658`) raises `state.json is created only for [...] now`. The test `scripts/tests/test_state.py:973` pins the refusal (`init migration 1` must exit 1). The change is one tuple and one test (size S). Everything else below is workflow definition, guides and text.

## What exists (checked)
- `workflows/migration.yaml` is `0.2.0`, `status: draft`, 8 stages: `assessment`, `poc`, `transformation`, `validation`, `commit`, `push-review`, `pull-request`, `cutover`. Only the three delivery stages have `phase`; outputs are plain strings; no `guides` entries for the first four or for `cutover`.
- An `active` workflow needs on every stage: `phase`, and each output as a map with `id` and `kind` in `{file, section, adr, product}` (`aisdlc.py:35`, `:323-335`); `kind: file` needs `file:` (path relative to the workflow folder, for example `spec.md` in `feature.yaml`). Every active version needs a copy in `workflows/history/<id>-<version>.yaml` (`workflows --record`; `check_history`, `aisdlc.py:339-356`).
- `state.py:222-225`: the stages in `state.json` must equal the definition (id and phase). Stage ids must be unique (`aisdlc.py` check, "missing or duplicate id"). Stages finish in order (`state.py:266-269`). `rework --to X` resets all later stages (`state.py:726-764`).
- Delivery stage ids are hard-coded: `state.py:14` `DELIVERY_STAGES`, `:135` and `:139` (`commit`, `pull-request`), `:707`; one `delivery` record per workflow. Three workflows give three records, one each; this is the reason the three-workflow route fits.
- `scripts/tests/test_state.py:608-609` pins the migration order: after `validation` the ids are exactly `commit`, `push-review`, `pull-request`, `cutover`. `test_s1b.py:68` pins the type list.
- Stage guides are listed per stage by `guides:` (paths under `stages/`) and checked by `check_stages` (`aisdlc.py:371-410`). `STAGE_REQUIRED` (`aisdlc.py:359-366`) lists the guide files that must exist; no migration guide is in it. `init` does not copy `stages/` (`install_targets`, `aisdlc.py:225-243` copies agents, skills, hooks, steering).
- Delivery guides `stages/delivery/commit.md`, `push-review.md`, `pull-request.md` exist and are used by migration 0.2.0. `orchestration.md:110` already lists "migration 0.2.0".
- `discovery run-commands` runs only `validation_commands` of `sdlc-docs/knowledge/development/project.yaml` (list form, allowed executables `mvn`, `npm`, `npx`, `node`, ...: `discovery.py:31`, `:740`; timeout default 900 s, `:751`), on a clean tree, and writes `sdlc-docs/knowledge/discovery/validation-commands.json`. Today it lists `backend-tests` (`mvn -q -B test`) and `frontend-build` (`npm run build`).
- `project.yaml` has `tester_write_paths` (`frontend/src`, `backend/src/test`) and `discovery_exclude` (`frontend/.angular`, ...). `migration-safety-skill` exists but is about data-model shape, not about stack migration; it stays unchanged.
- State, audit, metrics, rework caps (`aisdlc.py:443`, default 2) and usage-log attribution (by stage id and workflow id) work for any workflow id; nothing else keys on `migration`.

## Design
### 1. Engine (size S)
- `state.py:21`: add `"migration"` to `STATE_TYPES`; update the comment.
- `test_state.py:973`: change the refusal test to a type that stays refused (`tech-debt`); add `test_init_migration_creates_state` (init `migration 1 --slug java-21`, `check` exits 0, the stages equal the definition, the id is `migration-001`).
- No other code. `status.py` falls back to the `state.json` stage and phase for stages it does not know (`status.py:94-98`); I will confirm with a test that `status` runs for `migration-001`.

### 2. `workflows/migration.yaml` 0.3.0, `status: active`
Same 8 stage ids in the same order (keeps `test_state.py:609` and the stage comparison intact). Added to each stage: `phase`, `guides`, outputs as maps. Proposed:

| Stage | phase | maker / checker | approval | guides | outputs (id, kind, file) |
|---|---|---|---|---|---|
| assessment | assessment | architect-agent / reviewer-agent | yes | `migration/assessment.md`, target guide | `assessment` file `assessment.md`; `compatibility-report` file `compatibility-report.md` |
| poc | poc | developer-agent / reviewer-agent | yes | `migration/poc.md` | `poc-result` file `poc-result.md`; `rollback-point` file `rollback.md` |
| transformation | transformation | developer-agent / reviewer-agent | no | `migration/transformation.md` | `code` product; `build-change` product |
| validation | validation | tester-agent / none | yes | `migration/validation.md` | `regression-evidence` file `regression-evidence.md` |
| commit, push-review, pull-request | delivery | unchanged | unchanged | the three delivery guides | unchanged ids; maps with kind `product` or `file` as feature does |
| cutover | cutover | orchestrator-agent / none | yes | `migration/cutover.md` | `migration-record` file `migration-record.md` |

Agents, gates and approval flags stay as in 0.2.0. Then `workflows --record` writes `workflows/history/migration-0.3.0.yaml`.

**Rollback is not a stage.** A stage that is normally skipped adds noise, and one more id after `cutover` would break `test_state.py:609`. Rollback is (a) an output of `poc` (`rollback.md`: the git tag, the exact revert commands, what is lost) and (b) a procedure in `stages/migration/rollback.md`, run by the developer on the owner's order, using `state rework` or a revert branch.

### 3. Stage guides (new, `stages/migration/`)
`assessment.md`, `poc.md`, `transformation.md`, `validation.md`, `cutover.md`, `rollback.md`, plus one target guide per migration in `stages/migration/targets/`: `java-21.md`, `spring-boot-4.md`, `react.md`. Add them to `STAGE_REQUIRED` and to the `guides:` lists. Content rules:
- **assessment:** a migration brief (source stack with versions read from `pom.xml` / `package.json` and cited, target stack, scope, owner-approved path such as Boot 3.2.5 to 3.5.x to 4.x). A compatibility report: every dependency and framework API used by the code, with a verdict (works, changes, blocked) and a source (release notes or migration guide). The assessment must name the official guide it used; a claim without a source is `Unknown`. Versions are verified at the time of the run (I have not verified the Boot 4 details).
- **poc:** the smallest change that builds and passes the baseline tests on a throw-away branch; the rollback point (a git tag at the commit before any change, named `<workflow-id>-base`); result with measured numbers (build time, test counts).
- **transformation:** small steps, one build and test run per step, a list of every changed file by category; no feature change; no change of the public REST contract (`api-error-contract.md`).
- **validation (parity evidence):** backend: `backend-tests` before and after with equal or higher counts. Frontend (React): the same user flows recorded on the Angular app in `migration-003` assessment, run against both apps; counts of flows passed. The baseline numbers are taken at the base tag, not from memory.
- **cutover:** `migration-record.md` (what changed, the tag, the checks, known risks). Cutover is a tag plus the record; the merge into `main` stays with the owner and with the final pass (question 1).
- **target guides:** the checklists for each target. `java-21.md`: `java.version`, JDK location (the JDK lives in `~/.jdks`; `JAVA_HOME` is set only in the shell of the migration branch, `PLAN.md` line 53), toolchain and CI. `spring-boot-4.md`: path via 3.5.x, deprecations first, then the 4.x change list from the official guide. `react.md`: screen inventory, REST calls per screen, recorded flows, Vite + TypeScript + Vitest + Testing Library + Playwright, the Angular app kept until parity is shown.

### 4. Product configuration (no framework code)
`project.yaml` is product data. Per migration the run plan states the `validation_commands` change (for example `frontend-test`, `e2e` with `npx playwright test`; `npx` is already allowed) and the `discovery_exclude` change (`frontend/.vite`). The run plan lists them as owner edits.

### 5. Run plan (separate artifact, after this note is built)
`RUN-PLAN-5.md`: one plan, three blocks in order, start checks per block (branch, previous PR pushed, base tag exists, JDK), the forced events, the stop rule (P1 stops the run and a mid-run fix loop follows; P2 and P3 are logged), pass criteria per block. Tag proposed `fw-run7`. Timeline section with the estimates given in the chat.

### 6. Other files
`PLAN.md`: goal 3 (line 62, Spring Boot 4 and React move from "Deferred" to "Now"), flow 3 row (line 43), the numbered item 4 (line 53 says only Java 17 to 21). `orchestration.md:110` says "migration 0.2.0": change to 0.3.0 and add one sentence on the guides. `stages/README.md` gets the new folder. Check all line numbers again when editing.

## Tests
Targeted: `test_state.py` (new migration init test, adjusted refusal test, the delivery-order test unchanged), `test_s1b.py` (`workflows --check` for the active version, `workflows --record`), a test that every guide named in `migration.yaml` exists and every new guide is in `STAGE_REQUIRED`. One full suite (`python -m unittest discover -s ai-sdlc/scripts/tests`); node suite is untouched by this note (baseline 185 tests, 7 known failures); I will still run it once before the commit. One independent review of this note and one of the built change.

## Open questions for the owner
1. **Cutover:** ANSWERED YES (owner, 2026-12-14): tag plus record only, no merge into `main`. Each migration branch is cut from the previous one.
2. **Rollback:** ANSWERED YES (owner, 2026-12-14): a procedure and a `poc` output, not a stage.
3. **Rollback tag:** ANSWERED (owner, 2026-12-14): the owner runs `git tag <workflow-id>-base`. The guide says "the owner runs"; the developer-agent only proposes the command.
4. **React parity oracle:** ANSWERED YES (owner, 2026-12-14): flows recorded on the Angular app in the `migration-003` assessment and run on both apps with Playwright. Needs Playwright and its browsers on the product machine.
5. **Discovery after the migrations:** ANSWERED (owner, 2026-12-14): deferred to the next plan. This run plan has three blocks only; the baseline of `discovery-002` is stale after the run and the run plan says so. A `discovery-003` (refresh) belongs in the next plan, after the F4 fix loop.
6. **Version path for Boot:** ANSWERED YES (owner, 2026-12-14): 3.2.5 to 3.5.x to 4.x as two steps inside `migration-002`.

## Build notes (after the independent review, 2026-12-14)
Changes against the draft, all from the one review or the build:
- `validation` runs the `validation_commands` itself. `discovery run-commands` refuses a tree with changes outside `sdlc-docs/` (`discovery.py:731-734`) and the commit comes after validation. `assessment` is on a clean tree and may use `run-commands`.
- The Angular app stays in `transformation` until the flows pass on React; its parity run uses a worktree of the `<workflow-id>-base` tag.
- There is no reviewer mode for migration and no `reviews/` folder rule. The guides name the nearest mode (design for assessment and poc, code for transformation) and put the `RV-n` rows in the artifact. A migration review mode is a possible later item.
- The cutover tag is `<workflow-id>-done` (owner runs it); the pull-request output uses `in: audit.md` like bug.yaml.
- Not built: a test that `status` runs for `migration-001` (`status.py` is built around `--feature`); the test checks `state init`, `check` and `stage-start` instead. The `targets/*.md` guides are named by the run plan, not in a stage `guides:` list.

## Out of scope
Fixes F4-4 to F4-13 (parked), per-phase delivery in one workflow, a `rollback` stage, a `migration` discovery mode, changes to `migration-safety-skill`.
