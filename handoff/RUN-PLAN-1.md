# Run plan 1: feature flow

Written by: framework session. Read by: product session. Status: SKELETON, not ready to run.

## Inputs
- Framework tag: `fw-run1` (to be created by the owner after the merge).
- Workflow: `ai-sdlc/workflows/feature.yaml` (version to fill in once KADR-003 and KADR-007 are applied).
- Scenario: SLA tracking (owner may change). Scope, acceptance criteria: to fill in.
- Branch for the product change: to fill in.

## Expected gates (fill in from the workflow)
Planning, Design, Development, Testing, Review, Delivery (commit, PR, review, merge). One human approval at each stage.

## Pass criteria
- The workflow folder has `state.json`, `state.md`, `audit.md`, `metrics.md`, the spec, plan, design, tests, review.
- `traceability` is clean and `state check` passes.
- Delivery stage completes: commit, PR raised, PR reviewed, merge recorded.
- A rework after a spec change is counted and capped at 2 per target stage.
- One memory-retrieval check done and its result noted.

## Stop rules
Stop on a guard bypass, lost or corrupted state, a wrong gate result, or a missing stage. Log and continue on wording, cosmetic and tool-friction findings. At most 3 framework-fix loops for this flow.

## Known issues the run should not trip on (from the catalogue)
List the open ids that are accepted for this run. Fill in after the flow 1 fixes.
