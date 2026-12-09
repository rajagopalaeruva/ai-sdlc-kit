# Changelog

All notable changes to the AI SDLC framework are recorded here. Product changes (ServiceForge features, bugs, migrations) are not recorded here; they live in `sdlc-docs/state/workflows/`.

Format: one entry per change, newest first. Each entry says what changed, whether it changes a contract (path, schema, gate or approval behaviour, guard rule, agent permission, artifact naming), and the `KADR-NNN` or ADR that decided it when it does.

Versioning: semantic. A contract change is a major version, a new backwards-compatible capability is a minor version, a fix or wording change is a patch.

## Unreleased

### Added
* S1a (drafted, not applied): path resolver with legacy/2 layouts, paths --check, memory project config. Script scripts/s1_resolver.py. No contract change while the layout is legacy.
* Wave plan (`PLAN.md`) and this changelog.
* ADR-012 (proposed, in `ServiceForge/pipeline/decisions/adr/`): separate the framework, the generated output and the product, in stages. Supersedes ADR-011 when accepted.
* S1b (kit only, nothing applied to ServiceForge): one definition per agent in ai-sdlc/agents/ (id, version, kind, scope, tools, resources, contract), generated Kiro agent JSON with a drift check, workflows/ (feature, bug active; migration, discovery, tech-debt draft), config/policies.yaml with `policy --validate`, scope marks for skills and rules. Tools: scripts/aisdlc.py. Contract change: agent permissions (checker resources and write paths) are now defined here; Kiro tool names and the use_subagent mapping are unverified until the Wave 1.5 spike.
* S1c (drafted): resolver.py added to the protected patterns; invalid config patterns are ignored by protected_patterns (guard no longer crashes on import). Contract change: guard rule. Fixed the abandon text in s1_resolver.py.
* Wave 1.5 Kiro spike (kiro-cli 3.10.0): findings in spike/wave1.5-findings.md, harness spike/kiro_spike.py. No contract change yet; proposes a V3 agent generator before Wave 3.
* S3a (drafted, not applied): script `scripts/s3_framework.py` (library `scripts/s3/s3_lib.py`, payload `scripts/s3/payload/`) creates `ai-sdlc/` in ServiceForge, moves the framework (97 renames, 34 with edited content), adds `init` (Kiro V3 and Claude agent files, skills, hooks; `init --check` is the drift test), the new guard patterns for `ai-sdlc/hooks` and `ai-sdlc/steering`, ADR-015 and its index row. Contract change: launcher path `python ai-sdlc/scripts/pipeline.py`; agent files are generated from the definitions (V3 for Kiro). `baseline.py` finds the pipeline under `ai-sdlc/` or `scripts/`. Plan and owner decisions: `drafts/S3-plan.md`. Review: `semantic-review/2026-12-09-s3a-script.md`.
