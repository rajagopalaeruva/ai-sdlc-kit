"""Classify every file of a project into a layer: framework, generated, product or mixed.

Wave 0 of PLAN.md. Standard library only. Read-only: it lists files with `git ls-files`
(tracked, plus untracked files that are not ignored) and writes a CSV and a summary.

Usage:
    py layer_manifest.py <project-root> [--csv out.csv] [--json]

Exit code 0 when every file matched a rule, 1 when a file is unclassified.
Layers:
    framework  definitions, scripts, guards, agents, templates (goes to ai-sdlc/)
    generated  output of running the framework on the product (goes to sdlc-docs/)
    product    the application and its own tools
    mixed      holds both kinds, or needs an owner decision; the note says what to decide
Rules are ordered; the first match wins.
"""
import argparse
import csv
import json
import re
import subprocess
import sys
from collections import Counter

# (regex on the repo-relative path with forward slashes, layer, note)
RULES = [
    # ---- mixed: needs a decision or a split (listed first so they win) ----
    (r"^pipeline/decisions/adr/_index\.md$", "mixed", "index lists framework and product ADRs; split into two indexes (DR-8)"),
    (r"^AGENTS\.md$", "mixed", "entry file: framework rules plus ServiceForge facts; split into a framework section and a project section"),
    (r"^CLAUDE\.md$", "mixed", "entry file for Claude Code; secondary target, split like AGENTS.md"),
    (r"^\.pushscan-allow$", "mixed", "allowlist for the push scan; framework mechanism, project entries"),
    (r"^\.claude/skills/(build-code-skill|migration-safety-skill)/", "mixed", "ServiceForge-specific skill; project knowledge or project-local skill (decide in Wave 1)"),
    (r"^pipeline/memory/adr-memory-store\.md$", "mixed", "memory record about ADRs; check whether it is design evidence or store data"),
    (r"^pipeline/rules/security-baseline\.md$", "mixed", "framework default baseline; project override goes to knowledge/security"),
    (r"^tools/memory_pipeline/src/config\.mjs$", "mixed", "tool code, but hard-codes the ServiceForge namespace, replay constants and the pipeline/memory path; read them from project config (Wave 2 port)"),
    (r"^tools/memory_pipeline/data/", "generated", "project data (extract sources, replay seed) -> sdlc-docs/memory/config"),
    (r"^tools/memory_pipeline/(experiments|chroma-smoke|qdrant-smoke)", "framework", "tool experiments; carry ServiceForge sample data, scope-mark in Wave 1"),
    # ---- generated ----
    (r"^pipeline/features/", "generated", "feature spec -> state/workflows/feature-NNN"),
    (r"^pipeline/plans/feature-", "generated", "feature plan -> state/workflows/feature-NNN"),
    (r"^pipeline/bugs/bug-", "generated", "bug record -> state/workflows/bug-NNN"),
    (r"^pipeline/decisions/feature-\d+-decisions\.md$", "generated", "feature decision log -> state/workflows/feature-NNN"),
    (r"^pipeline/decisions/adr/ADR-00[1-5]-", "generated", "product ADR -> knowledge/architecture/decisions"),
    (r"^pipeline/rules/(booking-conflicts|api-error-contract)\.md$", "generated", "product rule -> knowledge/development"),
    (r"^pipeline/memory/memory_store.*\.json$", "generated", "memory data -> memory/"),
    (r"^pipeline/memory/sync\.log$", "generated", "memory sync log -> memory/"),
    (r"^pipeline/runs/", "generated", "run brief -> state/"),
    (r"^pipeline/validation/", "generated", "validation result -> workflow testing/; runner scripts go to the framework"),
    # ---- framework ----
    (r"^pipeline/(orchestration|phases|ARCHITECTURE)\.md$", "framework", "workflow definition"),
    (r"^pipeline/.*/_template\.md$", "framework", "template"),
    (r"^pipeline/decisions/adr/ADR-(000|00[6-9]|01[0-9])-", "framework", "framework decision; keeps its number"),
    (r"^pipeline/memory/(memory-architecture|store-comparison|store-results|memory-audit-report|memory-audit-resolution|hook-probe-findings)\.md$", "framework", "design evidence -> ai-sdlc/docs/evidence"),
    (r"^pipeline/memory/experiments/", "framework", "memory experiments (moved from the tool, DR-18) -> ai-sdlc/docs/evidence"),
    (r"^pipeline/memory/\.gitignore$", "generated", "ignore rules for memory data"),
    (r"^pipeline/guardrails/", "framework", "design evidence -> ai-sdlc/docs/evidence"),
    (r"^scripts/", "framework", "pipeline commands and tests"),
    (r"^tools/memory_pipeline/", "framework", "memory tool"),
    (r"^\.claude/agents/", "framework", "agent definition (ServiceForge wording to scope-mark in Wave 1)"),
    (r"^\.claude/skills/", "framework", "generic skill"),
    (r"^\.github/", "framework", "Copilot wrappers and hook (generated from agent definitions later)"),
    (r"^\.githooks/", "framework", "git hook"),
    (r"^\.kiro/hooks/", "framework", "Kiro hook (installed copy)"),
    (r"^\.kiro/steering/", "framework", "Kiro steering (installed copy)"),
    # ---- product ----
    (r"^backend/", "product", "application"),
    (r"^frontend/", "product", "application"),
    (r"^tools/mcp-server/", "product", "ServiceForge dispatch MCP server"),
    (r"^README\.md$", "product", "project readme"),
    (r"^\.gitattributes$", "product", "repository config"),
    (r"^\.gitignore$", "product", "repository config"),
    (r"^\.mcp\.json$", "product", "project MCP configuration"),
    (r"^package-lock\.json$", "product", "root lock file"),
    (r"^\.vscode/", "product", "editor settings (repository config)"),
]
# Rules for the target layout (--layout v2). Folders decide the layer; CROSS lists
# what must NOT appear under each root (a framework file under sdlc-docs/ or a generated file under ai-sdlc/).
V2_RULES = [
    (r"^sdlc-docs/", "generated", "generated output"),
    (r"^ai-sdlc/", "framework", "framework definition"),
    (r"^\.kiro/(hooks|steering|agents|skills)/", "framework", "installed copy; must equal its source in ai-sdlc/"),
    (r"^\.github/", "framework", "installed copy"),
    (r"^\.githooks/", "framework", "installed copy"),
    (r"^\.claude/((agents|skills)/|sdlc-roster\.md$)", "framework", "installed copy for Claude Code; must equal its source in ai-sdlc/"),
    (r"^\.vscode/", "product", "editor settings (repository config)"),
    (r"^(AGENTS|CLAUDE)\.md$", "product", "project entry file (S3b); the framework block in AGENTS.md is generated by init"),
    (r"^\.pushscan-allow$", "mixed", "allowlist"),
    (r"^backend/", "product", "application"),
    (r"^frontend/", "product", "application"),
    (r"^tools/mcp-server/", "product", "ServiceForge dispatch MCP server"),
    (r"^(README\.md|\.gitattributes|\.gitignore|\.mcp\.json|package-lock\.json)$", "product", "repository config"),
]
CROSS = {
    "sdlc-docs/": [r"(^|/)_template\.md$", r"(^|/)SKILL\.md$", r"\.(py|ps1|mjs)$", r"(^|/)agents/", r"(^|/)hooks/"],
    "ai-sdlc/": [r"(^|/)feature-\d{3}/", r"(^|/)bug-\d{3}/", r"memory_store.*\.json$", r"(^|/)ADR-00[1-5]-", r"(^|/)state/workflows/", r"(^|/)sdlc-docs/"],
}
COMPILED = [(re.compile(p), layer, note) for p, layer, note in RULES]
COMPILED_V2 = [(re.compile(p), layer, note) for p, layer, note in V2_RULES]
CROSS_RX = {root: [re.compile(p) for p in pats] for root, pats in CROSS.items()}


