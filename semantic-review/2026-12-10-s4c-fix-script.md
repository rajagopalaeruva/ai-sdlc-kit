# S4c-fix: fs_write.allowedPaths for generated Kiro agents, exact write_files for the discovery architect

The change makes `aisdlc.py` emit `toolsSettings.fs_write.allowedPaths` for every agent that has write rules, so `kiro-cli --no-interactive` auto-approves writes inside those paths and refuses the rest. `architect-agent` (0.1.0 to 0.2.0) gets a new `write_files` list of 25 exact discovery outputs, validated by `check_agents`. The driver `s4c_fix.py` follows the S4b pattern (dry run, trial copy, `--apply` on clean main, staged not committed). I read the code and the stage guides only; I did not run the driver, the tests or kiro-cli.

Watch for: the architect's allowlist covers discovery only, so the same agent's feature-pipeline writes (ADRs, `_index.md`, `plan.md`) stay refused non-interactively (likely). No trial log is committed, so the trial result in the request cannot be checked from the repo (confirmed).

**Verdict**: APPROVED

## High-level view

The 25 `write_files` entries equal the outputs named in the six discovery stage guides that have the architect write files (24 documents plus `facts.jsonl`), and none of them is owned by the validator, the human or the orchestrator. The only agents whose generated JSON changes are architect, reviewer, tester and validator. The orchestrator keeps its `use_subagent` settings and gets no `fs_write`.

`write_files` validation rejects wildcards, `..`, absolute paths, drive letters, backslashes, empty segments, trailing slashes and non-lists. It lets `.` segments through, which is harmless. The driver's protections are sound. Its staged-diff allowlist includes the four `init`-written `.kiro/agents` copies and the abandon text recovers every file the run creates.

<details>
<summary>Issues (6)</summary>

1. **Minor, Architect feature-pipeline writes still refused** (`s4c_lib.py:20-33`, `ai-sdlc/agents/architect-agent.md:6,49-59`, likely) — `allowedPaths` holds only discovery files, so ADR, `_index.md`, `plan.md` and blueprint writes remain refused non-interactively. State this in the report, or add `write_paths` for the feature folders in a later stage.
2. **Minor, Exact grants over files in a human folder** (`s4c_lib.py:21-23`, likely) — `development/coding-standards.md`, `design-patterns.md` and `build-instructions.md` sit next to human-owned rule files. None exists today, but the "never overwrite a file without the discovery header" rule from `ledger-format.md` is prompt-only once the grant exists. Mention it in the report; no code change needed.
3. **Minor, Newly auto-approved broad paths** (`s4c_lib.py:47-53`, confirmed) — the tester now auto-writes all of `frontend/src/**` and the reviewer all of `sdlc-docs/state/workflows/**` and `architecture/decisions/**`. The rules already allowed this, so it is a behavior change only for non-interactive runs. List both in the report's change section.
4. **Minor, Test gap** (`test_s4c_write_paths.py:37-45`, confirmed) — nothing ties `write_files` to the stage guides, so the list can drift from the guides unnoticed. The bad-entry test also omits `"."`, `"a//b"`, `"a/"`, `"?"` and `"["`. Add those cases; a guide-to-list test is optional.
5. **Minor, Dead variable in the driver** (`s4c_fix.py:173,180`, confirmed) — `allowed_prefix = ()` never matches. Remove it, because it reads as an allowlist of prefixes.
6. **Minor, Apply cannot run on the current checkout** (`s4c_fix.py` apply preconditions, confirmed) — `ServiceForge/` is on `discovery/serviceforge-baseline` with an untracked ledger, `validation-commands.json` and `discovery-001/`. The clean-tree and main checks will stop `--apply`. This is correct. Park or commit the discovery run, apply on main, then merge main back into the discovery branch.

</details>

<details>
<summary>Details</summary>

## write_files against the discovery guides

I compared the list with the guides. `repository-discovery` writes 3 documents, `code-analysis` 5, `architecture-runtime` 5, `build-test-deploy` 5 (`build-instructions`, `test-strategy`, `test-execution`, `test-coverage`, `deployment`), `debt-risk` 4 and `validation` 2 (`confidence-and-gaps`, `discovery-report`). That is 24 documents, plus `facts.jsonl` from the discovery skill (`SKILL.md:13`) and the restate step in `validation.md`, making 25. Directories match each guide (`development/`, `architecture/`, `testing/`, `operations/`, `security/`, `technical-debt/`, `discovery/`). Nothing from `verdicts/`, `approvals.jsonl`, `discovery-version.json`, `history/`, `validation-commands.json`, `project.yaml`, `decisions/` or `target-architecture.md` is present. The test at `test_s4c_write_paths.py:37-45` checks the exclusions by substring.

## Other agents

Developer, BA, bug, code-review, git-push-review and orchestrator have `write_paths: []` and no `write_files`, so `allowed` is empty and their JSON is unchanged. The orchestrator merge is safe because `setdefault("toolsSettings", {})` keeps `use_subagent`, and `test_orchestrator_keeps_its_subagent_settings_and_writes_nothing` covers it. Those agents still cannot write non-interactively; that is outside this change.

## Validation of write_files

The pattern `[A-Za-z0-9_.-]+(/[A-Za-z0-9_.-]+)*` excludes `* ? [ ] \ : ~ $`, leading and trailing slashes, empty segments and newlines. The `..` segment is rejected separately. `check_agents` runs before `kiro_agent` in `install_targets` (`aisdlc.py:192`), so no unchecked value reaches the emitter. The check does not require the agent to have a `write` or `edit` tool. That is harmless, because the grant only applies when the tool exists.

## Driver

The digest covers new text and old text of each edit and each created file, so a changed `aisdlc.py` or `architect-agent.md` invalidates the report. It does not cover the `init` output, and the report says so. `verify_staged` rejects renames, unplanned paths and unlisted protected files, and requires every planned file to be staged. It does not require the four installed copies to be staged, so a missing copy would pass, but the following `init --check` catches that. The abandon order (restore, clean the two new untracked files, switch, delete branch and tag) leaves no leftovers.

## Trial result

The `discovery check` failure is consistent with the cause given. `ledger-format.md` requires each fact's path to exist at its commit, and that needs git. The plain copy has no `.git`, and the copy included the untracked ledger. On clean main there is no ledger, so the apply run gets the "no ledger yet is fine" case. `baseline/` has no `s4c-fix-trial.log`, unlike the earlier stages (`s4b-clone-trial.log`). Save the trial output, and run `--repo <clone> --apply` as the earlier stages did, before the real apply.

</details>

<details>
<summary>File map</summary>

- `ai-sdlc-kit/scripts/s4c/s4c_lib.py`: the plan (two text substitutions in `aisdlc.py`, version and `write_files` for the architect, payload test).
- `ai-sdlc-kit/scripts/s4c/payload/ai-sdlc/scripts/tests/test_s4c_write_paths.py`: new test for the installed agent JSON and for `write_files` validation.
- `ai-sdlc-kit/scripts/s4c_fix.py`: driver, dry run, trial, apply.
- `ai-sdlc-kit/baseline/s4c-fix-dry-run.md`: dry-run report, digest `abe706ad4d64ce12`.

</details>
