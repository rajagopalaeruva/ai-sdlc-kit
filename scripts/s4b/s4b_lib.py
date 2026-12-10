"""S4b plan: brownfield discovery (KADR-002). Pure computation, no writes."""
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
INDEX = "ai-sdlc/docs/decisions/_index.md"
SCOPES = "ai-sdlc/config/scope-marks.yaml"
PROJECT = "sdlc-docs/knowledge/development/project.yaml"
APPEND_MARK = "<!-- s4b -->"
OVERWRITE_OK = {"ai-sdlc/workflows/discovery.yaml"}  # the 0.1.0 draft is replaced; its text is kept by git history
INSTALLED = {ORCH: ".kiro/agents/orchestrator-agent.json"}  # written by init (the other installed files are new)

CMD_DISCOVERY = '''def cmd_discovery(args, kit):
    """Brownfield discovery (KADR-002): ledger check, status, scan, approve, impact, run-commands."""
    root = Path(args.root).resolve()
    c = args.command
    try:
        if c == "check":
            errs = dc.check(root, args.strict)
            print("\\n".join(errs) if errs else "DISCOVERY OK")
            return 1 if errs else 0
        if c == "status":
            r = dc.status_report(root)
            if args.json:
                print(json.dumps(r, indent=2))
            else:
                print(f"facts: {r['facts']}; " + ", ".join(f"{k} {v}" for k, v in r["counts"].items()))
                for g in r["gaps"]:
                    print(f"gap {g['id']}: {g['reason']}: {g['claim'][:100]}" + (f" ({g['note']})" if g["note"] else ""))
                for e in r["ledger_errors"][:5]:
                    print("ledger error:", e)
            return 1 if r["ledger_errors"] else 0
        if c == "scan":
            n, old = dc.scan_into_ledger(root, args.refresh, args.at)
            print(f"scan: {n} facts written" + (f", {old} earlier scan facts replaced" if old else ""))
            return 0
        if c == "approve":
            n = dc.approve(root, args.items, args.by, args.note, args.at)
            print(f"approve: {n} approvals recorded")
            return 0
        if c == "impact":
            r = dc.impact(root, args.since, args.to, args.threshold)
            if args.json:
                print(json.dumps(r, indent=2))
            else:
                print(f"changed files in scope: {r['changed']}; stale facts: {len(r['stale_facts'])} (ratio {r['stale_ratio']}); advice: {r['advice']}")
                for k in ("docs_to_update", "full_triggers", "memory_records"):
                    print(f"{k}: {', '.join(r[k]) or 'none'}")
                print(f"files added with no fact: {r['unseen_total']}")
            return 0
        if c == "run-commands":
            doc = dc.run_commands(root, args.at)
            for x in doc["results"]:
                print(f"{x['name']}: " + ("unavailable" if x["exit_code"] is None else f"exit {x['exit_code']}") + f" ({x['seconds']}s)")
            print(f"results written to {dc.RESULTS}")
            return 0
    except dc.DiscoveryError as e:
        print(f"discovery {c}: {e}")
        return 1
    return 2
def check_policy(pol, wfs):'''

PARSER = '''    d = sub.add_parser("discovery")
    d.add_argument("command", choices=["check", "status", "scan", "approve", "impact", "run-commands"])
    d.add_argument("items", nargs="*")
    d.add_argument("--root", default=".")
    for o in ("since", "to", "by", "note", "at"):
        d.add_argument(f"--{o}")
    d.add_argument("--threshold", type=float, default=0.30)
    d.add_argument("--refresh", action="store_true")
    d.add_argument("--json", action="store_true")
    d.add_argument("--strict", action="store_true")
    args = ap.parse_args(argv)'''

ORCH_SECTION = (
    "## Discovery workflow (KADR-002)\n"
    "- **Commands are yours.** The makers and the validator-agent have no shell. Run `python ai-sdlc/scripts/aisdlc.py discovery scan` before `repository-discovery`, `discovery check` after every maker stage (hand its findings back to the maker), `discovery run-commands` after `build-test-deploy`, and `discovery status` for the validation reports.\n"
    "- **Validation.** Call `validator-agent` for the `validation` stage with the fact scope. Never ask a maker to validate its own facts.\n"
    "- **Approvals.** Recording a human decision is the same carve-out as for `state approve`: run `discovery approve F-... --by <name>` only after the human named those facts in words, and append the human's words to `audit.md`. You never approve on your own.\n"
    "- **Refresh.** For a change after a baseline, run `discovery impact --since <commit>`; a new `discovery-NNN` workflow covers the listed scope, or all of it when `full rediscovery` is advised.\n"
    "## Dispatch brief\n")

