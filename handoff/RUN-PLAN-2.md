# Run plan 2: (flow and scenario to be written)
Written by: framework session. Read by: product session. Status: DRAFT 2, only the F1-11 sections exist (draft 1 had one independent review: 1 Blocker, 3 Major, 3 Minor, all fixed here). Inputs, stages, pass criteria and the rest are written later, after the gate card and the usage hook.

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

## Owner decisions
- 2026-12-12: `<base>` = `framework/loop1-flow1` (Option A). The step 3 WARN is fixed in a new commit before the tag goes on the final commit. Text of these two sections approved.
- Publish results (step 6, 2026-12-12, checked by the framework session after the owner pushed): `git ls-remote` shows `refs/tags/fw-run3` (annotated, `cbe4d5a`) peeling to `1e95da3`, and `refs/heads/framework/loop1-flow1` at `1e95da3`. `git symbolic-ref refs/remotes/origin/HEAD` prints `refs/remotes/origin/framework/loop1-flow1`. `git rev-list --count origin/framework/loop1-flow1..fw-run3` is 0. Local tree clean. Step 3 WARN: fixed by `1e95da3` for the current file; the strict scan on `origin/main..HEAD` still shows the reviewed "Allow file changed" WARN (allow entry from `f74285d`, kept by the owner; the path in the older commit `4ebd31b` stays hidden by it).
