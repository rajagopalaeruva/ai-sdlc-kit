# S3b plan (draft for owner review, 2026-12-09)

Status: nothing written in ServiceForge. No script yet. Stops here for owner review.

## 1. Live subagent check (done)

Method: `ai-sdlc-kit/spike/s3b_live.py` copies the generated `.kiro/`, `ai-sdlc/agents`, `ai-sdlc/config`, `AGENTS.md` and `sdlc-docs/knowledge/development` of ServiceForge into `%TEMP%/s3b-live` and runs `kiro-cli chat --no-interactive --agent orchestrator-agent` there. The repo was not used (`git status` empty afterwards). Raw output: `spike/s3b-live-*.txt`.

| Run | Generated file | Trust flag | Result |
|---|---|---|---|
| 1 (repo, no scratch) | as generated (`trustedAgents: []`) | `--trust-tools=use_subagent` | Orchestrator found the tool (`subagent`, role `reviewer-agent`). Call denied: "tool permission approval is not supported in non-interactive mode". |
| 2 (scratch) | as generated | `--trust-all-tools` | Call worked: reply `REVIEWER-OK # Reviewer Agent`. After the answer the CLI printed `agent "orchestrator-agent" not found, stopping (exit 4)`. Not explained; it did not recur in run 3. |
| 3 (scratch) | `trustedAgents: ["reviewer-agent"]` | `--trust-tools=use_subagent` | Clean: reply `REVIEWER-OK Reviewer Agent`, exit 0. |

Conclusion: the generated V3 files work. The orchestrator calls `reviewer-agent` and the child loads its own prompt. With `trustedAgents` empty, every call asks for approval (fine in the IDE, blocks non-interactive runs). Not tested: a child writing files under its `permissions.rules`, and the IDE (only the CLI).

Decision D1 (needs you): fill `trustedAgents` from the generator?
* Recommended: trust `reviewer-agent` only (it writes only under `sdlc-docs/state/workflows/**` and the ADR folder); `tester-agent`, `code-review-agent` and `git-push-review-agent` keep asking. Drift test covers it.
* Alternative: keep empty (every checker call is a prompt).

## 2. Scope of S3b

One owner-run script `ai-sdlc-kit/scripts/s3b_neutral.py`, same protocol as S3a (dry run and report, `--target` copy trial, `--repo` clone `--apply`, Reviewer in code mode, then your `--apply` on branch `stage/S3b`, staged not committed).

1. Neutral rewrite, then delete the matching `# S3b` line in `ai-sdlc/config/product-exclusions.txt` (19 lines):
   * Agents: architect, ba, bug, tester. Skills: code-review `checklists.md`, review `code-mode.md`, test-verification. Docs: `ARCHITECTURE.md`, plus orchestration and phases if the token check finds hits.
   * Workflows: `feature.yaml` rewritten. `workflows/history/*` are frozen versions: propose a permanent exclusion with a reason, not a rewrite.
   * Tests: `test_guard_shell`, `test_resolver`, `test_resolver_guard`, `test_s2` use product names as sample data. Proposal: replace with neutral names where the test does not assert a real product path; keep `test_s2` excluded with a reason if it asserts the migrated product ids. Decided per file in the dry run.
   * `memory_pipeline/src/config.mjs`: one product hit. Proposal: read the name from `sdlc-docs/memory/config/`, fall back to a neutral default (mixed file 9, already decided in S3a).
