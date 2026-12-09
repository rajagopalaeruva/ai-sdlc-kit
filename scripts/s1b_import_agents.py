"""One-off S1b import: copy the 9 ServiceForge agent roles into ai-sdlc/agents/ with the
framework frontmatter (id, version, kind, scope, tools, resources, contract). Body is kept verbatim.
Run from ServiceForge-AI-SDLC/:  py ai-sdlc-kit/scripts/s1b_import_agents.py
Source is read only (ServiceForge/.claude/agents)."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "ServiceForge" / ".claude" / "agents"
DST = ROOT / "ai-sdlc-kit" / "ai-sdlc" / "agents"
TOOLMAP = {"Read": "read", "Grep": "search", "Glob": "search", "Write": "write",
           "Edit": "edit", "Bash": "shell", "Task": "delegate"}
RULES = "pipeline/rules"
# kind, resources(files, skills), write_paths, contract(inputs, outputs, refuses)
META = {
 "orchestrator-agent": ("orchestrator", [], [], [],
    ["task from the owner", "workflow definition", "state"],
    ["next stage started", "stage status reported"],
    ["approve its own or another agent's artifact", "skip a human approval"]),
 "ba-agent": ("maker", [], [], [],
    ["one-line intent", "earlier specs and decisions"],
    ["requirements spec with acceptance criteria"],
    ["approve the spec", "design or code"]),
 "architect-agent": ("maker", [], [], [],
    ["approved spec", "accepted ADRs", "rules"],
    ["proposed ADRs", "work plan"],
    ["accept an ADR", "write code"]),
 "developer-agent": ("maker", [], [], [],
    ["one approved plan task", "its spec rows and ADRs"],
    ["code and unit tests", "task status Built"],
    ["change an accepted ADR", "edit a protected file"]),
 "bug-agent": ("maker", [], [], [],
    ["bug report"],
    ["bug record with severity and status", "proposed fix"],
    ["apply a fix without owner approval"]),
 "reviewer-agent": ("checker", ["AGENTS.md", RULES + "/"], ["review-skill"],
    ["pipeline/features", "pipeline/decisions/adr", "pipeline/plans"],
    ["mode", "artifact path", "what the mode checks it against"],
    ["questions and feedback in the artifact's review log", "short report"],
    ["fix or rewrite the artifact", "approve or accept anything", "edit outside the review log"]),
 "tester-agent": ("checker", ["AGENTS.md", RULES + "/"], ["test-verification-skill"],
    ["backend/src/test", "frontend/src", "pipeline/features"],
    ["spec", "ADRs"],
    ["tests tagged to acceptance criteria", "test evidence"],
    ["read the implementation when writing tests", "change production code"]),
 "code-review-agent": ("checker", ["AGENTS.md"], ["code-review-skill"], [],
    ["a code diff"],
    ["review findings"],
    ["edit code", "approve a merge"]),
 "git-push-review-agent": ("checker", ["AGENTS.md"], ["code-review-skill"], [],
    ["the commits about to be pushed"],
    ["push review findings"],
    ["push", "edit code"]),
}
VERSION = "0.1.0"


def q(s):
    return '"' + s.replace('"', "'") + '"'


def lst(key, items, ind=0):
    pad = " " * ind
    if not items:
        return f"{pad}{key}: []\n"
    return f"{pad}{key}:\n" + "".join(f"{pad}  - {q(i)}\n" for i in items)


def main():
    DST.mkdir(parents=True, exist_ok=True)
    for f in sorted(SRC.glob("*.md")):
        name = f.stem
        text = f.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
        if not m or name not in META:
            sys.exit(f"cannot import {f.name}")
        fm = dict(re.findall(r"^(\w+):\s*(.*)$", m.group(1), re.M))
        kind, files, skills, wpaths, ins, outs, refuses = META[name]
        tools = []
        for t in (x.strip() for x in fm["tools"].split(",")):
            k = TOOLMAP[t]
            if k not in tools:
                tools.append(k)
        out = "---\n"
        out += f"id: {name}\nversion: {VERSION}\nkind: {kind}\nscope: framework\n"
        out += f"description: {q(fm['description'])}\n"
        out += lst("tools", tools)
        out += "resources:\n" + lst("files", files, 2) + lst("skills", skills, 2)
        out += lst("write_paths", wpaths)
        out += "contract:\n" + lst("inputs", ins, 2) + lst("outputs", outs, 2) + lst("refuses", refuses, 2)
        out += "---\n" + m.group(2)
        (DST / f"{name}.md").write_text(out, encoding="utf-8", newline="\n")
    print("imported", len(list(DST.glob("*.md"))), "agents")


main()

