Review brief from the orchestrator (workflow discovery-001, stage code-analysis; you are the checker, the maker was architect-agent).
You have no discovery mode; use this checklist. Read ai-sdlc/stages/discovery/code-analysis.md and ai-sdlc/stages/discovery/ledger-format.md first.
Artifacts: sdlc-docs/knowledge/development/coding-standards.md, development/design-patterns.md, architecture/module-inventory.md, architecture/api-inventory.md, architecture/database-inventory.md, and the facts they cite (new facts F-0049 to F-0112 in sdlc-docs/knowledge/discovery/facts.jsonl). Discovery roots backend, frontend, README.md. `discovery check` exits 0.
Check:
1. Every claim is followed by a fact citation, and the cited fact says what the sentence says.
2. API inventory completeness: open every controller and confirm every endpoint (method, path, request/response types, error statuses) is listed and correct; no endpoint invented.
3. Spot-check at least 12 facts against source, favouring Inferred, medium confidence, the rule-versus-code differences (F-0058 to F-0070, F-0083) and the module and model lists.
4. Status and confidence honest; Unknown where the code does not say. Rule files under sdlc-docs/knowledge/development/ are compared, never described as product code.
5. The guide's required content for the five documents is present.
Do not edit the documents or the ledger. Write your review to sdlc-docs/state/workflows/discovery-001/reviews/code-analysis.md: findings RV-1, RV-2 ... with severity (Blocker, Major, Minor), fact id or document line, and the fix; the facts you spot-checked with result; last line `Verdict: APPROVED` or `Verdict: NEEDS_CHANGES` (approve only if no Blocker or Major). Reply with the verdict and counts only.