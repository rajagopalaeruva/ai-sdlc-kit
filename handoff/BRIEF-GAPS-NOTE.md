# Brief gaps note: F10-1 to F10-4 (DRAFT 1, no code)
Written by the framework session after run 10. Read first: `discovery.py` `impact` (line 709) and `impact_brief` (line 778) on ServiceForge `main` (`bfe565b`), and FINDINGS-10.md. Same family as F8-7 and F8-3 (DISCOVERY-REFRESH-NOTE.md): the brief judges a fact by the path it cites, not by what it claims.

## 1. What the code does today (cause of each finding)
- F10-1: `impact` skips every fact whose `source` has no `path` (`if not isinstance(s, dict) or "path" not in s ...: continue`). Unknown facts are therefore in no list and the brief does not mention them.
- F10-2 (b), the roots limit: `_changed_between` drops every changed file outside `discovery_roots` before any fact is judged. A fact citing `sdlc-docs/knowledge/development/stack-conventions.md` can never be stale.
- F10-2 (a), claim about other files than the cited path: not visible to any path rule. The carry list prints only `id  path`, no claim text, so the maker cannot review it without opening the ledger.
- F10-3: `unseen` counts an added file as covered when any fact cites a folder above it (`under(p, c)`), whatever the age of that fact. A folder fact written before the file existed cannot have covered it.
- F10-4: `advice` is "full rediscovery" when `full` (a build or dependency file such as `pom.xml` or `package.json` changed in the range) is not empty, or when the ratio reaches the threshold. After a refresh measured from the old baseline the triggers are still in the range, so the advice cannot change. The brief prints the advice without the reason.

## 2. Measured, not guessed: a claim-text filter does not work
I tried the obvious cheap fix for F10-2 (a): flag carried facts whose claim has a number or a word like `no`, `only`, `all`, `none`, `not`, `must`, `any`. Run on the run 10 ledger: it flags all 7 wrong facts (F-0079, F-0099, F-0119, F-0122, F-0148, F-0170, F-0195), but it also flags 191 of 214 live facts that have a source path (89 percent). A list that long does not narrow the review. A narrower word list would be tuned on 7 examples. Not recommended.
So F10-2 (a) has no mechanical path rule. The options are to give the maker the claim text and a rule to read it (A), or to let the maker declare extra paths a claim depends on (B).

## 3. Option A: report fixes, no change to the fact schema
Changes in `discovery.py` and the brief only:
1. F10-1: `impact` returns `unsourced` (live facts with no source path: id, status, claim). The brief gets a section "Facts with no source path (n): read each claim against the current tree". Unknown facts that name a count, a version or "no X" are the ones that failed in run 10.
2. F10-2 (b): judge facts against changed files outside the roots, keeping `discovery_exclude` (so `node_modules` and `target` do not make folder facts stale). `changed` and `unseen` stay limited to the roots. The brief marks such files "(outside roots)".
3. F10-2 (a): the carry list prints the claim (first 110 characters, like the stale list). The guide `repository-discovery.md` gets one rule: read every carried claim; if it counts things, says "no", "only" or "all", or describes code in a folder other than the cited path, check it with one grep before carrying it. This is the only part that depends on the maker's reading.
4. F10-3: a folder fact covers an added file only if the fact was written when the file already existed (the file is not in the changes after the fact's source commit; a fact at or after `to` covers it). The section groups added files by folder with a count, so 15 files under `frontend/src/components` read as one line.
5. F10-4: `impact` returns `advice_reason` (the trigger files, or the ratio); the brief and the printed line show it. The advice itself is not changed.

Files touched: `ai-sdlc/scripts/aisdlc_lib/discovery.py`, `ai-sdlc/scripts/aisdlc.py` (one printed line), `ai-sdlc/stages/discovery/repository-discovery.md`, `ai-sdlc/scripts/tests/test_s4b.py`. Not touched: `discovery.yaml`, the fact schema, the ledger.
Tests (in `TestImpact`, about 8): unsourced facts listed and not counted in the ratio; a changed file outside the roots makes the fact citing it stale; an excluded path does not; a folder fact written before an added file does not cover it; a fresh folder fact does; added files grouped by folder; `advice_reason` names the trigger; the brief carry list shows the claim. Then `init --check`, `stages --check`, one full suite (expect about 811 tests, about 560 s).
Cost of building: about 30 tool calls, no credits for a run. A measuring run is not planned.
Limit: F10-2 (a) stays a review by the maker. It will not catch what the maker does not read.

## 4. Option B: A plus a declared dependency on the fact
Adds an optional fact field `depends_on` (list of paths): the other files a claim counts or describes. `check` validates it (list of strings). `impact` treats a path in `depends_on` like the cited path: a change under it makes the fact stale. The maker guide asks the maker to fill it for any claim that counts, says "no" or "only", or spans files. Existing facts have no field, so the benefit starts with the refresh after the next one; the 226 facts of run 10 get nothing from it.
Files touched: those of A, plus the fact schema text (`ai-sdlc/stages/discovery/` guides) and `check` in `discovery.py`; tests add about 5 (field accepted, bad type refused, change under a `depends_on` path makes the fact stale, brief shows the reason, old facts without the field unchanged). Cost: about 45 tool calls.
Risks: a schema change needs a ledger version decision (a new optional field should not need a migration, to confirm); the field is only as good as the maker's declaration, the same dependency on the maker as in A; and there is no run planned to measure it.

## 5. Recommendation
Option A. It closes F10-1, F10-2 (b), F10-3 and F10-4 mechanically, and gives the maker what it needs for F10-2 (a) (the claim text and one rule). Option B adds a field that no planned run will fill or measure, for the one gap A cannot close. If a later refresh shows carry errors of type (a) again after A, build B then.
Order inside A if the owner wants a smaller first step: items 1 and 3 (F10-1, F10-2 (a)) first, since they covered 36 of the facts that went wrong in run 10 (29 in neither list, 7 wrong in the carry list); items 2, 4 and 5 after.

## 6. Decision needed
A or B (or A in two steps). On the word: build, targeted `test_s4b` (from `ServiceForge\ai-sdlc\scripts\tests`), `init`, one full suite, stop for the commit word; tag `fw-final7` only if the owner asks.
