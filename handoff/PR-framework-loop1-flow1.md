<!-- PR title: AI SDLC framework: loop 1 and 2 fixes, discovery and migration workflows, memory pipeline, run trace and candidate finder -->
<!-- This file is the PR body only (gh pr create --body-file). Written 2026-12-16 from main..framework/loop1-flow1 at 4c7fbab. -->
### What this is
All framework work done on `framework/loop1-flow1` (26 commits, 158 files, +9,909 and -258 lines against the local `main` `df74da0`, 2026-12-11 to 2026-12-16; against the GitHub `main` `c14e887` the diff is 37 commits, 161 files, +11,086 and -289, because the local `main` was 11 commits ahead of it). It is a fast-forward of `main` with no conflicts. The product code under `backend/` and `frontend/` is not touched. The `.claude/` and `.kiro/` copies in the diff are generated from `ai-sdlc/` by `aisdlc.py init`.

### Changes by area
1. **Delivery, guards and state (KADR-003, 006, 007).**
   - Delivery stages (commit, push-review, pull-request) and a delivery record.
   - `.pushscan-allow` protection and a self-test check.
   - A rework cap of 2 per target stage, plus a `state spec-change` command.
   - A metrics writer.
2. **Fix loops 1 and 2 (F1-3 to F1-13, F3-19, F3-20 and others).**
   - Gate card by header name, a state card, `--waive`, and approve verifies tasks.
   - A usage-log Stop hook and `pipeline.py usage-log`.
   - Checkpoint warning, ADR scan, Kiro search tools.
   - Evidence tools, plus gate, state and credit fixes.
3. **Discovery (flow 2) and migration (flow 3).**
   - Discovery impact default, `scan --refresh` keeps ids of unchanged facts, and a verdict file name.
   - Migration workflow 0.3.0 with its state type and stage guides.
   - Cutover guide with the record commit R3.
   - `migration check-config` (F5-9, F5-18, F5-23), plus a `-q` warning on `discovery run-commands`.
4. **Memory pipeline.**
   - Audit-log memory kind and a retrieval log.
   - Rules rank above bug records (episode adjustment -0.10).
   - `design-check`, a golden-set runner, brief disclosure with `show`, and a scripted round trip.
   - `pipeline.py memory-brief`, with the orchestrator pasting its output into the architect's prompt. `design-check` I2 now passes, and the architect prompt uses a passed block.
   - `score_arm.py` for the with/without experiment.
   - **Behaviour change:** `query` and `golden` now print brief lines by default. `--full` gives the old format. The library default in `core.mjs` is unchanged.
5. **Run trace (group G items 3 to 5).** Stage, git-fact and sub-agent events, and a trace summary in `metrics.md`.
6. **Candidate finder.** `pipeline.py candidates <workflow>` builds `candidates.md` from state, audit, metrics, gates, trace and the retrieval log. It adds a replay check on runs 1 to 5 and the `improve-from-candidates` prompt. It is recommend-only.

### Tests
- Python: 762 tests, 1 skipped (`python -m unittest discover -s tests` from `ai-sdlc/scripts`, about 260 s).
- Node: 248 tests, 247 passed, 1 skipped (`node --test test/` in `ai-sdlc/tools/memory_pipeline`).
- `aisdlc.py init --check` is clean (the generated copies match their sources).
- Live `design-check`: 10 pass, 1 warn, 1 info, 1 skip, 0 fail.

### Memory with/without experiment (one run per arm, stopped by owner choice)
- **Setup:** SLA spec v3.0, architect stage only, the same frozen store and as-of date.
- **Result:** the architect already finds the relevant ADRs by file search. As shipped, injection added nothing measurable on this spec.
- **Numbers:**
  - OFF: 10.71 credits, recall 0.333.
  - ON: 9.80 credits, recall 0.167. The block held 2 of the 6 checklist records.
  - A wide variant (20 candidates, 800 tokens) did not help on the golden set.
- **Brief default:** the golden set supports it. Tune recall is 0.778 against 0.528, and hold-out G10 is 1.00 against 0.33.
- **Not claimed:** that memory never helps.
- **Full record:** `ai-sdlc-kit/handoff/MEMORY-EXPERIMENT-PLAN.md`, section 13.

### Notes for the reviewer
- The golden runner reads `sdlc-docs/memory/config/golden-set.json`. That file is the owner's config, in a separate commit and not in this PR.
- The tags `fw-run8`, `fw-run9` and `fw-exp1` and the branch `exp/memory-arch` are not in this PR. The experiment inputs are the tag `fw-exp1` and the frozen store outside the repo.
