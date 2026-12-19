# F8-2 note: scan output lists no files (DRAFT 1, no code)
Written by the framework session after `init --new`. Read first: `aisdlc.py` `cmd_discovery` (scan branch, line 924), `aisdlc_lib/discovery.py` `scan` (line 542) and `scan_into_ledger` (line 621), `test_s4b.py` (lines 262, 360), FINDINGS-8.md F8-2, FINDINGS-10.md line 36. ServiceForge `main` at `c19e37c`.

## 1. What F8-2 says
Run 8: the scan printed one line, "kept 0, changed 5 (F-0006..F-0010), added 2 (F-0231, F-0232), removed 0; review derived facts: 12 ids". It named no changed file and no stale fact, and `--since` had no visible effect. The plan (RUN-PLAN-8 event 1) expected a list of changed and stale facts.

## 2. What was fixed already
`584c001` (fw-final4, so inside fw-final7 and fw-final8): `scan_into_ledger` puts `paths` (fact id to `source.path`) in the report, and the CLI prints the path after each id in `changed` and `added`. Unit test `test_refresh_changed_build_file_keeps_its_id` checks `rep["paths"]`. Run 10 used fw-final7, so the fix was in the run.

## 3. What run 10 did and did not exercise
- The first `scan --since 67395df --refresh` changed the ledger (F-0006 to F-0010 rewritten, F-0231 and F-0232 added, history file written). Its printed output was lost (display glitch). The path list in the CLI line was never seen live.
- The repeat printed "kept 7, changed 0, added 0, removed 0": the tree and HEAD were unchanged, so nothing could be listed. With no changed or added ids, the new code has nothing to print.
- Not exercised at all: a printed line with paths from the real CLI, and `removed` or `review` ids with paths.

## 4. Why the repeat was a no-op (cause, from the code)
`scan` reads `git ls-files` at HEAD only. A fact is "changed" only when its claim text differs from the old record with the same key. The repository fact (path `.`) names the commit, so any new commit changes it (it also explains why F-0006 changed in run 8). Same HEAD and same files means every claim is equal: all kept, nothing printed. That is correct behaviour, not a defect.

## 5. Gaps that remain in the code
- G1: `--since` is accepted for every `discovery` command (shared parser, line 1094) but `scan` ignores it. The run plans say "scan --since 67395df", which suggests an effect that does not exist. This is the second half of F8-2 and was never addressed.
- G2: `paths` is built from the new fact list `out`, so `removed` ids print no path. The old record is in `old_by_id`, so the path is available.
- G3: `review` ids (derived facts to re-check) print as bare ids, with no path or claim.
- G4: the CLI line is tested only for "kept " and "changed 0". No test checks that a path appears in the printed text. The `.` path is hidden on purpose.
- G5: the stale-fact list the plan expects belongs to `discovery impact`, not `scan`. The plan text says scan "lists changed and stale facts", which is wrong. Whether `impact` gives the changed-file list (the open check in F8-2) is not recorded in FINDINGS-10.md; run 10 used `impact --brief` and recorded only the stale counts.

## 6. Cost
No credits needed for any option. A live check is free: scan a scratch copy of a repo with one changed file. The cause is in the code, so nothing needs a model run.

## 7. Options
- A. Close as fixed, no code. Correct RUN-PLAN wording (drop `--since` from the scan command, say stale facts come from `impact`). Record F8-2 as "path list unit-tested, live output not seen". About 6 tool calls, 0 tests. Leaves G1 to G4.
- B. A plus code for G1 to G4. `scan` rejects `--since` with a clear message (or prints a note that it is ignored); `removed` ids get the old path; `review` ids get their cited path; one CLI test that runs scan with a changed file and asserts the printed paths, plus one for removed and one for `--since`. About 25 tool calls, about 4 tests, 1 full suite run (about 450 s).
- C. B plus make `--since` meaningful: with `--since X`, print the files changed between X and HEAD (reuse `_changed_between`) next to the fact counts. About 45 tool calls, about 7 tests. It duplicates `impact`.

## 8. Recommendation
B. The `--since` flag that does nothing misled two run plans; the removed-path and review-path gaps are small and the tests are cheap. C adds a second place to maintain the same list as `impact`, so not now. Choose A only if you want no code change.

WAITING for the owner's decision (A, B or C).