def list_files(root):
    out = subprocess.run(
        ["git", "ls-files", "-co", "--exclude-standard"],
        cwd=root, capture_output=True, text=True, check=True,
    ).stdout
    return sorted({line.strip().replace("\\", "/") for line in out.splitlines() if line.strip()})


def cross_layer(path):
    """Return a message when a file sits under the wrong root (v2 layout), else None."""
    for root, rxs in CROSS_RX.items():
        if path.startswith(root):
            rest = path[len(root):]
            for rx in rxs:
                if rx.search(rest):
                    return "CROSS-LAYER: %s under %s matches %s" % (path, root, rx.pattern)
    return None


def classify(path, layout="legacy"):
    for rx, layer, note in (COMPILED_V2 if layout == "v2" else COMPILED):
        if rx.search(path):
            return layer, note
    return "UNCLASSIFIED", ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--csv")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--layout", choices=("legacy", "v2"), default="legacy",
                    help="legacy: classify today's folders; v2: classify by the target folders and run the cross-layer check")
    a = ap.parse_args()
    rows = []
    cross = []
    for p in list_files(a.root):
        layer, note = classify(p, a.layout)
        rows.append((p, layer, note))
        if a.layout == "v2":
            msg = cross_layer(p)
            if msg:
                cross.append(msg)
    counts = Counter(r[1] for r in rows)
    if a.csv:
        with open(a.csv, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["path", "layer", "note"])
            w.writerows(rows)
    unclassified = [r[0] for r in rows if r[1] == "UNCLASSIFIED"]
    if a.json:
        print(json.dumps({"counts": counts, "unclassified": unclassified, "cross_layer": cross}, indent=2))
    else:
        print("layout: %s, files: %d" % (a.layout, len(rows)))
        for k in ("framework", "generated", "product", "mixed", "UNCLASSIFIED"):
            print("  %-12s %d" % (k, counts.get(k, 0)))
        for p in unclassified:
            print("UNCLASSIFIED: " + p)
        for m in cross:
            print(m)
    return 1 if (unclassified or cross) else 0


if __name__ == "__main__":
    sys.exit(main())
