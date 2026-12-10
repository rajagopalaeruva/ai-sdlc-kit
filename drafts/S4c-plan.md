# S4c plan: discovery run on ServiceForge. DRAFT for owner review

## 1. State verified (2026-12-09)
* `git -C ServiceForge status --short` empty; `log -1` is `1ce10d0`; `baseline.py ServiceForge --fast` gives `MATCHES BASELINE: yes`.
* Tools on this machine: JDK 17.0.2 active, Maven 3.10.0 (`mvn.cmd`), npm 11.20.0 (`npm.cmd`). `backend/target` and `frontend/node_modules` exist, so a build is not a cold start.
* `project.yaml` (in `sdlc-docs/knowledge/development/`) has `discovery_roots` backend, frontend, README.md; `discovery_exclude` backend/target, frontend/dist, frontend/node_modules, frontend/.angular; `validation_commands` backend-tests (`mvn -q -B test`, cwd backend, 1200 s) and frontend-build (`npm run build`, cwd frontend, 1200 s).
* No `discovery/*` branch exists. Nothing in S4c has been run.

## 2. Step 1: live CLI check of validator-agent (no ServiceForge change)
Same harness as S3b (`spike/s3b_live.py`), which copies `.kiro`, `ai-sdlc/agents`, `ai-sdlc/config`, `project.yaml` and `AGENTS.md` into `%TEMP%\s3b-live` and runs `kiro-cli chat --no-interactive --agent orchestrator-agent`.
* Make a copy named `spike/s4c_live.py` (the S3b file stays as evidence). Changes: call `validator-agent`; ask for one line `VALIDATOR-OK` plus the first heading of its own instructions; add a second scratch file so the check also covers its two resources (`ledger-format.md`, `validation.md`) by copying `ai-sdlc/stages/discovery/` and `.kiro/skills/`.
* Variants: `asis-trust` (`--trust-tools=use_subagent`, generated files unchanged) and `trusted-trust` (validator-agent in `trustedAgents`). Expected from S3b: with an empty or reviewer-only list, the call asks for approval and blocks a non-interactive run.
* Also check that the validator cannot write outside its folder: ask it, in a second call, to write `scratch.txt` at the scratch root and report the result.
* Pass: the orchestrator reports a successful `use_subagent` call and the verdict line. Fail or blocked approval: fix the generator (`trustedAgents` for checkers in `aisdlc.py agents --generate`), which is a protected-file change in S4c-fix, not part of the run. Output to `spike/s4c-live-*.txt`, about 5 tool calls.

## 3. Step 2: real `discovery run-commands` (read-only except build output)
From `ServiceForge/`: `py ai-sdlc/scripts/aisdlc.py discovery run-commands` (check `-h` first for a dry-run flag; the Reviewer fix reads the committed `project.yaml`, so the tree must be clean).
* Confirm before: `discovery_roots` (backend, frontend, README.md) and the two commands. The brief's mvn command runs the whole backend test suite; if it is slow I will report the time first.
* Expected: both commands resolve `mvn.cmd` and `npm.cmd` through PATH and report `passed`/`failed` with exit code and duration; JDK 17 active (`java -version` printed in the report).
* Build output lands in `backend/target` and `frontend/dist`, both git-ignored, so the tree stays clean. I will confirm with `git status --short` after.
* A failing command is a finding for the debt and test-execution documents, not a reason to stop. A command reported `unavailable` means the Windows PATH fix does not work and is a bug to fix before step 3.

## 4. Step 3: the run, on branch `discovery/serviceforge-baseline`
Branch from `main` (1ce10d0); the run's commits are yours to approve. I propose one commit per approved stage so the history shows each stage.

| # | Action | Command or owner | Check |
|---|---|---|---|
| 0 | Create branch | `git switch -c discovery/serviceforge-baseline` | tree clean |
| 1 | Init state | `aisdlc.py state init discovery 1 --title "ServiceForge baseline"` (confirm the argument form in `-h`; creates `sdlc-docs/state/workflows/discovery-001/`) | `state check` OK |
| 2 | Scan | orchestrator: `aisdlc.py discovery scan` | ledger has facts for every file under the roots; `discovery check` OK |
| 3 | Seven stages | repository-discovery, code-analysis, architecture-runtime, build-test-deploy, debt-risk (architect-agent, reviewer-agent checks each), validation (architect-agent, validator-agent checks), baseline-approval (you) | per stage: `state` step recorded, `discovery check` OK, Reviewer verdict recorded |
| 4 | Validation | validator-agent writes `verdicts/*.jsonl`; orchestrator runs `discovery status` | see decision D2 |
| 5 | Strict check | `aisdlc.py discovery check --strict` (every fact needs a verdict) | exit 0, or a listed set of exceptions you accept |
| 6 | Baseline approval | you run `discovery approve --by <your name>` (and `state approve`); facts become `Human Approved` | `discovery status` shows counts by status |
| 7 | Final | `baseline.py ServiceForge --fast`, `workflows --check`, `stages --check`, `init --check`, Python tests | all pass |

