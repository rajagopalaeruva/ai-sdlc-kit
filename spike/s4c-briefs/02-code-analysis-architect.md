Dispatch brief from the orchestrator (workflow discovery-001, stage code-analysis, you are the maker).

Role: architect-agent. Read and write only, no shell. Do not ask questions in chat; record what you cannot find out as an Unknown fact.

Read first: ai-sdlc/stages/discovery/code-analysis.md (follow its steps), ai-sdlc/stages/discovery/ledger-format.md, .kiro/skills/discovery-skill/SKILL.md.
Context: the documents from stage 1 (sdlc-docs/knowledge/project-overview.md, technology-stack.md, repository-structure.md) and the existing project rules in sdlc-docs/knowledge/development/ (api-error-contract.md, booking-conflicts.md, data-model-conventions.md, stack-conventions.md). The rules are human-written: read them, compare them with the code, never edit them.

Provenance for every new fact: repo ServiceForge, branch discovery/serviceforge-baseline, commit 526aa8ddd5b82a1ea7e86a06ed6ce9fb948f30e6. Timestamps must be real UTC: the current UTC time is about 2026-12-10T05:09Z; do not write local time with a Z suffix.
Ledger: sdlc-docs/knowledge/discovery/facts.jsonl holds F-0006 to F-0048. Append new facts from F-0049. Do not edit existing facts except your own from stage 1 if the code proves one wrong (then say so in your report). Cite only files that are committed in the repository (do not cite sdlc-docs/knowledge/discovery/validation-commands.json in this stage).

Write exactly these five documents (each with the discovery header and a fact citation after every claim):
sdlc-docs/knowledge/development/coding-standards.md, sdlc-docs/knowledge/development/design-patterns.md,
sdlc-docs/knowledge/architecture/module-inventory.md, sdlc-docs/knowledge/architecture/api-inventory.md, sdlc-docs/knowledge/architecture/database-inventory.md.
The API inventory lists every endpoint (method, path, controller method, request and response types, error responses) with a fact per endpoint. Where the code and a project rule disagree, record both as facts and name the difference. If there is no database, say so with a fact and describe the in-memory store instead.
Write nothing else. Your write permission covers only the discovery outputs and facts.jsonl; other writes are refused.

Report (short): facts added by status and confidence, the five documents, rule-versus-code differences, Unknowns.