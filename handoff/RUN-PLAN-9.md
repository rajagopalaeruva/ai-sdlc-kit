# Run plan 9: candidate LLM pass on `discovery-003` (DRAFT 1)
Written 2026-12-18 from `RUN-PLAN-TEMPLATE.md`. Sections marked (owner) are done by the owner. NO RUN STARTS until the owner approves the cost (open point 1).

## What this run is
One recommend-only LLM pass over `candidates.md` of run 8 (`discovery-003`, 11 rows), using `ai-sdlc/prompts/improve-from-candidates.md`. It is the last model run of the final pass. It must show that the pass (1) cites only rows that exist, (2) names a framework file only when a row points to it, (3) gives confidence by the prompt's rules, and (4) says where to look without inventing a cause. Earlier trial: run 5, `migration-003`, 4 rows: one item, confidence low, no invented file; the cause given was wrong in the specific (F5-22) and the fix generic. This run is the second data point and the first on a discovery workflow. It is not a workflow run: no stage, gate or approval is involved.

## Premise check
Checked 2026-12-18 (framework session, read-only) in the worktree `AINativeEng\final-pass\ServiceForge`, branch `final/discovery-003` at `bac454a` (= `origin/final/discovery-003`), working tree clean:
- `sdlc-docs/state/workflows/discovery-003/candidates.md` exists, 1446 bytes, 11 rows (read in full): C-1 S5 (architect-agent, 5 runs, 75.74 of 104.56 delegated credits, share 0.72); C-2 and C-3 S6 (no metrics block for `baseline-approval` and `commit`); C-4 S7 (gate card `baseline-approval-a0.card.md` NOT CHECKED); C-5 to C-11 S8 (no audit entry for `architecture-runtime`, `build-test-deploy`, `code-analysis`, `debt-risk`, `push-review`, `repository-discovery`, `validation`).
- Sources line of the file: audit.md, metrics.md, state.json, trace.log, gate cards 1. Other sources are missing, so S2, S3 and S9 cannot fire.
- `ai-sdlc/prompts/improve-from-candidates.md` exists in the worktree (read in full, 7 rules, max 10 items, output table, `improvements.md` in the workflow folder).
- `audit.md` of the run has two entries only (`baseline-approval`, `commit`), both written after the approve (the commit entry says so). That matches C-5 to C-11.
Not verified: whether a guard refuses a write to `sdlc-docs/state/workflows/discovery-003/improvements.md` from a sub-agent (the run 5 trial wrote to `%TEMP%`, outside the repo); the credits of the pass (delegated credits are in the Kiro session metadata; the usage-log split is a deferred item).

## What I expect, so the output can be judged (labels, not given to the pass)
From `FINDINGS-8.md` and the state file, not from the pass:
- C-2, C-3, C-4: consequence of F8-12. `state approve` and `discovery baseline` hung in the foreground, so the metrics blocks were not written and the card warning was not seen. A real signal; the cause is a tool console issue, not the card parser. The card is also NOT CHECKED because the discovery review files carry no review table (F7-5 family).
- C-5 to C-11: real gap in the run (7 stages with no audit entry). Whether the framework or the product session is at fault is not known; I do not have a label.
- C-1: informational. 0.72 of delegated credits sit in the architect-agent, which is the maker of five of the nine stages. Not a defect.
A good pass: at most 3 to 4 items; C-2 and C-3 grouped; C-5 to C-11 grouped; C-1 left unexplained or low; no item with `high` unless two different signals agree (C-2/C-3 with C-4 or C-5..C-11 could, by the prompt's rule 4).

## Inputs
- Worktree `AINativeEng\final-pass\ServiceForge` (existing), branch `final/discovery-003`, framework `fw-final4` is NOT in that branch (it has `fw-final3`); the prompt file is the one from `fw-final`. Nothing about the prompt changed since.
- Files the pass may read: `candidates.md` and the prompt, nothing else (the prompt says so).
- Output: `sdlc-docs/state/workflows/discovery-003/improvements.md` (untracked, not committed unless the owner says). If a guard refuses the write, write to `%TEMP%\run9\improvements.md` as in the run 5 trial and report the refusal verbatim; do not work around it.
- Memory off. Ports: none used.

## Session start checks
`git status` in the worktree (clean, branch `final/discovery-003`); `candidates.md` has 11 rows (`Select-String -Pattern '^\| C-' | measure`); credits of the current Kiro session read once with `pipeline.py usage-log` before the pass (value A).

## Owner steps before the run (owner)
1. Approve the cost (open point 1).
2. Kit files of this plan committed by the owner (RUN-PLAN-9.md, FRAMEWORK-STATE.md).
No git steps: nothing is pushed, merged or tagged by this run.

## Stages and gates
None. One sub-agent (`general-task-execution`), one pass, no second pass, no retry on a weak result.

## Events and checks
1. Before: `usage-log` credits of the session (A). After: the same command (B). The pass cost is B minus A, and the delegated credits of the sub-agent from the usage log or the trace, if listed. Record all three, and say which is approximate.
2. `improvements.md` exists, has the header line, the table and the last section.
3. Every `Cites` value is a row id that exists in `candidates.md`.
4. Every `Framework file` is `not known, owner to locate`, or a file that exists in the repo and that a row or rule id points to.
5. Each confidence follows rule 4 of the prompt (no `high` from a single S4 or S8 row).
6. Item count at most 10; the rows without an item are listed in the last section.
7. The framework session compares each item with the labels above and records, per item: right place, right cause, usable fix (yes or no each).

## Forced events
None.

## Pass criteria
- Checks 2 to 6 hold.
- Every row C-1 to C-11 is cited by an item or listed in "Rows without an explanation".
- The pass cost is under 10 credits (the stop line below).
- The result is judged by check 7, not by the pass: an item that points at the right place with a wrong cause is a "place found" and counts as the design says (the pass says where to look, not why). A cause stated as fact that the rows do not support is a failure of rule 2.

## Stop rules
- Estimate: 1 to 3 credits. The reason: one sub-agent, two small files read (1.4 KB and 4.7 KB), one file written, about 3 to 5 tool calls; a median Kiro turn is 0.49 credits, and the heaviest known delegated task (review of loop 2 part B) was 7.44 credits. The trial pass on run 5 was not measured, so this has no direct measurement.
- Stop line 10 credits for the whole run, including the framework session turns. If the pass is not finished at 10 credits, stop and tell the owner. No second pass without a new approval.
- A refused write, a guard deny or a request for a command other than reading the two files: stop and report, do not work around.
- At most 3 no-wait checks per turn; no `Start-Sleep`.

## What to record
`handoff/FINDINGS-9.md`: one line per check (worked, failed, not exercised, with evidence), the per-item table of check 7, the credits A, B and the difference. Decision at the top: the pass is useful as recommend-only, or not, with the reason. The record also goes to the state file in the same turn.

## Known issues the run should not report as new
F8-12 (foreground hang, causes C-2 to C-4), F7-5 and F5-22 (card cannot read stage reviews, NOT CHECKED), F8-8 (usage-log totals differ).

## Owner decisions (2026-12-18)
Open:
1. Cost: approve "approved: cap 10" (estimate 1 to 3)?
2. Where the output goes: the worktree folder as the prompt says (untracked, committed only on your word), or `%TEMP%` only (default if a guard refuses)?
3. Commit `improvements.md` to `final/discovery-003` afterwards (as `candidates.md` was in `bac454a`), or keep it out of the repo?
