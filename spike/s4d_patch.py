"""S4d: add `discovery baseline` (writes discovery-version.json). Run from ServiceForge/ on branch stage/S4d-baseline."""
import pathlib
import re


def patch(path, old, new, count=1):
    p = pathlib.Path(path)
    b = p.read_bytes().decode("utf-8")
    crlf = "\r\n" in b
    t = b.replace("\r\n", "\n")
    assert t.count(old) == count, (path, old[:40], t.count(old))
    t = t.replace(old, new)
    if crlf:
        t = t.replace("\n", "\r\n")
    p.write_bytes(t.encode("utf-8"))


D = "ai-sdlc/scripts/aisdlc_lib/discovery.py"
patch(D, '''  approvals.jsonl    written only by `discovery approve --by <person>` after a human said so.
''', '''  approvals.jsonl    written only by `discovery approve --by <person>` after a human said so.
  discovery-version.json  written only by `discovery baseline <workflow> --by <person>` once the baseline is approved.
''')
patch(D, '''# ---------- scan ----------
def _repo_name(root):''', '''# ---------- baseline version ----------
VERSION_KEYS = ("version", "commit", "date", "workflow", "facts", "by")
def read_version(root):
    p = Path(root) / VERSION
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except ValueError as e:
        raise DiscoveryError("%s is not valid JSON: %s" % (VERSION, e))
def baseline(root, workflow, by, at=None):
    """Record the approved baseline in discovery-version.json (KADR-002). Returns the document written.
    Needs a person, `check --strict` clean, the workflow's baseline-approval stage awaiting approval or done, and no uncommitted
    change under sdlc-docs/knowledge/ (the baseline describes committed files). An earlier baseline's ledger moves to history/<version>/."""
    root = Path(root)
    by = (by or "").strip()
    if not by or by.endswith("-agent"):
        raise DiscoveryError("baseline needs --by with the name of the person who approved (not an agent)")
    if not workflow:
        raise DiscoveryError("baseline needs the workflow id, for example discovery-001")
    errs = check(root, strict=True)
    if errs:
        raise DiscoveryError("check --strict must pass first (%d findings, first: %s)" % (len(errs), errs[0]))
    sp = root / "sdlc-docs/state/workflows" / workflow / "state.json"
    if not sp.exists():
        raise DiscoveryError("no state file for workflow %r" % workflow)
    st = {s.get("id"): s for s in json.loads(sp.read_text(encoding="utf-8")).get("stages", [])}.get("baseline-approval")
    if not st or st.get("status") not in ("awaiting_approval", "done"):
        raise DiscoveryError("stage baseline-approval of %s must be awaiting_approval or done (it is %s)" % (workflow, (st or {}).get("status", "missing")))
    dirty = [l for l in git(root, "status", "--porcelain", "-uall", "--", KNOW).stdout.splitlines() if l.strip()]
    if dirty:
        raise DiscoveryError("commit these first; the baseline describes committed files: %s" % "; ".join(dirty[:3]))
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    prev = read_version(root)
    version = 1
    if prev is not None:
        pv, pc = prev.get("version"), prev.get("commit")
        if not isinstance(pv, int) or not isinstance(pc, str) or not SHA.match(pc):
            raise DiscoveryError("%s is malformed; fix it before a new baseline" % VERSION)
        version = pv + 1
        old = git(root, "show", "%s:%s" % (pc, LEDGER), check=False)
        if old.returncode == 0:
            dest = root / HISTORY / str(pv)
            dest.mkdir(parents=True, exist_ok=True)
            (dest / "facts.jsonl").write_text(old.stdout, encoding="utf-8", newline="\\n")
    facts = sum(1 for l in (root / LEDGER).read_text(encoding="utf-8").splitlines() if l.strip())
    doc = {"version": version, "commit": head, "date": (at or now())[:10], "workflow": workflow, "facts": facts, "by": by}
    p = root / VERSION
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8", newline="\\n")
    return doc
# ---------- scan ----------
def _repo_name(root):''')
def patch_check_tail(path, new_tail):
    p = pathlib.Path(path)
    b = p.read_bytes().decode("utf-8")
    crlf = "\r\n" in b
    t = b.replace("\r\n", "\n")
    m = re.search(r"\n    return errs\n(\n*)# ---------- effective status ----------", t)
    assert m, "check() tail not found"
    t = t[:m.start()] + "\n" + new_tail + "\n" + m.group(1) + "# ---------- effective status ----------" + t[m.end():]
    if crlf:
        t = t.replace("\n", "\r\n")
    p.write_bytes(t.encode("utf-8"))


