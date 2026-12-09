#!/usr/bin/env python
"""Development tool for S4a: turn the owner's template (templates/kiro_sdlc-templates, never edited) into the stage
guides in scripts/s4a/payload/ai-sdlc/stages/. Re-run after changing the tables below; review the diff in git.
Hand-written files (README.md, common/state-and-audit.md, common/approval-gates.md, examples/state-commands.example.md)
are in payload/ and are not touched by this tool.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parents[1]
SRC = KIT.parent.parent / "templates" / "kiro_sdlc-templates"
OUT = HERE / "payload" / "ai-sdlc" / "stages"
W = "sdlc-docs/state/workflows/<workflow-id>"

# source file -> (target file, mapping block). None block = no block (common files).
MAP = {
    "requirements/requirements-analysis.md": ("planning/requirements-analysis.md",
        "Workflow stage: `requirements` (feature). Maker: `ba-agent` with `spec-generation-skill`. Checker: `reviewer-agent` (requirements mode). "
        f"Result: `{W}/spec.md` in the spec template (acceptance criteria with IDs); the questions file is `{W}/planning/requirements-questions.md`. "
        "Human approval: yes (scope and acceptance criteria)."),
    "requirements/user-stories.md": ("planning/user-stories.md",
        "Workflow stage: `user-stories` (feature, conditional). Maker: `ba-agent`. Checker: `reviewer-agent`. The orchestrator evaluates "
        "the Execute IF and Skip IF rules with the human after the spec is approved and records a skip with `aisdlc.py state skip --note`. "
        f"Result: `{W}/planning/stories.md`; the acceptance criteria stay in `spec.md`."),
    "requirements/workflow-planning.md": ("planning/workflow-planning.md",
        "Workflow stage: `workflow-planning` (feature). Maker: `architect-agent`. Checker: `reviewer-agent` (plan mode). "
        f"Result: `{W}/planning/workflow-plan.md`. The orchestrator then records the choices: `aisdlc.py state set-plan` for depth and units. "
        "Solution Design and Technical Design choose a depth for the `adr` and `plan` stages; those two stages always run (with Skip, the `adr` "
        "stage takes the 'no ADR needed' route of `adr-generation-skill`). Human approval: yes."),
    "design/solution-design.md": ("design/solution-design.md",
        "Guide for the workflow stage `adr` (feature). Maker: `architect-agent` with `adr-generation-skill`. Checker: `reviewer-agent` (design mode). "
        f"The ADRs stay the decision record. Supporting document at comprehensive depth: `{W}/design/solution-design.md`."),
    "design/technical-design.md": ("design/technical-design.md",
        "Guide for the workflow stage `plan` (feature). Maker: `architect-agent`. Checker: `reviewer-agent` (plan mode). "
        f"The per-unit design goes into `{W}/plan.md` (plan template); at comprehensive depth also `{W}/design/<unit-name>-technical-design.md`."),
    "implementation/code-generation.md": ("development/code-generation.md",
        "Workflow stage: `build` (feature). Maker: `developer-agent` with `build-code-skill`. Checker: `reviewer-agent` (code mode) at the review stage. "
        f"The code plan is the task list of the approved `{W}/plan.md`, so the plan approval replaces the plan gate in Part 1. "
        "Entry gate: `python ai-sdlc/scripts/pipeline.py gate --role Developer --feature N`. No human approval per task."),
    "testing/build-and-test.md": ("testing/build-and-test.md",
        "Workflow stage: `test` (feature). Maker: `tester-agent` with `test-verification-skill`, working from the spec and ADRs and never from the "
        f"implementation. Evidence goes into `spec.md` section 14; `python ai-sdlc/scripts/pipeline.py traceability` must pass. Extra documents: `{W}/testing/`. "
        "Human approval: yes (failures, gaps and unverified criteria)."),
    "deployment/deployment.md": ("review/deployment.md",
        "DRAFT, not wired into any workflow. A project that needs it adds a stage with `guides:` pointing here. "
        f"Documents would go to `{W}/review/`."),
    "maintenance/maintenance.md": ("review/maintenance.md",
        "DRAFT, not wired into any workflow. The bug workflow covers defects in shipped code today. "
        f"Documents would go to `{W}/review/`."),
}
COMMON = ["question-format", "content-validation", "depth-levels", "tooling-and-integrations", "custom-code-indexing"]
EXAMPLES = ["audit.example.md", "metrics.example.md"]

ROLE_RE = re.compile(r"\*\*Role switch required\.\*\*[^\n]*\n")
ROLE_NEW = ("**Role.** Announce the stage and its owner (`Stage: <id>, owner: <agent>`), name the stage's responsibility in one sentence, "
            "and drop assumptions from the previous stage; carry forward only approved requirements, decisions, risks and repository facts. "
            "The maker never reviews or tests its own output: review and test run in the checker agents.\n")
SUBS = [  # (regex, replacement), applied in order to every file
    (r"`sdlc-docs/sdlc-state\.md`", "the workflow's `state.json` (the orchestrator records it with `aisdlc.py state ...`; a maker reports the result instead)"),
    (r"`sdlc-state\.md`", "the workflow's `state.json` (recorded by the orchestrator)"),
    (r"\*\*Role Switch:\*\*", "**Stage change:**"),
    (r"`sdlc-docs/audit\.md`", "`" + W + "/audit.md`"),
    (r"`sdlc-docs/metrics\.md`", "`" + W + "/metrics.md`"),
    (r"sdlc-docs/requirements/requirements/requirements-questions\.md", W + "/planning/requirements-questions.md"),
    (r"sdlc-docs/requirements/requirements/requirements\.md", W + "/spec.md"),
    (r"sdlc-docs/requirements/user-stories-questions\.md", W + "/planning/user-stories-questions.md"),
    (r"sdlc-docs/requirements/user-stories/stories\.md", W + "/planning/stories.md"),
    (r"sdlc-docs/requirements/user-stories/personas\.md", W + "/planning/personas.md"),
    (r"sdlc-docs/requirements/workflow-plan\.md", W + "/planning/workflow-plan.md"),
    (r"sdlc-docs/design/solution-design/solution-design\.md", W + "/design/solution-design.md"),
    (r"sdlc-docs/design/solution-design/component-diagram\.md", W + "/design/component-diagram.md"),
    (r"sdlc-docs/design/\{unit-name\}/technical-design/technical-design\.md", W + "/design/{unit-name}-technical-design.md"),
    (r"sdlc-docs/implementation/\{unit-name\}/code/code-plan\.md", W + "/plan.md"),
    (r"sdlc-docs/implementation/\{unit-name\}/code/code-summary\.md", W + "/plan.md"),
    (r"sdlc-docs/testing/", W + "/testing/"),
    (r"sdlc-docs/deployment/", W + "/review/"),
    (r"sdlc-docs/maintenance/", W + "/review/"),
    (r"sdlc-docs/\{stage-name\}-clarification-questions\.md", W + "/<phase>/{stage-name}-clarification-questions.md"),
    (r"sdlc-docs/\{stage-name\}-questions\.md", W + "/<phase>/{stage-name}-questions.md"),
    (r"sdlc-docs/<path-to-artifact>", W + "/<path-to-artifact>"),
    (r"#\[\[file:common/([\w-]+\.md)\]\]", r"`ai-sdlc/stages/common/\1`"),
    (r"`\.\./common/([\w-]+\.md)`", r"`ai-sdlc/stages/common/\1`"),
    (r"(?<![\w/`])\.\./common/([\w-]+\.md)", r"`ai-sdlc/stages/common/\1`"),
]
FILE_SUBS = {  # (old, new) for one target file, after the general substitutions; each must match once
    "planning/workflow-planning.md": [
        ("- Solution Design (design phase)\n- Technical Design (design phase, per unit)\n- Deployment\n- Maintenance\n",
         "- User Stories, only if it was not decided right after requirements analysis.\n"
         "- Solution Design: decides the depth of the `adr` stage. SKIP means the 'no ADR needed' route of `adr-generation-skill`; the stage still runs.\n"
         "- Technical Design: decides the depth of the `plan` stage, per unit. The stage always runs.\n"
         "- Deployment and Maintenance are not stages of the feature workflow: record them as 'not applicable'.\n"),
    ],
}
GATE_NOTE = ("\n> Gate: the block above is shown only where the workflow marks the stage `approval: true`. "
             "Otherwise report the script gate result instead (`ai-sdlc/stages/common/approval-gates.md`).\n")


def convert(text, block, is_stage):
    text = text.lstrip("\ufeff").replace("\r\n", "\n")
    text = re.sub(r"\A---\ninclusion: manual\n---\n", "", text).lstrip("\n")
    for rx, rep in SUBS:
        text = re.sub(rx, rep, text)
    if is_stage:
        text = ROLE_RE.sub(ROLE_NEW, text)
        lines = text.split("\n")
        head = lines[0] if lines[0].startswith("# ") else None
        body = "\n".join(lines[1:] if head else lines)
        note = "\n> Framework mapping: " + block + "\n> `<workflow-id>` is the id in `state.json`, for example `feature-003`.\n"
        text = (head + "\n" if head else "") + note + body
        text = re.sub(r"(```markdown\n# .*?```\n)", lambda m: m.group(1) + GATE_NOTE, text, flags=re.S) if "REVIEW REQUIRED" in text else text
    return text.rstrip("\n") + "\n"


def apply_file_subs(dst, text):
    for old, new in FILE_SUBS.get(dst, []):
        if text.count(old) != 1:
            sys.exit("%s: expected 1 match for %r, found %d" % (dst, old[:50], text.count(old)))
        text = text.replace(old, new)
    return text


def main():
    if not SRC.is_dir():
        sys.exit("template not found: %s" % SRC)
    n = 0
    for src, (dst, block) in MAP.items():
        f = OUT / dst
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(apply_file_subs(dst, convert((SRC / src).read_bytes().decode("utf-8"), block, True)).encode("utf-8"))
        n += 1
    for c in COMMON:
        f = OUT / "common" / (c + ".md")
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(convert((SRC / "common" / (c + ".md")).read_bytes().decode("utf-8"), None, False).encode("utf-8"))
        n += 1
    for e in EXAMPLES:
        f = OUT / "examples" / e
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(convert((SRC / "examples" / e).read_bytes().decode("utf-8"), None, False).encode("utf-8"))
        n += 1
    print("converted %d files into %s" % (n, OUT))


if __name__ == "__main__":
    main()
