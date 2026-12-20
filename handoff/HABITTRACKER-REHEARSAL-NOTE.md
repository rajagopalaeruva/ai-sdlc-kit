# HabitTracker install rehearsal (step 1, no credits, DRAFT 1, 2026-12-20)
Task 9 of `TASKS.md`. Repo: `AINativeEng\codebase\HabitTracker` (own git, branch `main`). Stack: Python 3.13 with FastAPI managed by `uv`, React 18 with Vite and Vitest, Playwright. Framework installed from the tags `fw-final9` and then `fw-final10` by `ServiceForge/ai-sdlc/docs/INSTALL.md`. No model run, no credits.

## 1. What worked
- Install from a tag with `git archive -o` and `tar -xf`; `init --new`; filling `project.yaml`; `init --check`, `stages`, `workflows`, `policy`, `scopes --check` (P-1), `migration check-config`, `guard-selftest` all passed.
- `discovery scan` read `requirements.txt` and later `pyproject.toml` (P-3). `state init`, `stage-start`, `check`, `resume`; `pipeline.py status` with no spec prints its message.
- Update from `fw-final9` to `fw-final10` by INSTALL section 7: the rehearsal workflow survived (`state check` OK, same checkpoint), `git status` showed only the release's files.
- `project detect` printed the same configuration I had written by hand, including `uv run pytest`; `uv` runs with no virtual environment on PATH.
- `discovery run-commands` ran all four commands (backend 1 test, Playwright 1 test, Vitest 1 test, build) with exit 0.

## 2. Findings
| Id | Sev | What | Status |
|---|---|---|---|
| R-1 | P2 | `run-commands` recorded NO test counts for any command, silently. Cause: `count` needs the named groups `tests`, `failures` and `skipped` (`COUNT_GROUPS`); the `init --new` template, `ARCHITECTURE.md` and `project detect` (all mine, `fw-final9` and `fw-final10`) said "first group" and proposed unnamed patterns. | Fixed in `fw-final11` (uncommitted when written): `check-config` warns on a missing group and errors on an invalid regex; template and docs corrected; `detect` proposes a `count` for Maven only. |
| R-2 | P3 | The recorded output tail held ANSI colour codes (Vitest, Vite). | Fixed in `fw-final11`: commands run with `NO_COLOR=1`, `FORCE_COLOR` removed. |
| R-3 | P3 | INSTALL did not say that `python` in `validation_commands` comes from PATH (a venv project needs its venv active). | Text added in `fw-final10`; moot with `uv run`. |
| R-4 | P3 | `config/product-exclusions.txt` holds the framework's own exemptions and the project's; a release changed it, yet INSTALL lists it as "yours". | Open (design): split it, or tell the user to merge by `git diff`. |
| R-5 | P3 | One regex cannot give all three counts for pytest, Vitest or Playwright (their summary lines vary: "2 passed, 1 failed"). Totals are therefore recorded for Maven only. | Open (design): accept partial counts (tests required, the others optional) or leave it. |
| R-6 | P3 | `discovery scan` lists no frameworks for `e2e/package.json` and the dev tools (only React and Angular are named). | Open, minor. |
| R-7 | note | Environment, not framework: the Playwright browser download for an old pinned version stalled (fixed by using the current release); Vite bound `localhost` and Playwright's check on `127.0.0.1` timed out (fixed with `--host 127.0.0.1`). | Scaffold only. |
| R-9 | P2 | The first push of any new install is BLOCKED by the framework's own files: the pre-push scan finds 11 fake secrets in `ai-sdlc/tools/memory_pipeline/test/*`, two audit notes and two framework tests (canary strings). The home repository hides them with legacy glob lines in the root file `.pushscan-allow`; a copy of `ai-sdlc/` does not carry that file, and `init --new` and `INSTALL.md` do not create or mention it. Found when the framework session pushed HabitTracker's `main` to its local `origin` (step 2 of run plan 11). | Worked around in HabitTracker (`.pushscan-allow` with the same five lines, commit `62a0132`). Open for the next release: `init --new` writes a starter `.pushscan-allow` with these lines (or the scan skips framework-owned fixture paths by default), `INSTALL.md` says so for an existing project. |
| R-10 | note | Delivery stages (`push-review`, `pull-request`) need an `origin` remote with `origin/HEAD` set (base branch) and `git ls-remote`; a repo with no remote stops with "not pushed". A local bare repository is enough. Not in `INSTALL.md`. | Open: one line in `INSTALL.md` section 5. |
| R-8 | note | The kit has a remote (`origin`); some kit text says it has none. | Not corrected. |

## 3. What this says about portability
Two stacks now pass the install, update and `run-commands` path (Java, Spring, Angular then React; Python, React, Playwright). The gaps found were in my own earlier additions (R-1, R-2, R-3), not in code written for one stack. Not tested: Linux or macOS (task 8), a model-driven stage on this stack (step 2).
