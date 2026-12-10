Dispatch brief from the orchestrator (workflow discovery-001, stage repository-discovery, you are the maker).

Role: architect-agent. You have read and write tools only, no shell. Do not ask questions in chat; if something is unclear, record it as an Unknown fact.

Read first, in this order:
1. ai-sdlc/stages/discovery/repository-discovery.md (the stage guide, follow its steps 2 and 3)
2. ai-sdlc/stages/discovery/ledger-format.md (fact format, statuses, document header and citations)
3. .kiro/skills/discovery-skill/SKILL.md

Context:
* Repository ServiceForge, branch discovery/serviceforge-baseline, commit 08c07dfce2f64e023c1b1a4ee497620b360074f9. Project type brownfield (workspace detection done).
* Discovery roots: backend, frontend, README.md. Excluded: backend/target, frontend/dist, frontend/node_modules, frontend/.angular.
* Step 1 is done: `discovery scan` wrote F-0006 to F-0010 in sdlc-docs/knowledge/discovery/facts.jsonl (all Discovered, high). Do not edit or delete those lines. Append new facts after them, numbering from F-0011.
* Validation commands already ran on this commit: backend `mvn -q -B test` exit 0 (45 s); frontend `npm run build` exit 0 (results in sdlc-docs/knowledge/discovery/validation-commands.json).

Task:
* Read the README, backend/pom.xml, frontend/package.json, the backend main class and application properties, the frontend entry points and configuration.
* Append one fact per claim you make that is not already a scan fact, with full provenance as the ledger format requires (repo, branch, commit above, file and symbol or line, timestamp, confidence, status Discovered or Inferred or Unknown). Never write Validated or Human Approved.
* Write exactly these three documents, each with the discovery header and a fact citation such as [F-0006] after every claim:
  sdlc-docs/knowledge/project-overview.md, sdlc-docs/knowledge/technology-stack.md, sdlc-docs/knowledge/repository-structure.md
* Write nothing else; your write permission covers only the listed discovery outputs and facts.jsonl, other writes are refused. Never write outside sdlc-docs/knowledge/. Do not edit code, tests, configuration or any file under ai-sdlc/, .kiro/ or the state folder.

Report at the end (short): facts added by status and confidence, the three documents written, the Unknowns.
