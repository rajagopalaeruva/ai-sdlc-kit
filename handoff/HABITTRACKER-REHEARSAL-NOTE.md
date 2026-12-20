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
| R-8 | note | The kit has a remote (`origin`); some kit text says it has none. | Not corrected. |

## 3. What this says about portability
Two stacks now pass the install, update and `run-commands` path (Java, Spring, Angular then React; Python, React, Playwright). The gaps found were in my own earlier additions (R-1, R-2, R-3), not in code written for one stack. Not tested: Linux or macOS (task 8), a model-driven stage on this stack (step 2).
