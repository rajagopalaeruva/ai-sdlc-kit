# Run plan 1: feature flow
Written by: framework session. Read by: product session. Status: READY (owner approved 2026-12-10; tag `fw-run2` exists on `faa45f6`).

## Inputs
- Framework tag: `fw-run2` (there is no `fw-run1`). The owner creates it on the framework branch tip after the last loop 1 commit. Branch `framework/loop1-flow1`; `faa45f6` was the tip when this was written and is informational, the tag is authoritative. Before starting, the product session checks that `git describe --tags` shows `fw-run2`. If the tag is missing or the checkout is not at the tag, it stops and reports.
- Workflow: `ai-sdlc/workflows/feature.yaml`, version 0.4.0, state schema version 3.
- Scenario: SLA tracking (a work order shows its SLA deadline and a breached flag). Scope and acceptance criteria: the product session writes them in `requirements`, the owner approves them at that gate.
- Branch for the product change: `demo/sla-tracking`, created from the tag with `git switch -c demo/sla-tracking fw-run2` (owner decision 2026-12-10, see the last section). `main` lacks the loop 1 fixes, so do not branch from it.
- Client: Kiro IDE. First run `python ai-sdlc/scripts/pipeline.py guard-selftest` from an IDE chat. If the guards do not fire there, or checker sub-agents cannot be called, stop and tell the owner (switch to kiro-cli).

## Session start checks
`git status`, `git log -1`, `python ai-sdlc/scripts/pipeline.py guard-selftest`, `python ai-sdlc/scripts/aisdlc.py init --check`. All must pass before the run starts.

## Stages and gates (from `feature.yaml` 0.4.0)
| Stage | Maker | Checker | Human approval |
|---|---|---|---|
| requirements | ba-agent | reviewer-agent | yes |
| user-stories (conditional) | ba-agent | reviewer-agent | no |
| workflow-planning | architect-agent | reviewer-agent | yes |
| adr | architect-agent | reviewer-agent | no |
| design-review | reviewer-agent | none | yes |
| plan | architect-agent | reviewer-agent | yes |
| build | developer-agent | reviewer-agent | no |
| test | tester-agent | none | yes |
| review | code-review-agent | none | yes |
| commit | developer-agent | none | yes |
| push-review | git-push-review-agent | none | no |
| pull-request | developer-agent | none | yes |

Delivery (KADR-003): follow `ai-sdlc/stages/delivery/commit.md`, `push-review.md` and `pull-request.md`. They define the record commits R1 (before the push) and R2 (after it) and the `state delivery` calls. The merge is a human action outside the workflow. The agent never merges.

## Commands (all from the ServiceForge root, `--root .` where the guide says so)
- Stage flow: `aisdlc.py state stage-start <id>`, `state stage-done <id>`, `state approve <id> --by <human>`, `state reject <id> --note "<what to change>"`. A skipped conditional stage (`user-stories`): `state skip <id> --note "<reason>"` (a note is required).
- Metrics, after each gate decision: `aisdlc.py state metrics <id> --stage S [--tokens-in N --tokens-out N --files-searched N --files-opened N --files-changed N --index-status T --verify "cmd = result"]`. Omit what the client did not report; the file then says `unavailable`.
- Audit: `aisdlc.py state audit <id> --stage S --user-input-file - --response T --context T`, the human's raw words on stdin.
- Delivery: `state delivery <id> --commit <hash> --branch <branch> --root .` in the commit stage (R1), then `state delivery <id> --base <base> --pr-status <opened|not_configured|prepared> [--pr-url <url>] --root .` in the pull-request stage (`opened` needs a URL).
- `<n>` is the next unused feature number (004 on the current tree; numbers are never reused). `traceability` needs it: for `feature-004` run `python ai-sdlc/scripts/pipeline.py traceability --feature 4`.

