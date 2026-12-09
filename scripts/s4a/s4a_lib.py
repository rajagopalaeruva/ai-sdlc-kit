"""S4a plan: stage guides, feature workflow 0.3.0, state set-plan and audit, stages --check. Pure computation, no writes."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "s3b"))
from s3b_lib import Plan, _lf, _globmatch, _lines, digest, protected_patterns  # noqa: E402,F401

PAYLOAD = HERE / "payload"
EXCL_FILE = "ai-sdlc/config/product-exclusions.txt"
STATE = "ai-sdlc/scripts/aisdlc_lib/state.py"
GEN = "ai-sdlc/scripts/aisdlc.py"
ORCH = "ai-sdlc/agents/orchestrator-agent.md"
TEST_STATE = "ai-sdlc/scripts/tests/test_state.py"
INDEX = "ai-sdlc/docs/decisions/_index.md"
CORE = "ai-sdlc/steering/sdlc-core.md"
APPEND_MARK = "<!-- s4a -->"
SCHEMA = "ai-sdlc/schemas/state.schema.json"  # rewritten by `state schema --write` after the edits
INSTALLED = {CORE: ".kiro/steering/sdlc/sdlc-core.md", ORCH: ".kiro/agents/orchestrator-agent.json"}  # written by init

# (file, old text, new text[, expected matches]): the old text must match exactly that many times (default 1).
SUBS = [
    # ---- state.py: optional planning fields, set_plan, audit_entry
    (STATE, 'TOP_OPTIONAL = ("title", "migrated_from")',
     'TOP_OPTIONAL = ("title", "migrated_from", "project_type", "depth", "units")\n'
     'PROJECT_TYPES = ("greenfield", "brownfield")  # KADR-001\n'
     'DEPTHS = ("minimal", "standard", "comprehensive")\n'
     'UNIT_STATUS = ("pending", "in_progress", "done")'),
    (STATE, '    if mig is not None:\n        _keys(mig, ("paths", "commit"), ("note",), "migrated_from", errs)\n',
     '    if mig is not None:\n        _keys(mig, ("paths", "commit"), ("note",), "migrated_from", errs)\n'
     '    if s.get("project_type") is not None and s["project_type"] not in PROJECT_TYPES:\n'
     '        errs.append(f"project_type must be one of {list(PROJECT_TYPES)}")\n'
     '    if s.get("depth") is not None and s["depth"] not in DEPTHS:\n'
     '        errs.append(f"depth must be one of {list(DEPTHS)}")\n'
     '    if s.get("units") is not None:\n'
     '        if not isinstance(s["units"], list):\n'
     '            errs.append("units must be a list")\n'
     '        else:\n'
     '            names = []\n'
     '            for u in s["units"]:\n'
     '                if _keys(u, ("name", "status"), (), "unit", errs):\n'
     '                    if not isinstance(u.get("name"), str) or not SLUG.match(u["name"]):\n'
     '                        errs.append(f"unit name {u.get(\'name\')!r} must match ^[a-z0-9]+(-[a-z0-9]+)*$")\n'
     '                    if u.get("status") not in UNIT_STATUS:\n'
     '                        errs.append(f"unit status must be one of {list(UNIT_STATUS)}")\n'
     '                    names.append(u.get("name"))\n'
     '            if len(set(names)) != len(names):\n'
     '                errs.append("unit names must be unique")\n'),
    (STATE, '    cp = s.get("checkpoint")\n    out += ["", "Checkpoint: "',
     '    plan = [f"project type {s[\'project_type\']}" if s.get("project_type") else "",\n'
     '            f"depth {s[\'depth\']}" if s.get("depth") else "",\n'
     '            ("units " + ", ".join(f"{u[\'name\']} ({u[\'status\']})" for u in s["units"])) if s.get("units") else ""]\n'
     '    if any(plan):\n'
     '        out += ["", "Plan: " + "; ".join(p for p in plan if p)]\n'
     '    cp = s.get("checkpoint")\n    out += ["", "Checkpoint: "'),
    (STATE, 'def schema_doc():',
     'def set_plan(s, project_type=None, depth=None, units=None, at=None):\n'
     '    """Set the planning fields (KADR-001). units is a list of names, or "name:status". Returns a new state, not yet validated."""\n'
     '    if project_type is None and depth is None and units is None:\n'
     '        raise StateError("set-plan needs at least one of --project-type, --depth, --units")\n'
     '    s = copy.deepcopy(s)\n'
     '    if project_type is not None:\n'
     '        s["project_type"] = project_type\n'
     '    if depth is not None:\n'
     '        s["depth"] = depth\n'
     '    if units is not None and not units:\n'
     '        raise StateError("--units needs at least one name (the list replaces the current one)")\n'
     '    if units is not None:\n'
     '        old = {u.get("name"): u.get("status") for u in s.get("units") or [] if isinstance(u, dict)}\n'
     '        out = []\n'
     '        for x in units:\n'
     '            name, _, status = x.partition(":")\n'
     '            out.append({"name": name.strip(), "status": status.strip() or old.get(name.strip(), "pending")})\n'
     '        s["units"] = out\n'
     '    s["updated"] = at or now()\n'
     '    return s\n'
     'def _audit_value(v):\n'
     '    """One line stays in quotes; several lines become a quote block, so no line can start a heading or a --- rule."""\n'
     '    v = str(v).replace("\\r\\n", "\\n").strip("\\n")\n'
     '    if "\\n" not in v:\n'
     '        return f\'"{v}"\'\n'
     '    return "\\n" + "\\n".join("> " + ln for ln in v.split("\\n"))\n'
     'def audit_entry(stage, user_input, response, context=None, at=None):\n'
     '    """One audit.md entry in the template format (KADR-001). The caller appends it; nothing is rewritten."""\n'
     '    stage = " ".join(str(stage or "Interaction").split())\n'
     '    context = " ".join(str(context or "-").split())\n'
     '    return (f"\\n## {stage}\\n**Timestamp**: {at or now()}\\n**User Input**: {_audit_value(user_input)}\\n"\n'
     '            f"**AI Response**: {_audit_value(response)}\\n**Context**: {context}\\n---\\n")\n'
     'def schema_doc():'),
    (STATE, '"migrated_from": {"anyOf": [{"type": "null"}, obj(("paths", "commit"), ("note",))]}})',
     '"migrated_from": {"anyOf": [{"type": "null"}, obj(("paths", "commit"), ("note",))]},\n'
     '                              "project_type": {"enum": list(PROJECT_TYPES)}, "depth": {"enum": list(DEPTHS)},\n'
     '                              "units": {"type": "array", "items": obj(("name", "status"), ())}})'),
    (STATE, 'return {"id": s.get("id"), "phase": s.get("phase"), "approval": bool(s.get("approval"))}',
     'return {"id": s.get("id"), "phase": s.get("phase"), "approval": bool(s.get("approval")),\n'
     '            "conditional": s.get("conditional") is True}'),
    (STATE, '        st.update(status="skipped", note=note)\n        if adef[sid]:\n',
     '        if not adef[sid] and not any(d["id"] == sid and d.get("conditional") for d in defn):\n'
     '            if not by:  # KADR-001: only a conditional stage is skipped on the orchestrator\'s record alone\n'
     '                raise StateError("skipping a stage that is not conditional needs --by (the human who decided)")\n'
     '            note = f"{note} (skip decided by {by})"\n'
     '        st.update(status="skipped", note=note)\n        if adef[sid]:\n'),
    # ---- aisdlc.py: stages --check, state set-plan and audit
    (GEN, 'def cmd_workflows(args, kit):\n',
     'STAGE_REQUIRED = ["README.md", "common/process-overview.md", "common/state-and-audit.md", "common/approval-gates.md",\n'
     '                  "common/question-format.md", "common/content-validation.md", "common/depth-levels.md",\n'
     '                  "common/tooling-and-integrations.md", "common/custom-code-indexing.md", "planning/workspace-detection.md",\n'
     '                  "planning/requirements-analysis.md", "planning/user-stories.md", "planning/workflow-planning.md",\n'
     '                  "design/solution-design.md", "design/technical-design.md", "development/code-generation.md",\n'
     '                  "testing/build-and-test.md"]\n'
     'TEMPLATE_LEFTOVERS = re.compile(r"#\\[\\[file:|^inclusion:|sdlc-state\\.md|sdlc-docs/(requirements|design|implementation|testing|deployment|maintenance)/", re.M)\n'
     'MD_LINK = re.compile(r"\\]\\(([^)#\\s]+)(?:#[^)]*)?\\)")\n'
     '\n'
     'def check_stages(kit, wfs):\n'
     '    """ai-sdlc/stages/ (KADR-001): required guides, no template leftovers, links resolve, workflow guides and criteria."""\n'
     '    errs = []\n'
     '    root = kit / "stages"\n'
     '    if not root.is_dir():\n'
     '        return ["stages/: folder missing"]\n'
     '    for rel in STAGE_REQUIRED:\n'
     '        if not (root / rel).is_file():\n'
     '            errs.append(f"stages/{rel}: missing")\n'
     '    for f in sorted(root.rglob("*.md")):\n'
     '        rel = f.relative_to(root).as_posix()\n'
     '        text = f.read_text(encoding="utf-8-sig")\n'
     '        for m in TEMPLATE_LEFTOVERS.finditer(text):\n'
     '            errs.append(f"stages/{rel}: template construct left over: {m.group(0).strip()!r}")\n'
     '        for m in MD_LINK.finditer(text):\n'
     '            t = m.group(1)\n'
     '            if "://" not in t and not t.startswith(("mailto:", "/")) and not (f.parent / t).exists():\n'
     '                errs.append(f"stages/{rel}: broken link {t}")\n'
     '    for name, w in wfs.items():\n'
     '        for s in w.get("stages") or []:\n'
     '            where = f"workflow {name}: stage {s.get(\'id\')}"\n'
     '            g = s.get("guides")\n'
     '            if g is not None and (not isinstance(g, list) or not all(isinstance(x, str) for x in g)):\n'
     '                errs.append(f"{where}: guides must be a list of paths")\n'
     '                g = []\n'
     '            for x in g or []:\n'
     '                p = (root / x)\n'
     '                if "\\\\" in x or ":" in x or x.startswith("/") or ".." in x.split("/") or not p.is_file():\n'
     '                    errs.append(f"{where}: guide {x} not found under stages/")\n'
     '            c = s.get("conditional")\n'
     '            if c is not None and not isinstance(c, bool):\n'
     '                errs.append(f"{where}: conditional must be true or false")\n'
     '            if c is True and not str(s.get("criteria") or "").strip():\n'
     '                errs.append(f"{where}: a conditional stage needs criteria")\n'
     '            if s.get("criteria") and c is not True:\n'
     '                errs.append(f"{where}: criteria without conditional: true")\n'
     '    return errs\n'
     '\n'
     'def cmd_stages(args, kit):\n'
     '    errs = check_stages(kit, load_workflows(kit))\n'
     '    print("\\n".join(errs) if errs else "STAGES OK")\n'
     '    return 1 if errs else 0\n'
     '\n'
     'def cmd_workflows(args, kit):\n'),
    (GEN, 'errs = check_workflows(wfs, agents) + check_history(kit, wfs)\n    print("\\n".join(errs) if errs else "WORKFLOWS OK")',
     'errs = check_workflows(wfs, agents) + check_history(kit, wfs) + check_stages(kit, wfs)\n    print("\\n".join(errs) if errs else "WORKFLOWS OK")'),
    (GEN, '        if c == "resume":\n            print(st.resume_text(s))\n            return 0\n',
     '        if c == "audit":\n'
     '            text = args.user_input\n'
     '            if args.user_input_file:  # safer than a shell argument for verbatim text: "-" reads stdin\n'
     '                text = sys.stdin.read() if args.user_input_file == "-" else Path(args.user_input_file).read_text(encoding="utf-8-sig")\n'
     '            if not text or not args.response:\n'
     '                raise st.StateError("audit needs --user-input or --user-input-file, and --response (write \\"(none)\\" where there was no user input)")\n'
     '            entry = st.audit_entry(args.stage, text, args.response, args.context, args.at)\n'
     '            with st.Lock(folder), open(folder / "audit.md", "a", encoding="utf-8", newline="\\n") as fh:\n'
     '                fh.write(entry)\n'
     '            print(f"audit entry appended ({wid})")\n'
     '            return 0\n'
     '        if c == "resume":\n            print(st.resume_text(s))\n            return 0\n'),
    (GEN, '            elif c == "import":\n',
     '            elif c == "set-plan":\n'
     '                units = None if args.units is None else [x.strip() for x in args.units.split(",") if x.strip()]\n'
     '                s = st.set_plan(s, args.project_type, args.depth, units, args.at)\n'
     '            elif c == "import":\n'),
    (GEN, '"migrate-workflow", "import", "check", "render", "resume", "schema"])',
     '"migrate-workflow", "import", "check", "render", "resume", "schema", "set-plan", "audit"])'),
    (GEN, '    z.add_argument("--dry-run", action="store_true")\n',
     '    for o in ("project-type", "depth", "units", "user-input", "user-input-file", "response", "context"):  # set-plan and audit (KADR-001)\n'
     '        z.add_argument(f"--{o}")\n'
     '    z.add_argument("--dry-run", action="store_true")\n'),
    (GEN, '    z = sub.add_parser("state")\n',
     '    t = sub.add_parser("stages")\n    t.add_argument("--check", action="store_true", required=True)\n    z = sub.add_parser("state")\n'),
    (GEN, '"workflows": cmd_workflows, "state": cmd_state}', '"workflows": cmd_workflows, "state": cmd_state, "stages": cmd_stages}'),
    (GEN, 'python ai-sdlc/scripts/aisdlc.py workflows --check | --record\n',
     'python ai-sdlc/scripts/aisdlc.py workflows --check | --record\n  python ai-sdlc/scripts/aisdlc.py stages --check\n'),
    # ---- orchestrator agent: common rules as resources, new section
    (ORCH, "resources:\n  files: []\n", 'resources:\n  files:\n    - "ai-sdlc/stages/common/*.md"\n'),
    (ORCH, "- **Never** approve or accept anything, set `Approved`, `accepted`, `Verified` or `Done`, or fill in a reviewer, a decision or a date. Only a human does.\n",
     "- **Never** approve or accept anything, set `Approved`, `accepted`, `Verified` or `Done`, or fill in a reviewer, a decision or a date. Only a human does. "
     "The one exception is recording a decision the human gave in words: log the human's reply with `state audit` first, then run `state approve|reject --by <that human>` or, for a skip, `state skip --note <reason>` (`--by <that human>` when the stage is not conditional).\n"),
    (ORCH, '    - "skip a human approval"\n', '    - "skip a human approval"\n    - "record a decision the human did not give"\n'),
    (ORCH, "## Dispatch brief\n",
     "## Stage guides, planning and resuming\n"
     "The stage guides are in `ai-sdlc/stages/` (index: `ai-sdlc/stages/README.md`; the shared rules are loaded with you). A workflow stage names its guides in `guides:` in `ai-sdlc/workflows/<type>.yaml`.\n"
     "- **Start or resume.** Follow `ai-sdlc/stages/planning/workspace-detection.md`: a new workflow gets `aisdlc.py state init` and `state set-plan --project-type`; an existing one is resumed with `aisdlc.py state resume`. Never restart one silently.\n"
     "- **Stage owner.** Announce `Stage: <id>, owner: <agent>` before each stage. Put the guide path in the dispatch brief. Review and test are done only by the checker agents.\n"
     "- **Conditional stages.** After the previous approval, read the stage's `criteria` with the human and decide. A stage that does not run is recorded with `aisdlc.py state skip --note \"<reason>\"`. A skip without a reason is not allowed.\n"
     "- **Planning.** When the Architect returns the workflow plan, record its depth and units with `state set-plan` before the human gate; record any change the human asks for after it.\n"
     "- **Human gates.** Use the two-option block in `ai-sdlc/stages/common/approval-gates.md`, only for stages with `approval: true`. `Request Changes` is `state reject --note`; `Approve & Continue` is `state approve --by <name>`, run only after the human chose it in words.\n"
     "- **State for makers.** Makers without a shell report what they produced; you record it in `state.json` (`stage-done`, `set-plan`). A guide line such as 'mark the stage complete in state.json' is yours to carry out.\n"
     "- **Questions.** Clarifying questions go in a question file (`ai-sdlc/stages/common/question-format.md`), written by the maker, never asked in chat.\n"
     "- **Audit and metrics.** Append to the workflow's `audit.md` with `aisdlc.py state audit <id> --stage S --user-input-file - --response T --context T`, the human's raw words on stdin (never summarized, never pasted into the command line). Put measured numbers in the audit entry; write `unavailable` otherwise. No metrics writer exists yet.\n"
     "- **Rework.** After two rework cycles on one stage, stop and report the cause and options (`ai-sdlc/stages/common/state-and-audit.md`).\n"
     "- **Done.** A workflow is done only as `ai-sdlc/stages/common/process-overview.md` defines; otherwise report `BLOCKED` or `PARTIAL`.\n"
     "## Dispatch brief\n"),
    # ---- existing tests: the feature version bump, the stage after requirements, the migrated fixtures (0.2.0)
    (TEST_STATE, 'replace("version: 0.2.0", "version: 0.3.0")', 'replace("version: 0.3.0", "version: 0.4.0")'),
    (TEST_STATE, 'self.assertEqual(s2["workflow"]["version"], "0.3.0")', 'self.assertEqual(s2["workflow"]["version"], "0.4.0")'),
    (TEST_STATE, 'self.assertEqual(s["current_stage"], "adr")', 'self.assertEqual(s["current_stage"], self.defn[1]["id"])', 2),
    (TEST_STATE, '    s, defn = S.new_state(KIT, typ, n, "old", at=T0)\n    s["migrated_from"]',
     '    s, defn = S.new_state(KIT, typ, n, "old", at=T0)\n'
     '    if typ == "feature":  # migrated features keep workflow 0.2.0 (KADR-001 added stages in 0.3.0)\n'
     '        defn = S.definition(KIT, "feature", "0.2.0")\n'
     '        s["workflow"]["version"] = "0.2.0"\n'
     '        s["stages"] = [S._blank(d) for d in defn]\n'
     '    s["migrated_from"]'),
    # ---- steering: one row
    (CORE, "| Phase table (owners, reviewers, gates, human approvals) | `ai-sdlc/docs/phases.md` |\n",
     "| Phase table (owners, reviewers, gates, human approvals) | `ai-sdlc/docs/phases.md` |\n"
     "| Stage guides (how each stage is carried out, shared rules, examples) | `ai-sdlc/stages/` (index: `README.md`) |\n"),
]
# text appended to the end of a file (an error if the marker is already there)
APPENDS = {
    "ai-sdlc/docs/phases.md": "\n" + APPEND_MARK + "\n## Planning stages and stage guides (KADR-001, feature workflow 0.3.0)\n"
        "Two stages sit between requirements (phase 1) and the ADR (phase 2): `user-stories` (conditional, no human approval) and `workflow-planning` "
        "(Architect agent, Reviewer in plan mode, **human approval**). Workspace detection is done by the orchestrator at workflow start. "
        "The phase numbers above are unchanged. Each stage names its guide in `ai-sdlc/workflows/feature.yaml` (`guides:`); the guides are in `ai-sdlc/stages/`.\n",
    "ai-sdlc/docs/orchestration.md": "\n" + APPEND_MARK + "\n## Stage guides and conditional stages (KADR-001)\n"
        "The orchestrator loads the shared rules in `ai-sdlc/stages/common/` and reads a stage's guide when the stage starts. "
        "A conditional stage (`conditional: true`, with `criteria`) is evaluated with the human and either runs or is skipped with a recorded reason. "
        "Depth (minimal, standard, comprehensive), question files, the two-option human gate and honest metrics are defined in `ai-sdlc/stages/common/`. "
        "Review and test stay in the checker agents.\n",
    "ai-sdlc/docs/ARCHITECTURE.md": "\n" + APPEND_MARK + "\n## Stage guides (KADR-001)\n"
        "`ai-sdlc/stages/` holds the step-by-step guides for workflow stages, derived from the owner's lifecycle template. Workflow definitions reference them with `guides:`; "
        "`aisdlc.py stages --check` verifies them. Mapping to the original template: `ai-sdlc/docs/evidence/template-mapping.md`.\n",
}
# new line after the one line that starts with the given text
INSERT_AFTER = [
    (INDEX, "| [ADR-015](ADR-015-name-workflow-files-and-define-the-state-json-schema.md)",
     "| [KADR-001](KADR-001-integrate-the-lifecycle-template-as-stage-guides.md) | Integrate the owner's lifecycle template as stage guides | "
     "Guides in `ai-sdlc/stages/`, read by path; workflow stages name them; feature workflow 0.3.0 adds `user-stories` and `workflow-planning`; "
     "optional `project_type`, `depth`, `units` in `state.json` | proposed | all | none |"),
]


def compute(repo, list_files):
    repo = Path(repo)
    plan = Plan()
    cur, new = {}, {}

    def get(rel):
        if rel not in cur:
            f = repo / rel
            if not f.is_file():
                plan.errors.append("missing file: " + rel)
                cur[rel] = ("", False)
            else:
                cur[rel] = _lf(f.read_bytes())
        return cur[rel][0]

    def cn(rel):
        return new[rel] if rel in new else get(rel)

    for item in SUBS:
        rel, old, repl = item[:3]
        want = item[3] if len(item) > 3 else 1
        t = cn(rel)
        if t.count(old) != want:
            plan.errors.append("%s: expected %d match(es), found %d: %r" % (rel, want, t.count(old), old[:70]))
            continue
        new[rel] = t.replace(old, repl)
    for rel, text in APPENDS.items():
        t = cn(rel)
        if APPEND_MARK in t:
            plan.errors.append("%s: already has the s4a marker" % rel)
            continue
        new[rel] = t.rstrip("\n") + "\n" + text
    for rel, prefix, line in INSERT_AFTER:
        lines = cn(rel).split("\n")
        hits = [i for i, x in enumerate(lines) if x.startswith(prefix)]
        if len(hits) != 1:
            plan.errors.append("%s: expected 1 line starting %r, found %d" % (rel, prefix[:50], len(hits)))
            continue
        lines.insert(hits[0] + 1, line)
        new[rel] = "\n".join(lines)
    for f in sorted(PAYLOAD.rglob("*")):
        if not f.is_file():
            continue
        rel = f.relative_to(PAYLOAD).as_posix()
        text = f.read_bytes().decode("utf-8").replace("\r\n", "\n")
        if (repo / rel).is_file():
            if rel != "ai-sdlc/workflows/feature.yaml":
                plan.errors.append("payload file would overwrite an existing file: " + rel)
            get(rel)
            new[rel] = text
        else:
            plan.creates[rel] = text
    for rel, text in new.items():
        old = get(rel)
        if text != old:
            plan.edits[rel] = (old, text)
            plan.crlf[rel] = cur[rel][1]
    plan.final = {**{r: t for r, (o, t) in plan.edits.items()}, **plan.creates}
    tokens = [x.lower() for x in _lines(cn("ai-sdlc/config/product-tokens.txt"))]
    excl = _lines(cn(EXCL_FILE))
    for rel, text in plan.final.items():
        if rel.startswith("ai-sdlc/") and not _globmatch(rel, excl):
            low = text.lower()
            plan.leftover_hits += ["%s: %s" % (rel, t) for t in tokens if t in low]
    return plan


def protected_touched(repo, plan):
    """Planned files plus the copies written by init and the schema writer that match a protected pattern."""
    pats = protected_patterns(repo)
    extra = {INSTALLED[r] for r in INSTALLED if r in plan.edits} | {SCHEMA}
    return sorted(p for p in set(plan.edits) | set(plan.creates) | extra if any(x.search(p) for x in pats))