# (file, old text, new text[, expected matches])
SUBS = [
    (STATE, 'STATE_TYPES = ("feature", "bug")  # types that get a state.json now (ADR-015 D-1)',
     'STATE_TYPES = ("feature", "bug", "discovery")  # types that get a state.json now (ADR-015 D-1; discovery added by KADR-002)'),
    (GEN, "  python ai-sdlc/scripts/aisdlc.py stages --check\n",
     "  python ai-sdlc/scripts/aisdlc.py stages --check\n"
     "  python ai-sdlc/scripts/aisdlc.py discovery check|status|scan|approve|impact|run-commands [--root DIR]   (KADR-002)\n"),
    (GEN, "from aisdlc_lib import state as st  # noqa: E402\n", "from aisdlc_lib import state as st  # noqa: E402\nfrom aisdlc_lib import discovery as dc  # noqa: E402\n"),
    (GEN, '                  "testing/build-and-test.md"]',
     '                  "testing/build-and-test.md", "discovery/ledger-format.md", "discovery/repository-discovery.md", "discovery/code-analysis.md",\n'
     '                  "discovery/architecture-runtime.md", "discovery/build-test-deploy.md", "discovery/debt-risk.md", "discovery/validation.md",\n'
     '                  "discovery/baseline-approval.md"]'),
    (GEN, "def check_policy(pol, wfs):", CMD_DISCOVERY),
    (GEN, "    args = ap.parse_args(argv)", PARSER),
    (GEN, '"workflows": cmd_workflows, "state": cmd_state, "stages": cmd_stages}', '"workflows": cmd_workflows, "state": cmd_state, "stages": cmd_stages,\n            "discovery": cmd_discovery}'),
    (ORCH, "## Dispatch brief\n", ORCH_SECTION),
    ("ai-sdlc/scripts/tests/test_s1b.py", "def test_agents_in_sync_and_nine(self):", "def test_agents_in_sync_and_ten(self):"),
    ("ai-sdlc/scripts/tests/test_s1b.py", '.glob("*.md"))), 9)', '.glob("*.md"))), 10)'),
    ("ai-sdlc/scripts/tests/test_s3b.py", "def test_only_the_reviewer_is_trusted_by_the_orchestrator(self):", "def test_only_the_checkers_are_trusted_by_the_orchestrator(self):"),
    ("ai-sdlc/scripts/tests/test_s3b.py", '["trustedAgents"], ["reviewer-agent"])', '["trustedAgents"], ["reviewer-agent", "validator-agent"])'),
]
APPENDS = {
    "ai-sdlc/docs/phases.md": "\n" + APPEND_MARK + "\n## Brownfield discovery (KADR-002)\n"
        "The discovery workflow (`ai-sdlc/workflows/discovery.yaml`, 0.2.0) has seven stages in two phases of its own: `discovery` (five maker stages), `validation` (validator-agent) and `approval` (human baseline). "
        "It does not use phases 1 to 7 above. Facts are recorded in `sdlc-docs/knowledge/discovery/facts.jsonl`; see `ai-sdlc/stages/discovery/ledger-format.md`.\n",
    "ai-sdlc/docs/orchestration.md": "\n" + APPEND_MARK + "\n## Discovery (KADR-002)\n"
        "The checker of the discovery `validation` stage is `validator-agent`; it writes verdicts only. The orchestrator runs `aisdlc.py discovery run-commands`, `scan` and `check`; a human approves facts with `discovery approve`. "
        "After a baseline, `discovery impact --since <commit>` says which facts and documents are stale.\n",
    "ai-sdlc/docs/ARCHITECTURE.md": "\n" + APPEND_MARK + "\n## Brownfield discovery (KADR-002)\n"
        "`ai-sdlc/scripts/aisdlc_lib/discovery.py` implements the facts ledger, its checks, the scan and the impact analysis. Guides: `ai-sdlc/stages/discovery/`. Agent: `validator-agent`. Skill: `discovery-skill`.\n",
    PROJECT: "\n# Discovery (KADR-002): folders discovery reads, and the commands the orchestrator may run for validation (list form, no shell).\n"
        "discovery_roots:\n  - backend\n  - frontend\n  - README.md\n"
        "discovery_exclude:\n  - backend/target\n  - frontend/dist\n  - frontend/node_modules\n  - frontend/.angular\n"
        "validation_commands:\n  - name: backend-tests\n    cwd: backend\n    run: [\"mvn\", \"-q\", \"-B\", \"test\"]\n    timeout: 1200\n"
        "  - name: frontend-build\n    cwd: frontend\n    run: [\"npm\", \"run\", \"build\"]\n    timeout: 1200\n",
}
INSERT_AFTER = [
    (INDEX, "| [KADR-001](KADR-001-integrate-the-lifecycle-template-as-stage-guides.md)",
     "| [KADR-002](KADR-002-record-brownfield-discovery-as-facts-with-provenance.md) | Record brownfield discovery as facts with provenance | "
     "Facts ledger `facts.jsonl`, verdicts by `validator-agent`, approvals by a person; `aisdlc.py discovery`; discovery workflow 0.2.0 | proposed | all | none |"),
    (SCOPES, "  code-review-skill: framework", "  discovery-skill: framework"),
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
        if APPEND_MARK in t or (rel == PROJECT and "discovery_roots:" in t):
            plan.errors.append("%s: already has the s4b text" % rel)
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
        if not f.is_file() or "__pycache__" in f.parts:
            continue
        rel = f.relative_to(PAYLOAD).as_posix()
        text = f.read_bytes().decode("utf-8").replace("\r\n", "\n")
        if (repo / rel).is_file():
            if rel not in OVERWRITE_OK:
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
    """Planned files plus the copies written by init that match a protected pattern."""
    pats = protected_patterns(repo)
    extra = {INSTALLED[r] for r in INSTALLED if r in plan.edits}
    return sorted(p for p in set(plan.edits) | set(plan.creates) | extra if any(x.search(p) for x in pats))