## Steps the run must exercise
1. Create the workflow with `aisdlc.py state init feature <n> --slug <slug>`. Run every stage in order, write a metrics block after each gate decision, and append audit entries.
2. Spec change: after `plan` is approved and before `build` starts, the owner asks for one small change to the spec. Run `aisdlc.py state spec-change <id> --version 2 --reason "<why>" --requested-by <name>`. Afterwards redo `requirements`, `user-stories` (or skip it again with a note), `workflow-planning`, `adr`, `design-review` and `plan` in order, each with its gate, metrics and audit entry. Check that `requirements` returns to the BA, later stages go to pending, `rework_cycles` of `requirements` is 1 and the command prints "cycle 1 of 2 for stage requirements" and `state resume` shows the count and the cap.
3. Cap check on a scratch root, never the real `sdlc-docs`: `aisdlc.py state init feature 99 --slug scratch --root <tmpdir>`, then drive it with the real commands in this order: `stage-start requirements`, `stage-done requirements`, `approve requirements --by owner`, `spec-change` (cycle 1), `stage-done requirements`, `approve requirements --by owner`, `spec-change` (cycle 2), `stage-done requirements`, `approve requirements --by owner`. `spec-change` needs `requirements` to be `done`, so each approval is required, and `stage-start` is used only once. A third `spec-change` must be refused with the cap message ("rework cap reached for stage requirements", cap 2). A different error means the step failed. Delete `<tmpdir>` afterwards. First confirm with `guard-selftest` and one test write that the guards allow the temp path. If a write is refused, report it verbatim as a finding and skip this step. Do not edit `state.json` by hand.
4. Delivery as in the guides. A push that hits a reviewed false positive uses a `.pushscan-allow` entry, never `--no-verify`. Editing `.pushscan-allow` asks the human first.
5. Memory-retrieval check: during `adr` ask the architect to retrieve one decision from the earlier features (`sdlc-docs/state/workflows/feature-00N/decisions.md`, N from 001 to 003) by name, without reading the whole folder. If no `decisions.md` exists for the feature you pick, say so and pick another. Note the question, the answer and whether it was correct.

## Pass criteria
- The workflow folder has `state.json`, `state.md`, `audit.md`, `metrics.md`, the spec, plan, design (ADR), tests and review.
- `metrics.md` has one block per stage that ran. Values that were not reported say `unavailable`.
- `aisdlc.py state check <id>` prints `STATE OK`. `pipeline.py traceability --feature <N>` is clean.
- Delivery stages complete: commit (R1), push-review report, PR raised and reviewed by the human, record commit R2 as the guides describe, pushed before any merge. The human merges.
- The spec change is counted (`rework_cycles`, `spec_changes`) and the cap of 2 per target stage holds.
- The memory-retrieval check is done and its result is noted in `FINDINGS-1.md`.
- No guard bypass. No `--no-verify`.

## Stop rules
Stop on a guard bypass, lost or corrupted state, a wrong gate result, or a missing stage. Log and continue on wording, cosmetic and tool-friction findings. At most 3 framework-fix loops for this flow, then the owner decides. Write each finding to `FINDINGS-1.md` when it happens and update `PRODUCT-STATE.md` after each stage.

## Known issues the run should not report as new
Closed by loop 1 (report only if they come back): WF-1, WF-2, WF-5, ST-1 and ST-2 (in part), ST-3, ST-6, DL-1, DL-2, DL-4, DL-5, DL-6, GD-1, GD-2, GD-3, GD-8, TL-1, OP-3. DL-3 is reduced, not closed.
Still open (the catalogue is `ServiceForge/ai-sdlc/docs/evidence/wave9-rehearsal-1-framework-problems.md`): every other id there. If the run hits one, add a line with the existing id and any new evidence. Give a new id (`F1-n`) only for something the catalogue does not describe.
Also open, not scheduled: no guard rule for `gh pr create` and `gh pr merge` (no guard blocks them; `pull-request.md` forbids the agent from running them, so the human watches the PR step); `.github/agents/*.agent.md` are stale copies that `init` does not generate (ignore them).

## Owner decisions (2026-12-10)
- Tag `fw-run2`, scenario SLA tracking, branch `demo/sla-tracking` created from `fw-run2` (not from `main`, which lacks the loop 1 fixes). The product session may create and switch to this one branch.
- The run forces one spec change (steps 2 and 3).
- Handoff files: the product session first tries to write `ai-sdlc-kit/handoff/` (FINDINGS-1.md, PRODUCT-STATE.md). If a write is refused, it reports the refusal verbatim, writes to `ServiceForge/sdlc-docs/state/handoff/` instead, and the framework session copies the files.