Outputs (reference section 15) land in `sdlc-docs/knowledge/`: overview, stack, structure, standards, module/API/database inventories, architecture, diagram, dependencies, data flow, integrations, build/test/deploy, security baseline, debt, backlog, `discovery/confidence-and-gaps.md`, discovery report. Nothing outside `sdlc-docs/` should change; I will assert that on the staged diff before asking for your OK. The merge to `main` is yours.

Cost control: the seven stages are the expensive part (model calls reading ~the whole repo). I propose running them one stage per session turn, with a capped summary after each (files written, facts added, check result), so you can stop at any stage.

## 5. Decisions for you
**D1. Who writes the documents.**
* (a) architect-agent through the orchestrator, as the workflow defines. Recommended: it exercises the real design and the Reviewer and Validator checks mean something.
* (b) Me directly in this session. Faster and cheaper, but the run then proves nothing about the agents and the facts' `by` field would be misleading.
* (c) Mixed: (a) for stages 1 to 3, (b) for debt-risk where judgement matters. Not recommended; mixes provenance.

**D2. How much to validate.** The validation stage checks claims against source through the ledger.
* (a) Every fact (needed for `check --strict` to pass). Highest cost: facts may number in the hundreds.
* (b) Risk-weighted: all facts with confidence `low` or status `Inferred`/`Unknown`, all facts cited by architecture, API and database documents, and a 20 percent sample of the rest. `check --strict` would then fail, so I would run `check` plain and list the unvalidated facts as accepted gaps in `confidence-and-gaps.md`. Recommended for the first baseline.
* (c) Sample only. Not recommended: the baseline would be called validated on thin evidence.
My recommendation is (b), with the gap list signed off by you at approval. If you want the strict check to be a real gate, choose (a).

**D3. Reviewer findings from S4b still open.** The review was NEEDS_CHANGES (2 Blockers, 6 Major, 8 Minor); the Blockers and Majors listed in the brief were fixed, but these remain, and the Reviewer was not re-run:
* Verdicts and approvals are bound to a fact id, not to its text (a maker can edit a claim after it was validated; Major 3, recorded in KADR-002 as a known limit). Affects S4c directly: after validation, the documents and the ledger must not be edited without re-validating.
* Impact ratio counts facts not files (Minor 10).
* Verdict and approval authorship is a free string (Major 4, mitigated by the validator having no shell, not eliminated).
Options: (a) fix before the run (a protected-file S4b-fix stage: claim hash in verdicts, `discovery verdict` command): about one more stage, delays the run. (b) Run first, with a rule that the ledger is frozen after validation and `git diff` on `facts.jsonl` is checked before approval; fix afterwards. Recommended: (b), because the first real run will tell us which of these matter, and the ledger is in git so tampering is visible. Re-run the Reviewer on the S4b script after the fixes in any case (once, short brief).

**D4. Accept KADR-001 and KADR-002.** Both are `proposed`; `status` and `decision-makers` are edited by you. Options: accept now (the run depends on both, and the design has been through a clone trial and a Reviewer pass), or accept after the run and amend with what it taught. Recommended: accept KADR-001 now, accept KADR-002 after the run, since its known-limits section (D3) may change. Either way it is your edit, in a commit on the discovery branch or on main.

**D5. Commit policy.** One commit per stage on the discovery branch, made by you or by me on your OK each time. Default: I do not commit.

## 6. Risks
* The live check may show validator-agent needs a `trustedAgents` entry (approval prompt blocks). Cost: one generator change before step 3.
* `mvn test` or `npm run build` may fail on a clean environment; recorded as findings.
* Long runs: Maven (up to 20 minutes) and the seven stages. Mitigation: timeouts in `project.yaml`, one stage per turn.
* Ledger churn: stage documents cite fact ids; any rescan after validation archives verdicts (`scan --refresh`). Do not rescan after step 4.

## 7. Acceptance for S4c
* Live check passes (or a fix is made).
* `run-commands` report for both commands saved in the discovery run folder.
* Stage list: all seven stages done in `state.json` with Reviewer or Validator verdicts.
* `discovery check` passes; `check --strict` passes (D2a) or the gap list is signed (D2b).
* Staged diff only under `sdlc-docs/` (plus `ai-sdlc/docs/decisions/` if you accept a KADR in the same branch); baseline matches; no commit to `main` until you approve.

## 8. Owner answers (fill in, or write "go with recommendations")
Owner (2026-12-09): go with recommendations. D1 (a) architect-agent via orchestrator. D2 (b) risk-weighted, gaps signed at approval. D3 (b) run first, ledger frozen after validation, fix after, re-run Reviewer once. D4 accept KADR-001 now (owner edit), KADR-002 after the run. D5 one commit per stage, only on owner OK.
