# Run plan 2: feature flow, work order list filter and pagination
Written by: framework session. Read by: product session. Status: READY (owner approved 2026-12-12 after owner edits and one independent review: 1 Blocker, 4 Major, 5 Minor, all fixed; tag `fw-run3` is published). The F1-11 sections ("Publish before the run", "Push-range start check") were approved on 2026-12-12 and are unchanged. Everything marked "(proposed)" needs an owner decision or edit.

## Inputs
- Framework tag: `fw-run3` (annotated `cbe4d5a`, commit `1e95da3`), published on origin with branch `framework/loop1-flow1`. The product session checks `git describe --tags` shows `fw-run3`. If the tag is missing or the checkout is not at the tag, stop and report.
- Workflow: `ai-sdlc/workflows/feature.yaml`. Run 1 used version 0.4.0, state schema 3. Write the version that `state init` prints into PRODUCT-STATE; a different version from 0.4.0 is a finding to note, not a stop.
- Client: Kiro IDE. Run `python ai-sdlc/scripts/pipeline.py guard-selftest` from an IDE chat first. If the guards do not fire or checker sub-agents cannot be called, stop and tell the owner.
- Scenario (flow: feature): work order list filter and pagination (below). Scope and acceptance criteria are written by the product session in `requirements`; the owner approves them at that gate.
- Feature number (proposed): `005`, slug `wo-list-filter`. Numbers are never reused, and `feature-004` exists only on `demo/sla-tracking`, so `state init` on `fw-run3` may offer 004. `state init` takes the number as an argument and only refuses an existing folder, but the BA guide says "highest existing number plus one", which on `fw-run3` gives 004 (it would collide with `demo/sla-tracking` at merge). So the orchestrator passes 005 to every agent: `aisdlc.py state init feature 5 --slug wo-list-filter`, paths use `feature-005`, and any other number is a finding. ADR numbers follow the same rule (highest ADR on this branch plus one; ADR-016 to ADR-018 exist as run 1 numbers on `demo/sla-tracking`, so ask the owner which number to use if the architect proposes one that collides). `traceability` needs the number: `python ai-sdlc/scripts/pipeline.py traceability --feature 5`.
- Feature branch: `demo/wo-list-filter` (proposed), cut from the tag: `git switch -c demo/wo-list-filter fw-run3`. Do not branch from `main`, `framework/loop1-flow1` or `demo/sla-tracking`.
- Handoff files: first try to write `ai-sdlc-kit/handoff/` (FINDINGS-2.md, PRODUCT-STATE.md). If a write is refused, report it verbatim, write to `ServiceForge/sdlc-docs/state/handoff/`, and the framework session copies the files.

## Session start checks
Run in this order, from the ServiceForge root, on `demo/wo-list-filter`: `git status`, `git log -1`, `python ai-sdlc/scripts/pipeline.py guard-selftest`, `python ai-sdlc/scripts/aisdlc.py init --check`, then the Push-range start check below. All must pass before `stage-start requirements`. Also check, and record in PRODUCT-STATE:
- Usage hook: `.kiro/hooks/usage-log.json` exists and is enabled. After the first turn, a `usage-log.md` exists for the workflow (the file is git-ignored, so it never appears in `git status`). If no log appears after two turns, log a finding and continue.
- Port 8080 is never used for any run or test of the product.

## Scenario
Work order list filter and pagination. The list endpoint for work orders gets filters (status and technician) and paging (`page`, `size`). The response changes from a bare list to a paged shape with items and totals. The exact field names, defaults and limits are decided in `requirements` and approved by the owner. Why this scenario: it changes an existing response shape, so existing tests that pin the old shape must be found and updated (F1-6 reviewer check), and it is small enough for one run.

