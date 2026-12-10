Review brief from the orchestrator (workflow discovery-001, stage architecture-runtime; you are the checker, the maker was architect-agent).
You have no discovery mode; use this checklist. Read ai-sdlc/stages/discovery/architecture-runtime.md and ai-sdlc/stages/discovery/ledger-format.md first.
Artifacts: sdlc-docs/knowledge/architecture/current-architecture.md, component-diagram.md, service-dependencies.md, data-flow.md, integration-map.md, and the facts they cite (new facts from F-0115 in sdlc-docs/knowledge/discovery/facts.jsonl). Discovery roots backend, frontend, README.md. `discovery check` exits 0.
Check:
1. Every claim, diagram node and edge is followed by a fact citation that says the same thing.
2. Diagrams and flows against the code: open the controllers, services, store and frontend services/components and confirm every edge (caller to callee, HTTP call to endpoint) exists, and no real edge is missing.
3. Spot-check at least 12 facts, favouring Inferred ones and runtime claims (ports, CORS, proxy, environment, startup).
4. Architecture assumptions not read from code are Inferred; Unknown where the repository does not say; no target architecture.
5. The guide's required content for the five documents is present and consistent with the stage 2 inventories.
Do not edit documents or ledger. Write the review to sdlc-docs/state/workflows/discovery-001/reviews/architecture-runtime.md: findings RV-1 ... (Blocker, Major, Minor; fact id or document line; fix), the facts spot-checked with result, last line `Verdict: APPROVED` or `Verdict: NEEDS_CHANGES` (approve only if no Blocker or Major). Reply with verdict and counts only.