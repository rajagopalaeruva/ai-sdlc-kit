"""S4c-fix plan: generated Kiro agents get toolsSettings.fs_write.allowedPaths, so non-interactive runs can write
inside an agent's paths and are refused outside them; architect-agent gets exact write_files for its discovery outputs.
Pure computation, no writes. Evidence: ai-sdlc-kit/spike/s4c_trust_probe.py, s4c_glob_probe.py (kiro-cli 3.10.0)."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "s3b"))
from s3b_lib import Plan, _lf, _globmatch, _lines, digest, protected_patterns  # noqa: E402,F401

PAYLOAD = HERE / "payload"
EXCL_FILE = "ai-sdlc/config/product-exclusions.txt"
GEN = "ai-sdlc/scripts/aisdlc.py"
ARCH = "ai-sdlc/agents/architect-agent.md"
APPEND_MARK = "<!-- s4c-fix -->"
OVERWRITE_OK = set()
INSTALLED = {ARCH: ".kiro/agents/architect-agent.json"}

# The discovery outputs the architect writes (ai-sdlc/stages/discovery/*.md). Exact paths: in allowedPaths '*' also matches '/'.
ARCH_FILES = [
    "sdlc-docs/knowledge/project-overview.md", "sdlc-docs/knowledge/technology-stack.md", "sdlc-docs/knowledge/repository-structure.md",
    "sdlc-docs/knowledge/development/coding-standards.md", "sdlc-docs/knowledge/development/design-patterns.md",
    "sdlc-docs/knowledge/development/build-instructions.md",
    "sdlc-docs/knowledge/architecture/module-inventory.md", "sdlc-docs/knowledge/architecture/api-inventory.md",
    "sdlc-docs/knowledge/architecture/database-inventory.md", "sdlc-docs/knowledge/architecture/current-architecture.md",
    "sdlc-docs/knowledge/architecture/component-diagram.md", "sdlc-docs/knowledge/architecture/service-dependencies.md",
    "sdlc-docs/knowledge/architecture/data-flow.md", "sdlc-docs/knowledge/architecture/integration-map.md",
    "sdlc-docs/knowledge/testing/test-strategy.md", "sdlc-docs/knowledge/testing/test-execution.md",
    "sdlc-docs/knowledge/testing/test-coverage.md", "sdlc-docs/knowledge/operations/deployment.md",
    "sdlc-docs/knowledge/security/security-baseline.md", "sdlc-docs/knowledge/security/dependency-risks.md",
    "sdlc-docs/knowledge/technical-debt/debt-inventory.md", "sdlc-docs/knowledge/technical-debt/improvement-backlog.md",
    "sdlc-docs/knowledge/discovery/facts.jsonl", "sdlc-docs/knowledge/discovery/confidence-and-gaps.md",
    "sdlc-docs/knowledge/discovery/discovery-report.md",
]

CHECK_OLD = '                bad("checker with edit needs write_paths")\n    return errs\n'
CHECK_NEW = ('                bad("checker with edit needs write_paths")\n'
             '        wf = a.get("write_files")\n'
             '        if wf is not None and (not isinstance(wf, list) or any(\n'
             '                not isinstance(x, str) or not re.fullmatch(r"[A-Za-z0-9_.-]+(/[A-Za-z0-9_.-]+)*", x) or ".." in x.split("/") for x in wf)):\n'
             '            bad("write_files must be a list of project-relative file paths without wildcards")\n'
             '    return errs\n')
EMIT_OLD = ('    for p in paths:\n'
            '        rules.append({"capability": "fs_write", "match": ["./" + p.strip("/") + "/**"], "effect": "allow"})\n'
            '    rules.append({"capability": "fs_read", "match": ["./**"], "effect": "allow"})\n'
            '    doc["permissions"] = {"rules": rules}\n')
EMIT_NEW = ('    allowed = [p.strip("/") + "/**" for p in paths] + list(a.get("write_files") or [])\n'
            '    for p in allowed:\n'
            '        rules.append({"capability": "fs_write", "match": ["./" + p], "effect": "allow"})\n'
            '    rules.append({"capability": "fs_read", "match": ["./**"], "effect": "allow"})\n'
            '    doc["permissions"] = {"rules": rules}\n'
            '    if allowed:  # S4c: kiro-cli --no-interactive auto-approves writes only through fs_write.allowedPaths (the rules alone are\n'
            '        # refused); writes outside the list are refused. In allowedPaths \'*\' also matches \'/\', so write_files are exact paths.\n'
            '        doc.setdefault("toolsSettings", {})["fs_write"] = {"allowedPaths": allowed}\n')

SUBS = [
    (GEN, CHECK_OLD, CHECK_NEW),
    (GEN, EMIT_OLD, EMIT_NEW),
    (ARCH, "version: 0.1.0\n", "version: 0.2.0\n"),
    (ARCH, "write_paths: []\n", "write_paths: []\nwrite_files:\n" + "".join('  - "%s"\n' % f for f in ARCH_FILES)),
]
APPENDS = {}
INSERT_AFTER = []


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

    for rel, old, repl in SUBS:
        t = cn(rel)
        if t.count(old) != 1:
            plan.errors.append("%s: expected 1 match, found %d: %r" % (rel, t.count(old), old[:70]))
            continue
        new[rel] = t.replace(old, repl)
    for f in sorted(PAYLOAD.rglob("*")):
        if not f.is_file() or "__pycache__" in f.parts:
            continue
        rel = f.relative_to(PAYLOAD).as_posix()
        text = f.read_bytes().decode("utf-8").replace("\r\n", "\n")
        if (repo / rel).is_file():
            plan.errors.append("payload file would overwrite an existing file: " + rel)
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
    extra = {INSTALLED[r] for r in INSTALLED if r in plan.edits} | {".kiro/agents/%s.json" % n for n in
                                                                   ("reviewer-agent", "tester-agent", "validator-agent")}
    return sorted(p for p in set(plan.edits) | set(plan.creates) | extra if any(x.search(p) for x in pats))