2. Mixed files 2, 3, 5, 6 (section 3).
3. Steering source `ai-sdlc/steering/sdlc-core.md`, installed by `init` to `.kiro/steering/sdlc/`; `.gitignore` exception for `.kiro/steering/sdlc/` (the owner's personal `working-agreement.md` stays ignored and untouched).
4. Scope marks: `build-code-skill` and `migration-safety-skill` change from `project` to `framework`. The three rules stay `project`.
5. Repoint the kit tests at `ServiceForge/ai-sdlc/` so the kit copy is no longer a second source.
6. Gates: baseline matches, product-token check without S3b lines, `init --check`, `paths --check`, `layer_manifest --layout v2`, `policy --validate`, `scopes --check`, `state check`, link check against the before-state, `kiro-cli agent validate` on the generated agents, `git diff` shows no protected file unless listed.

## 3. Decisions for the mixed files

### 2. `AGENTS.md` (70 lines, 8 token hits)
Today it mixes project facts with framework rules. Split:

| Part | Goes to |
|---|---|
| What the repo is, stack, how to run backend and frontend, coding conventions, "no database" rule, memory note, where project things live (`sdlc-docs/...`), the `booking-conflicts` and `api-error-contract` rule names | Stays in root `AGENTS.md` (project). |
| "Develop this feature" standing rule, bug-fix routing, pipeline commands, tests for the pipeline tools, `guard-selftest` advice, framework "where things live" rows (`orchestration.md`, `phases.md`, agents, skills, templates), cross-tool notes (Codex, Copilot, Claude, Kiro-only items) | `ai-sdlc/steering/sdlc-core.md`. |

Why not only steering: the spike showed root `AGENTS.md` loads for every agent and tool, while `.kiro/steering` is Kiro-only. Codex, Copilot and Claude Code would lose the one rule.
Decision D2: keep a short generated block in `AGENTS.md` between `<!-- ai-sdlc:begin -->` and `<!-- ai-sdlc:end -->` (the one rule in three sentences, a pointer to `ai-sdlc/docs/orchestration.md`, the status command). `init` writes the block from `ai-sdlc/steering/` and `init --check` compares it. Recommended. Alternative: a hand-kept 3-line pointer (drifts, no check).
Also: replace the stale `.claude/agents/bug-agent.md` references with the real agent location, drop the removed `.ps1` remark, and make the `tools/mcp-server/` row say where it actually is (to verify in the dry run).

### 3. `CLAUDE.md` (43 lines, 1 token hit)
* Keep `@AGENTS.md` and the heading in root, product name stays (it is the project's file).
* The subagent list (7 entries) and skill list (7 entries) are hand-written today and already out of step with the 9 agent files. Generate them from `ai-sdlc/agents/*.md` front matter and skill descriptions into `ai-sdlc/generated/claude/sdlc-roster.md`, installed by `init` to `.claude/sdlc-roster.md`; `CLAUDE.md` imports it with `@.claude/sdlc-roster.md`. `init --check` compares it.
* Keep in the generated roster the Claude Code caveat ("subagents may not call subagents, the main session follows the orchestrator"). Mark it as Claude Code only; the live check shows Kiro can call subagents.
* The "Memory note for this repo" paragraph moves into `AGENTS.md` (project part), since it lists project paths.
Decision D3: generated roster file as above (recommended), or hand-edit `CLAUDE.md` only.

### 5. `build-code-skill` (82 lines, 14 token hits)
Split along the line "procedure" versus "stack facts":

| Stays in `ai-sdlc/skills/build-code-skill/SKILL.md` (framework) | Moves to `sdlc-docs/knowledge/development/stack-conventions.md` (project) |
|---|---|
| When NOT to use and failure handling (gate first, stop on twice-failing build, never edit accepted ADRs) | Backend: Java 17, Spring Boot 3, package layout `com.serviceforge.*`, constructor injection, `ResponseEntity`, `ApiError`, `ApiExceptionHandler`, ADR-004 link, mock data (`MockDataStore`) |
| "What to read before building" order (spec, ADR index, rules, existing code) | Frontend: Angular structure, `HttpClient` through services, `environment.apiBaseUrl` |
| "Run commands safely" principles: separate edit and build steps, do not use a port that may belong to the user, stop only your own processes, quote arguments | Commands table (`mvn -B test`, `spring-boot:run`, port 8080 and 8089), test folder path, "frontend has no test runner" |
| Checks to run (gate command, full suite before handoff) | "Feature 1 tests unchanged" |

The skill gets a first step: "Read `sdlc-docs/knowledge/development/stack-conventions.md`; if it is missing, stop and ask." The description line drops "Java/Angular". The Windows PowerShell notes (`;` not `&&`, `Get-NetTCPConnection`) stay in the skill as one example line for the user's shell; flag if you prefer them in the project file.
Rename: no (name is stack-neutral already). Scope mark: `framework`.
Decision D4: accept this split, and that the new project file is a verbatim move of the text, so no behaviour change for ServiceForge.

### 6. `migration-safety-skill` (46 lines, 1 hit) and `find_consumers.py` (69 lines, 2 hits)
* Skill: the rule (additive first, seed data compatible, check every consumer, reversible), the failure handling and "when this is not enough" stay in the framework. The ServiceForge paragraph (`MockDataStore`, `Technician`, `Job`, the `priority` example, TypeScript model path, "no database" decision rule) moves to `sdlc-docs/knowledge/development/data-model-conventions.md`. The skill text says "model" and "data store" generically and tells the reader to take the model names, seed location and consumer roots from that file.
* `find_consumers.py`: today it hardcodes `backend` and `frontend/src/app` and finds the root by a `backend/` folder. Change: roots come from `sdlc-docs/knowledge/development/consumer-roots.txt` (one path per line, `#` comments), overridable with `--root`; repo root found by `sdlc-docs/` or `.git`; the same output format and `--json`. New file for ServiceForge lists the two current roots, so the result is identical. Tests: output equal to the old script on the ServiceForge tree (`Technician Job`), missing roots file gives a clear error.
* Skill path in the command: `.claude/skills/...` becomes the installed location that `init` writes (to check in the dry run: where `.kiro/skills` and `.claude/skills` point).
* Rename to a data-model name stays later (as decided before). Scope mark: `framework`.
Decision D5: accept, including the `consumer-roots.txt` format.

## 4. New product files (the only ServiceForge content added besides the moves)
`sdlc-docs/knowledge/development/stack-conventions.md`, `data-model-conventions.md`, `consumer-roots.txt`, and the project block in `AGENTS.md`. These are protected-pattern paths? To check in the dry run (the guard protects ADR folders; the `development` rules folder is not an accepted ADR, but the report will say so for each file).

## 5. Open questions
* D1 trustedAgents, D2 AGENTS.md block versus pointer, D3 CLAUDE.md roster, D4 build-code split, D5 migration split (above).
* Q1: test files with product sample data: neutral names (recommended) or permanent exclusion with a reason?
* Q2: `workflows/history/*` permanent exclusion (recommended)?
* Q3: the unexplained `agent "orchestrator-agent" not found` message after run 2. Acceptable to note and move on, or investigate before S3b? Recommended: note it; run 3 (the configuration S3b will ship) was clean.

## 6. Risks
* Behaviour change by moving text: the project file must contain the moved text verbatim; a test compares the union of old and new text for the two skills.
* `init` now also manages a block inside a root file the owner edits. The markers limit it; `init --check` fails if text outside the markers is touched? (No: only the block is compared.)
* `.gitignore` edit touches a root file; it is one added exception line.

## 7. Owner decisions (2026-12-09)

D1 to D5: go with the recommendations. Q1: neutral names in test files. Q2: permanent exclusion for workflows/history/*; the memory pipeline does not read that folder and is not changed in S3b. Q3: note the unexplained agent-not-found message; run 3 was clean.

## 8. Additions found while writing the script

* tester-agent write paths were product folders. New key write_paths_project in the agent definition; the list lives in sdlc-docs/knowledge/development/project.yaml (tester_write_paths); init fails with a clear message if it is missing.
* Agent trusted: true (reviewer-agent only) becomes trustedAgents of the orchestrator.
* init also writes .claude/sdlc-roster.md and fills the block between the ai-sdlc markers of AGENTS.md (steering/blocks/agents-md.md).
* New scope marks for the two new project rule files (stack-conventions, data-model-conventions: project).
* .gitignore: .kiro/steering/ becomes .kiro/steering/* plus an exception for .kiro/steering/sdlc/ (a negation does not work under an ignored folder).