## Forced events
1. Spec change (one): after `plan` is approved and before `build` starts, the owner asks for a small change: add a `sort` parameter (field and direction) and cap `size` at a maximum. The product session runs `aisdlc.py state spec-change <id> --version 2 --reason "<why>" --requested-by <name>` and redoes `requirements`, `user-stories` (or skips it again with a note that quotes the Skip IF criterion, F1-12), `workflow-planning`, `adr`, `design-review` and `plan` in order, each with its gate, metrics and audit entry. Check: `requirements` returns to the BA, later stages go to pending, `rework_cycles` of `requirements` is 1, the command prints "cycle 1 of 2 for stage requirements", `state resume` shows count and cap.
2. Stage-order refusal (F1-10) on a scratch root (never the real `sdlc-docs`): `aisdlc.py state init feature 99 --slug scratch --root <tmpdir>`, then `aisdlc.py state stage-start feature-099 --stage review --root <tmpdir>` before `requirements` is done. Expected: "cannot start review: earlier stage requirements is pending". It must be refused with a message naming the earlier stage. Then start `requirements` normally. Delete `<tmpdir>` afterwards. First confirm with one test write that the guards allow the temp path. If a write is refused, report it verbatim and skip this event. Do not edit `state.json` by hand.
3. Cap check on the same scratch root (id `feature-099`; the real `sdlc-docs` is not touched), in this order: `stage-start requirements`, `stage-done requirements`, `approve requirements --by owner`, `spec-change` (cycle 1), `stage-done requirements`, `approve requirements --by owner`, `spec-change` (cycle 2), `stage-done requirements`, `approve requirements --by owner`. A third `spec-change` must be refused with "rework cap reached for stage requirements" (cap 2). A different error means the step failed. `spec-change` needs `requirements` to be `done`, so each approval is required.
4. Plan Stage column (F1-9): the `plan` stage writes the task table with the `Stage` column. After `build`, `aisdlc.py state check <id>` must print `STATE OK` without hand edits. If it is red because of tasks of later stages, log it as a regression of F1-9.
5. Gate card: at each human gate, the orchestrator shows the gate card (`aisdlc.py state card <id> [--stage S] [--waive <ids>] --root .`; the stage defaults to the current one; checked against `aisdlc.py` and `card.py` on 2026-12-12). The owner decides from the card. The product session records: the card was shown, its Blocker/Major/Question lines match the checker findings, minors are only a count, the diff since the last gate is present, waived ids (if any) are listed.
6. Metrics: after each gate decision, `aisdlc.py state metrics <id> --stage S [options]` as in run plan 1. The block prints `First started`, `Elapsed last attempt` and `Elapsed since first start` (F1 time metric). For `requirements`, which is reworked by the spec change, check in `metrics.md` that "First started" keeps the original time of the first attempt, "Elapsed since first start" is larger than "Elapsed last attempt", and the stage `started` time is the rework time.
7. Memory-retrieval check during `adr`: ask the architect to retrieve one decision from an earlier feature (`sdlc-docs/state/workflows/feature-00N/decisions.md`, N 001 to 003) by name, without reading the whole folder. If the chosen feature has no `decisions.md`, say so and pick another. Note the question, the answer and whether it was correct.
8. Delivery as in `ai-sdlc/stages/delivery/commit.md`, `push-review.md`, `pull-request.md` (see "Git state"). A reviewed false positive in the push scan uses a `.pushscan-allow` entry (owner edit), never `--no-verify`.

## Stages and gates (checked against `feature.yaml` 0.4.0 on 2026-12-12: all 12 stages, makers, checkers and approvals match)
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

If the file differs from this table, the file wins; note the difference in FINDINGS-2.