patch_check_tail(D, '''    try:
        v = read_version(root)
    except DiscoveryError as e:
        errs.append(str(e))
        v = None
    if v is not None:
        w = VERSION
        if not isinstance(v, dict) or set(v) != set(VERSION_KEYS):
            errs.append("%s: keys must be exactly %s" % (w, list(VERSION_KEYS)))
        else:
            if not isinstance(v["version"], int) or isinstance(v["version"], bool) or v["version"] < 1:
                errs.append("%s: version must be an integer, 1 or more" % w)
            if not isinstance(v["commit"], str) or not SHA.match(v["commit"]):
                errs.append("%s: commit must be a git hash" % w)
            if not isinstance(v["date"], str) or not STAMP.match(v["date"]):
                errs.append("%s: date must be a date or timestamp" % w)
            if not isinstance(v["facts"], int) or isinstance(v["facts"], bool) or v["facts"] < 0:
                errs.append("%s: facts must be a count" % w)
            for k in ("workflow", "by"):
                if not isinstance(v[k], str) or not v[k].strip():
                    errs.append("%s: %s must be a non-empty string" % (w, k))
    return errs''')

A = "ai-sdlc/scripts/aisdlc.py"
patch(A, "discovery check|status|scan|approve|impact|run-commands [--root DIR]", "discovery check|status|scan|approve|baseline|impact|run-commands [--root DIR]")
patch(A, '''        if c == "impact":
            r = dc.impact(''', '''        if c == "baseline":
            if len(args.items) != 1:
                raise dc.DiscoveryError("baseline takes one workflow id, for example discovery-001")
            d = dc.baseline(root, args.items[0], args.by, args.at)
            print("baseline: version %d, commit %s, %d facts, written to %s" % (d["version"], d["commit"][:10], d["facts"], dc.VERSION))
            return 0
        if c == "impact":
            r = dc.impact(''')
patch(A, 'choices=["check", "status", "scan", "approve", "impact", "run-commands"]', 'choices=["check", "status", "scan", "approve", "baseline", "impact", "run-commands"]')
patch(A, "ledger check, status, scan, approve, impact, run-commands.", "ledger check, status, scan, approve, baseline, impact, run-commands.")

M = "ai-sdlc/stages/discovery/baseline-approval.md"
patch(M, '''### Step 3: Write the baseline version
Write `sdlc-docs/knowledge/discovery/discovery-version.json` with `version` (a counter; the first baseline is 1), `commit` (the commit the baseline describes), `date`, `workflow` and `facts` (the number of facts). Keep the previous ledger of an earlier baseline in `sdlc-docs/knowledge/discovery/history/<version>/`.''',
      '''### Step 3: Write the baseline version
Commit everything under `sdlc-docs/knowledge/`, run `state stage-start` and `state stage-done` for this stage if it is still pending, then run `python ai-sdlc/scripts/aisdlc.py discovery baseline <workflow-id> --by "<name>"`. The script writes `sdlc-docs/knowledge/discovery/discovery-version.json` (`version`, a counter starting at 1; `commit`, the HEAD it describes; `date`; `workflow`; `facts`; `by`) and moves an earlier baseline's ledger to `sdlc-docs/knowledge/discovery/history/<version>/`. It refuses unless `discovery check --strict` passes. No agent writes this file. Commit the result.''')
print("patched")
