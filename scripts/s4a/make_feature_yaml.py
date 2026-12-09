#!/usr/bin/env python
"""Development tool for S4a: derive feature.yaml 0.3.0 (and its history copy) from the current feature.yaml 0.2.0."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parents[2] / "ServiceForge" / "ai-sdlc" / "workflows" / "feature.yaml"
src = SRC.read_bytes().decode("utf-8-sig").replace("\r\n", "\n")


def sub(old, new):
    global src
    assert src.count(old) == 1, (old, src.count(old))
    src = src.replace(old, new)


sub("# 0.2.0 (ADR-015): phase on every stage; outputs declare kind (file, section, adr, product).\n",
    "# 0.2.0 (ADR-015): phase on every stage; outputs declare kind (file, section, adr, product).\n"
    "# 0.3.0 (KADR-001): stage guides (`guides:`), conditional stages (`conditional`, `criteria`), stages user-stories and workflow-planning.\n")
sub("version: 0.2.0", "version: 0.3.0")
sub('''    gate: "Intent given"
    approval: true
    outputs:
      - id: spec
        kind: file
        file: spec.md
''', '''    gate: "Intent given"
    approval: true
    guides:
      - planning/requirements-analysis.md
    outputs:
      - id: spec
        kind: file
        file: spec.md
  - id: user-stories
    phase: planning
    maker: ba-agent
    checker: reviewer-agent
    gate: "requirements stage done"
    approval: false
    conditional: true
    criteria: "Execute for new or changed user-facing functionality, several user types, or complex business requirements. Skip for an internal refactor, an isolated bug fix, or an infrastructure or documentation change. When borderline, execute."
    guides:
      - planning/user-stories.md
    outputs:
      - id: stories
        kind: file
        file: planning/stories.md
  - id: workflow-planning
    phase: planning
    maker: architect-agent
    checker: reviewer-agent
    gate: "requirements stage done"
    approval: true
    guides:
      - planning/workflow-planning.md
    outputs:
      - id: workflow-plan
        kind: file
        file: planning/workflow-plan.md
''')
for gate, appr, guide in (("gate --role Architect", "false", "design/solution-design.md"),
                          ("gate --role Planner", "true", "design/technical-design.md"),
                          ("gate --role Developer", "false", "development/code-generation.md"),
                          ("gate --role Tester", "true", "testing/build-and-test.md")):
    sub('    gate: "%s"\n    approval: %s\n' % (gate, appr), '    gate: "%s"\n    approval: %s\n    guides:\n      - %s\n' % (gate, appr, guide))
for d in ("payload/ai-sdlc/workflows/feature.yaml", "payload/ai-sdlc/workflows/history/feature-0.3.0.yaml"):
    p = HERE / d
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(src.encode("utf-8"))
print("wrote feature.yaml and history copy,", len(src.splitlines()), "lines")