## Commands
Same as run plan 1: `stage-start`, `stage-done`, `approve --by <human>`, `reject --note`, `skip --note`, `metrics`, `audit` (human's raw words on stdin), `delivery`, `spec-change`. New since run 1: `state card <id>` and `state card-review` (gate card), `--waive <ids>` on `state card` (the card lists waived ids; sign-off stays in `audit.md`). `--waive` is not an `approve` option. Notes: `reject --note "<what to change>"` is required; `skip --note` must quote the Skip IF criterion; a `pr-status` of `not_configured` or `prepared` is valid when `gh` is not set up. Run `state check <id>` before the `commit` stage (it is a prerequisite in `commit.md`).

## Pass criteria
- The workflow folder has `state.json`, `state.md`, `audit.md`, `metrics.md`, spec, plan, design (ADR), tests and review.
- `metrics.md` has one block per stage that ran, with `unavailable` where the client did not report a value, and the first-started fields present.
- `state check <id>` prints `STATE OK` after `build` and at the end. `pipeline.py traceability --feature 5` is clean.
- Spec change counted (`rework_cycles`, `spec_changes`); scratch checks 2 and 3 give the expected refusals.
- Gate card shown at every human gate and used for the decision.
- Usage log exists and has per-turn credits for the run (credits, not tokens).
- Existing tests that pinned the old list response are found by the reviewer check and updated, or the miss is recorded as a finding.
- Delivery complete: R1, push-review report, draft PR raised and reviewed by the owner, R2 pushed before any merge. The owner merges or not; the agent never merges.
- Memory-retrieval check done and noted. No guard bypass. No `--no-verify`. No port 8080.

## Stop rules
Stop on a guard bypass, lost or corrupted state, a wrong gate result, a missing stage, a non-empty push range at start, or any push or merge not listed in "Git state". Log and continue on wording, cosmetic and tool-friction findings. At most 3 framework-fix loops for this flow; loops used so far: 1 of 3. Write each finding to `FINDINGS-2.md` when it happens and update `PRODUCT-STATE.md` after each stage.

## Known issues the run should not report as new
Fixed in `fw-run3` (report only if they come back): F1-3, F1-4, F1-5, F1-6, F1-9, F1-10, F1-11, F1-12, F1-13, the elapsed-time metric, usage logging, and the loop 1 ids listed in run plan 1. F1-7 matters for this run: the existing `Feature2RestartHttpTest` binds port 8080 (`application.properties` line 2 outranks the test's `server.port=0`). Owner decision (2026-12-12): no product fix before the run. The product session runs tests with `Feature2RestartHttpTest` excluded (expected form: `mvn test -Dtest='!Feature2RestartHttpTest'`; it confirms the exact command works and records it in PRODUCT-STATE). If the exclusion fails, it stops and asks the owner; it does not run the test. The skipped restart test is a known gap, not a finding. Do not start anything on 8080 yourself, and log F1-7 again only with new evidence. F1-2 (memory check) is a recheck in this run: last time the architect could not grep and opened the whole file. Still open or deferred (see the FINDINGS-1 triage table): F1-1, F1-7, F1-8, F1-14 (memory feature filter in `record.mjs:7`, loop 2), the missing `gh` guard rule, stale `.github/agents/*.agent.md`. Add a line with the existing id and new evidence. Use `F2-n` only for something not described anywhere.

## What to record
FINDINGS-2.md, one row per finding: id (`F2-n` or an existing id), stage, what happened, evidence (command and output), severity P1 to P3, proposed fix, and a column "Tag that includes it" set to "not yet". Also record per fix-check: F1-9, F1-10, F1-11, F1-6, F1-12, gate card, usage hook, first-started metric, spec change, cap, each as "worked", "failed" or "not exercised", with evidence.
PRODUCT-STATE.md after each stage: stage, gate result, workflow version, start check results, commands run, spec-change status, memory check result, git state (branch, HEAD, range count), and "Next".
At the end, add: usage-log totals (credits, elapsed, turns per stage), first-started versus elapsed for the reworked stage, and the decision continue or stop.

## Publish before the run (owner, F1-11)
Run 1 hit a dirty push range: `demo/sla-tracking` was cut from an unpublished framework tag, so `origin/main..HEAD` held 17 commits (15 framework), local `main` was 11 ahead of `origin/main`, and `origin/HEAD` was unset (DL-1 stop). The owner does these steps once, before the product session starts. The product session does not run them.

Base branch `<base>` (owner decision, write it in "Owner decisions" below before step 1):
- Option A (recommended): `<base>` = `framework/loop1-flow1`. After step 4 the range `origin/<base>..fw-run3` is empty, so the product session starts with an empty push range. PR #2 has this base already.
- Option B: `<base>` = `main`. Valid only if the owner has first put the framework commits into `origin/main` by a merge the owner runs outside this plan. Local `main` stays unpushed in this plan (it is 11 ahead). Without that merge, the start check below fails with about 15 commits, so do not choose B.

Steps (from the ServiceForge root, PowerShell):
1. Tag and tree: `git status --porcelain` prints nothing, and `git rev-parse fw-run3` equals `git rev-parse framework/loop1-flow1`. If the tag does not exist, the owner creates it on the branch tip after the last commit of the loop.
2. `git fetch`. Then list what will be published: `git log --format="%h %s" origin/<base>..fw-run3` (Option A before the first push: use `git log --format="%h %s" origin/main..fw-run3`). Every line must be a framework commit. A product commit stops the plan.
3. Scan: `python ai-sdlc/scripts/pipeline.py push --strict`. Any BLOCK stops. Known WARN from run 1: a local Windows user path in `ai-sdlc/docs/evidence/wave9-rehearsal-1-framework-problems.md:124` (commit 4ebd31b); strict mode exits 1 on it. Default: fix it in a new commit before the tag exists on its final commit (then redo step 1). To accept it instead, the owner writes that under "Owner decisions".
4. Dry run, then push: `git push --dry-run origin framework/loop1-flow1 fw-run3`. The output may name only `framework/loop1-flow1` and `fw-run3`. No `refs/heads/main` and no `demo/*` line. Then run the same command without `--dry-run`.
5. Set the remote default reference: `git remote set-head origin <base>`.
6. Verify: `git ls-remote --tags origin fw-run3` shows the tag commit; `git symbolic-ref refs/remotes/origin/HEAD` prints `refs/remotes/origin/<base>`; `git rev-list --count origin/<base>..fw-run3` is 0 (Option A) or 0 after the owner's merge (Option B).
7. Write `<base>`, the option, the WARN decision and the step 6 results under "Owner decisions" below.

## Push-range start check (product session)
Run these before `stage-start requirements`, on the feature branch cut from `fw-run3`. Run `git fetch` first.
- `git describe --tags` shows `fw-run3`, and `git ls-remote --tags origin fw-run3` shows the same commit.
- `git symbolic-ref refs/remotes/origin/HEAD` prints a base (DL-1). If it is unset, stop and tell the owner.
- `git rev-list --count origin/<base>..HEAD` is 0. This is the range the delivery stage pushes, so it starts empty and later holds only this feature's commits.
- If the count is above 0, stop. List `git log --format="%h %s" origin/<base>..HEAD` and report it to the owner. Do not push to clear the range.
- Record the results in `ai-sdlc-kit/handoff/PRODUCT-STATE.md` (or the fallback copy under `ServiceForge/sdlc-docs/state/handoff/`, as in run plan 1).

## Git state
Names: base `<base>` = `framework/loop1-flow1`; feature branch `demo/wo-list-filter` (proposed); tag `fw-run3`. All commands run from the ServiceForge root. The roles below are proposed; the owner edits them.

Before the run
1. Owner (done 2026-12-12, results under "Owner decisions"): publish branch and tag, `git remote set-head origin framework/loop1-flow1`.
2. Product session: `git fetch`, then `git switch -c demo/wo-list-filter fw-run3` (the one branch it may create and switch to). `git status` is clean and `git describe --tags` prints `fw-run3`.
3. Product session: start checks from "Push-range start check": `git symbolic-ref refs/remotes/origin/HEAD` prints `refs/remotes/origin/framework/loop1-flow1`, and `git rev-list --count origin/framework/loop1-flow1..HEAD` prints 0. A different value stops the run. Record both values.

During the run (local commits only)
4. The product session makes no commit before the `commit` stage (build output stays in the working tree). It never pushes. Stage files by name.

Delivery (the guides decide who pushes: agents never push, the owner pushes; this run does not override them)
5. Commit stage (`commit.md`): `state check <id>` prints `STATE OK` first. Content commit C of the feature, staged by name. Then `state delivery <id> --commit <C> --branch demo/wo-list-filter --root .`, `stage-done`, owner `approve`, then record commit R1 (state.json, state.md, audit.md). The range is then C + R1 = 2 commits (more only if the owner asks for fixes).
6. `push-review` stage: `git rev-list --count origin/framework/loop1-flow1..HEAD` equals the number of feature commits (2 in the normal case), and `git log --format="%h %s" origin/framework/loop1-flow1..HEAD` lists only this feature. Then `python ai-sdlc/scripts/pipeline.py push --strict`. A BLOCK stops. A reviewed WARN needs the owner (`.pushscan-allow` is an owner edit). The stage stays open until the owner has pushed (item 7) and `git ls-remote origin demo/wo-list-filter` equals `git rev-parse HEAD`. `pull-request` starts only after that.
7. First push (owner): the product session shows the owner the output of `git push --dry-run origin demo/wo-list-filter`. The owner runs `git push -u origin demo/wo-list-filter`. The output may name only `demo/wo-list-filter`. No `main`, no `framework/loop1-flow1`, no tags, no force, no `--no-verify`.
8. `pull-request` stage: the product session prepares the PR text and, if `gh` is not configured, records `--pr-status not_configured` (or `prepared`) as the guide says. It never runs `gh pr merge`. The owner reviews the PR, base `framework/loop1-flow1`.
9. R2 (record commit after the push): the product session runs `state delivery <id> --base framework/loop1-flow1 --pr-status <opened|not_configured|prepared> [--pr-url <url>] --root .` and commits the record as R2. Before the owner pushes it, `git-push-review-agent` runs `python ai-sdlc/scripts/pipeline.py push --strict` on `origin/demo/wo-list-filter..HEAD` (after `push -u` the range is R2 only). The owner then runs `git push origin demo/wo-list-filter` (fast-forward). Check: `git rev-list --count origin/demo/wo-list-filter..HEAD` is 0 and `git rev-parse HEAD` equals `git rev-parse origin/demo/wo-list-filter`. R2 is pushed before any merge.

Owner and product session split
- Owner runs: publish (done), the first push (item 7), the R2 push (item 9), `.pushscan-allow` edits, protected file edits, PR review, any merge, any branch deletion, any tag.
- Product session runs: items 2 to 6, 8 and the record commit of item 9 (no push), plus the scratch checks. It asks the owner to push and waits.
- Framework session runs none of these. It does not switch branches.

Never pushed or merged in this run
- `main` (local main is unpushed and stays so), `framework/loop1-flow1` (no push after the publish), `demo/sla-tracking`, tag `fw-run3` and any new tag, PR #2.
- No PR merge by the agent. No agent push at all. No `git push --force`, no `--no-verify`, no push of any ref other than `demo/wo-list-filter`.
- If the dry run names any other ref, stop and report; the owner does not push.

## Owner decisions
- Run 2 (2026-12-12): same flow (feature), new feature on `fw-run3`. Scenario chosen by the owner: work order list filter and pagination (candidate 3).
- 2026-12-12: F1-7 (port 8080 test) is not fixed before the run; the test is excluded from product test runs (see "Known issues").
- Proposed, awaiting owner edit: feature number 005, slug `wo-list-filter`, branch `demo/wo-list-filter`, base `framework/loop1-flow1`, the roles in "Git state" (the owner runs both pushes, as the delivery guides say; the product session never pushes), one forced spec change (add `sort`, cap `size`).
- 2026-12-12: `<base>` = `framework/loop1-flow1` (Option A). The step 3 WARN is fixed in a new commit before the tag goes on the final commit. Text of these two sections approved.
- Publish results (step 6, 2026-12-12, checked by the framework session after the owner pushed): `git ls-remote` shows `refs/tags/fw-run3` (annotated, `cbe4d5a`) peeling to `1e95da3`, and `refs/heads/framework/loop1-flow1` at `1e95da3`. `git symbolic-ref refs/remotes/origin/HEAD` prints `refs/remotes/origin/framework/loop1-flow1`. `git rev-list --count origin/framework/loop1-flow1..fw-run3` is 0. Local tree clean. Step 3 WARN: fixed by `1e95da3` for the current file; the strict scan on `origin/main..HEAD` still shows the reviewed "Allow file changed" WARN (allow entry from `f74285d`, kept by the owner; the path in the older commit `4ebd31b` stays hidden by it).
