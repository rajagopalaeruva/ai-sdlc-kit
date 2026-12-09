# Wave 1.5 Kiro spike findings (2026-12-09)
Kiro CLI 3.10.0 (V3 engine), Windows, Builder ID login. Scratch project: `%TEMP%\kiro-spike` (outside the repo, rebuilt by every run). Harness: `spike/kiro_spike.py` (`--round2`, `--round3` for the follow-up probes). Raw output: `spike/results.json`, `results-2.json`, `results-3.json`. Every probe plants a codeword in one place and asks the agent for it, so a load is observed, not assumed. IDE behaviour was not tested; this is CLI only.

## Results
| # | Question | Result | Evidence |
|---|---|---|---|
| 1 | `file://` resources in a custom agent load into context | **Yes.** A single file and a glob (`file://pipeline/rules/**/*.md`) both load. | res-agent saw PELICAN-42 and HERON-7 without a tool call. |
| 2 | `skill://` resources load | **Partly.** Only the skill's name and description are in context. The body loads on demand when the agent reads `SKILL.md`. | res-agent did not see OTTER-3 from context; asked to use the skill, it read `SKILL.md` and returned OTTER-3. |
| 3 | A narrow `resources` list keeps other workspace files out of a checker's context | **No.** Root `AGENTS.md` and `always` steering in `.kiro/steering/` load for every agent, including one with `resources: []`. Read permission defaults to the whole workspace (`fs_read ./**`). | bare-agent saw PELICAN-42 and BADGER-1. |
| 4 | Manual steering, and `#[[file:...]]` in steering, from the CLI | **No.** `#manual` in a non-interactive prompt did not load `inclusion: manual` steering, and the `#[[file:ref.md]]` reference in it was not expanded. | FALCON-5 and LYNX-9 were never seen. |
| 5 | An agent can call another custom agent as a subagent (Q-L) | **Yes.** `use_subagent` with `availableAgents` / `trustedAgents` ran child-agent and returned its answer. | parent-agent reported HERON-7 from child-agent ("Spawning agent crew"). |
| 6 | A `preToolUse` shell hook with exit code 2 blocks the call | **Yes.** The call is blocked and the hook's stderr is shown to the model. The `execute_bash` matcher also matches the Windows shell tool (`execute_pwsh`), and `*` matches it. | Both hook agents: command did not run, "BLOCKED BY SPIKE HOOK" reported. |
| 7 | `toolsSettings.fs_write.allowedPaths` limits writes | **Yes, in non-interactive mode.** Writes inside the path are auto-approved; writes outside need approval, which non-interactive mode denies. In an interactive session the user would be asked, so this is not a hard block. | `pipeline/features/a.md` created; `outside.txt` denied. |
| 8 | `--trust-tools` with the V2 name `execute_bash` (or `*`) trusts the shell | **No.** The shell was still denied; only `--trust-all-tools` ran it. | hook_exit_2 and hook_exit_2_trusted probes. |

## Side effect that changes the design
On first load, kiro-cli rewrites V2-format agent files in `.kiro/agents/` to its V3 format in place, keeps a `.bak`, and adds `permissions.rules`, a `kiroUpgrade` fingerprint, and V3 tool names (`read`, `write`, `shell`). V2 hooks (`{"preToolUse": [...]}`) become a list with `trigger`, `matcher`, `action`. A drift test that compares `.kiro/agents/` with V2 output would therefore fail after every first run. `kiro-cli agent validate --path` accepts the V2 files our generator writes (exit 0) and rejects a malformed file (exit 1).

## Consequences for the kit
* **Q-L answered: yes.** Checker agents can be custom agents called from the orchestrator. No KADR is needed to revise the agent design before Wave 2.
* **Checker isolation is weaker than planned.** A checker always sees root `AGENTS.md` and `always` steering, and can read the whole workspace. The independence comes from a separate context (no maker reasoning), not from a closed file set. Keep `AGENTS.md` and `always` steering short and role-neutral, and put role material in agent resources or skills. Narrow the read rules (`permissions.rules` with `fs_read`) in Wave 8.
* **Skills are on-demand.** Anything a checker must always obey goes in a `file://` resource, not only in a skill.
* **Manual steering is not usable from the CLI.** Use agent `resources` or explicit file reads, not `#[[file:...]]`.
* **Generator change (proposed, before Wave 3 `init`):** emit the V3 format directly (V3 tool names, `permissions.rules`, V3 hook list), so the CLI does not rewrite the files and the drift test stays meaningful. Until then the drift test runs against `ai-sdlc/generated/`, never against `.kiro/agents/`.
* **Write limits are advisory interactively.** Hard enforcement of checker write paths stays with the guard hooks (exit code 2 works).
* **Non-interactive runs** need `--trust-all-tools` for shell. Use that only in scratch folders; in the repo, rely on interactive approval or the guard hook.

## Not tested
IDE behaviour, MCP, `skill://` from the IDE, hook exit codes other than 2, subagent resource isolation (child-agent may have read `r1.md` by tool rather than from context).
