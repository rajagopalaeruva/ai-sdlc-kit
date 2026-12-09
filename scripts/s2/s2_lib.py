"""Planning for stage S2 (ADR-012, ADR-015): moves, rewrites, new files, migrated state. Reads the repo, writes nothing.
Standard library plus the kit's aisdlc_lib.state.
"""
import datetime
import json
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from aisdlc_lib import state as st  # noqa: E402
from s2_edits import EDITS, WF  # noqa: E402

KNOWLEDGE = "sdlc-docs/knowledge"
PRODUCT_ADR_DIR = f"{KNOWLEDGE}/architecture/decisions"
MEMORY = "sdlc-docs/memory"
KNOWLEDGE_DIRS = ["architecture", "development", "testing", "migration", "operations", "security", "technical-debt", "discovery"]
SKIP_DIRS = {".git", "node_modules", ".venv", "target", "dist", "build", ".angular", "__pycache__"}
MIGRATED_NOTE = "S2 import (ADR-015 D-7)"


class Abort(SystemExit):
    pass


def read(repo, rel):
    return (Path(repo) / rel).read_bytes().decode("utf-8-sig").replace("\r\n", "\n")


def eol_of(text):
    return "\r\n" if "\r\n" in text else "\n"


def apply_text_edits(old, items, label, errors):
    eol = eol_of(old)
    text, count = old, 0
    for a, b, expected in items:
        a, b = a.replace("\n", eol), b.replace("\n", eol)
        got = text.count(a)
        if got != expected:
            errors.append("%s: expected %d match(es), found %d for: %r" % (label, expected, got, a[:70]))
            continue
        text, count = text.replace(a, b), count + got
    return text, count


# ---------- git dates ----------
def _utc(iso):
    d = datetime.datetime.fromisoformat(iso.strip())
    return d.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


STRICT_GIT = False  # --apply sets it: dates must come from git, not from file modification times


def git_dates(repo, rel):
    """(first, last) commit time of a file as UTC ISO strings; falls back to the file's modification time."""
    try:
        p = subprocess.run(["git", "log", "--format=%cI", "--", rel], cwd=repo, capture_output=True, text=True, timeout=30)
        lines = [x for x in p.stdout.splitlines() if x.strip()]
        if p.returncode == 0 and lines:
            return _utc(lines[-1]), _utc(lines[0])
    except (OSError, subprocess.SubprocessError, ValueError):
        pass
    if STRICT_GIT:
        raise Abort("no git history for %s; --apply takes dates from git" % rel)
    m = datetime.datetime.fromtimestamp((Path(repo) / rel).stat().st_mtime, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return m, m


def git_head(repo):
    try:
        p = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=repo, capture_output=True, text=True, timeout=10)
        if p.returncode == 0 and p.stdout.strip():
            return p.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        pass
    return "unknown"


# ---------- the moves ----------
def list_moves(repo):
    """[(old, new)] for every file S2 moves. Only files that exist are listed."""
    repo = Path(repo)
    out = []

    def files(folder, pattern):
        d = repo / folder
        return sorted(f.name for f in d.iterdir() if f.is_file() and re.match(pattern, f.name)) if d.is_dir() else []
    for n in files("pipeline/features", r"^feature-\d+-.+\.md$"):
        num = int(re.match(r"feature-(\d+)-", n).group(1))
        out.append((f"pipeline/features/{n}", f"{WF}/feature-{num:03d}/spec.md"))
    for n in files("pipeline/plans", r"^feature-\d+-plan\.md$"):
        num = int(re.match(r"feature-(\d+)-", n).group(1))
        out.append((f"pipeline/plans/{n}", f"{WF}/feature-{num:03d}/plan.md"))
    for n in files("pipeline/decisions", r"^feature-\d+-decisions\.md$"):
        num = int(re.match(r"feature-(\d+)-", n).group(1))
        out.append((f"pipeline/decisions/{n}", f"{WF}/feature-{num:03d}/decisions.md"))
    for n in files("pipeline/bugs", r"^bug-\d+-.+\.md$"):
        num = int(re.match(r"bug-(\d+)-", n).group(1))
        out.append((f"pipeline/bugs/{n}", f"{WF}/bug-{num:03d}/bug.md"))
    for n in files("pipeline/decisions/adr", r"^ADR-00[1-5]-.+\.md$"):
        out.append((f"pipeline/decisions/adr/{n}", f"{PRODUCT_ADR_DIR}/{n}"))
    for n in ("booking-conflicts.md", "api-error-contract.md"):
        if (repo / "pipeline/rules" / n).is_file():
            out.append((f"pipeline/rules/{n}", f"{KNOWLEDGE}/development/{n}"))
    # Derived files (extracted store, sync.log, .sync.lock) stay behind: the memory hook rebuilds them in the new folder.
    if (repo / "pipeline/memory/memory_store.json").is_file():
        out.append(("pipeline/memory/memory_store.json", f"{MEMORY}/memory_store.json"))
    for n in files("pipeline/runs", r"^.+\.md$"):
        out.append((f"pipeline/runs/{n}", f"sdlc-docs/state/runs/{n}"))
    for n in ("extract-sources.json", "replay-seed.json"):
        if (repo / "tools/memory_pipeline/data" / n).is_file():
            out.append((f"tools/memory_pipeline/data/{n}", f"{MEMORY}/config/{n}"))
    if (repo / "pipeline/config/memory-project.json").is_file():
        out.append(("pipeline/config/memory-project.json", f"{MEMORY}/config/memory-project.json"))
    return out


# ---------- indexes ----------
def _sections(text):
    parts = re.split(r"(?m)^(?=## )", text)
    return parts[0], {p.split("\n", 1)[0][3:].strip(): p for p in parts[1:]}, [p.split("\n", 1)[0][3:].strip() for p in parts[1:]]


def split_index(text, pathmap, expect_product=5):
    """Return (new framework index text, product index text) from the old combined index. LF in, LF out."""
    head, secs, order = _sections(text)
    need = ["Index", "Features without ADRs", "Considered but not written as ADRs (Feature 2)",
            "Open questions for the human reviewer", "Developer gate", "Traceability note"]
    missing = [n for n in need if n not in secs]
    if missing:
        raise Abort("the ADR index has changed; missing sections: %s" % missing)
    lines = secs["Index"].rstrip("\n").split("\n")[1:]
    table = [ln for ln in lines if ln.startswith("|")]
    other = [ln for ln in lines if ln.strip() and not ln.startswith("|")]
    if other:
        raise Abort("unexpected text inside the index table section: %r" % other[:2])
    thead, rows = table[:2], table[2:]
    prod, frame, pointers = [], [], []
    for ln in rows:
        m = re.match(r"^\|\s*\[ADR-(\d+)\]\(([^)]+)\)\s*\|\s*([^|]*?)\s*\|(.*)$", ln)
        if not m:
            raise Abort("cannot read index row: %r" % ln[:80])
        num = int(m.group(1))
        if 1 <= num <= 5:
            prod.append(ln)
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            link = "../../../" + PRODUCT_ADR_DIR + "/" + m.group(2)
            pointers.append("| ADR-%03d | %s | Moved to the product index: [%s](%s). | moved | %s | %s |" % (
                num, cells[1], m.group(2), link, cells[4], cells[5] if len(cells) > 5 else ""))
        else:
            frame.append(ln)
    if len(prod) != expect_product:
        raise Abort("expected %d product ADR rows (ADR-001 to ADR-005) in the index, found %d" % (expect_product, len(prod)))
    # Open questions: rows about ADR-001 to ADR-005 go to the product index
    oq = secs["Open questions for the human reviewer"].rstrip("\n").split("\n")
    oq_head = [x for x in oq[1:] if x.startswith("|")][:2]
    oq_rows = [x for x in oq[1:] if x.startswith("|")][2:]
    oq_prod = [x for x in oq_rows if re.match(r"^\|[^|]*\|\s*ADR-00[1-5]\s*\|", x)]
    oq_frame = [x for x in oq_rows if x not in oq_prod]

    def replace_paths(t):
        for old, new in sorted(pathmap.items(), key=lambda kv: -len(kv[0])):
            t = t.replace(old, new)
        return t
    first, rest = head.split("\n", 1)
    prod_head = ("# Architecture Decision Records (product) - index\n"
                 "Product ADRs of ServiceForge (ADR-001 to ADR-005), moved here by stage S2 (ADR-012). Framework ADRs stay in "
                 "`pipeline/decisions/adr/_index.md` until S3. The text below is the one the combined index had.\n" + rest)
    product = [prod_head.rstrip("\n"), "## Index", *thead, *prod, "",
               secs["Features without ADRs"].rstrip("\n"), "",
               secs["Considered but not written as ADRs (Feature 2)"].rstrip("\n"), "",
               "## Open questions for the human reviewer", *oq_head, *oq_prod, "",
               secs["Developer gate"].rstrip("\n"), "", secs["Traceability note"].rstrip("\n"), ""]
    product_text = replace_paths("\n".join(product))
    moved_note = ("## Moved to the product index\n"
                  "Stage S2 (ADR-012) moved ADR-001 to ADR-005 and these sections to "
                  "[sdlc-docs/knowledge/architecture/decisions/_index.md](../../../%s/_index.md): Features without ADRs, "
                  "Considered but not written as ADRs (Feature 2), Developer gate, Traceability note, and the open questions about "
                  "ADR-001 to ADR-005 (Q-A, Q-B). The Developer gate reads that index.\n" % PRODUCT_ADR_DIR)
    out = [head.rstrip("\n"), "## Index", *thead, *frame[:0]]
    # framework rows keep their order; pointer rows for the moved ADRs go first (they carry the lowest numbers)
    ordered = []
    for ln in rows:
        m = re.match(r"^\|\s*\[ADR-(\d+)\]", ln)
        num = int(m.group(1))
        ordered.append(pointers[prod.index(ln)] if 1 <= num <= 5 else ln)
    out += ordered
    out += ["", "## Open questions for the human reviewer", *oq_head, *oq_frame, "", moved_note]
    return "\n".join(out) + "\n", product_text


# ---------- relative links ----------
LINK = re.compile(r"\]\(([^)\s#]+)(?:#[^)]*)?\)")


def list_md(repo):
    repo = Path(repo)
    out = []
    for root, dirs, files in os.walk(repo):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            if f.endswith(".md"):
                out.append(Path(root, f).relative_to(repo).as_posix())
    return sorted(out)


def link_breaks(repo, moves, creates, overrides=None):
    """Relative links that resolve today and would not after S2: [(file, link)]. Simulated, nothing is written."""
    repo = Path(repo)
    mv = dict(moves)
    dst = set(mv.values()) | set(creates)
    src = set(mv)

    def exists_after(p):
        if p in dst:
            return True
        if p in src:
            return False
        return (repo / p).is_file()
    breaks = []
    for f in list_md(repo):
        try:
            text = overrides[f] if overrides and f in overrides else (repo / f).read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError):
            continue
        new_f = mv.get(f, f)
        for m in LINK.finditer(text):
            link = m.group(1)
            if re.match(r"^[a-z][a-z0-9+.-]*:", link, re.I) or link.startswith("/"):
                continue
            tgt_old = os.path.normpath(os.path.join(os.path.dirname(f), link)).replace("\\", "/")
            if not (repo / tgt_old).is_file():
                continue  # already broken or not a file
            tgt_new = os.path.normpath(os.path.join(os.path.dirname(new_f), link)).replace("\\", "/")
            if not exists_after(tgt_new):
                breaks.append((new_f, link))
    return sorted(set(breaks))


def actual_breaks(repo, since_files):
    """Links in the given files (post-S2 paths) whose target is not a file: [(file, link)]."""
    repo = Path(repo)
    out = []
    for f in since_files:
        p = repo / f
        if not p.is_file():
            continue
        for m in LINK.finditer(p.read_text(encoding="utf-8-sig")):
            link = m.group(1)
            if re.match(r"^[a-z][a-z0-9+.-]*:", link, re.I) or link.startswith("/"):
                continue
            tgt = os.path.normpath(os.path.join(os.path.dirname(f), link))
            if not (repo / tgt).is_file():
                out.append((f, link))
    return sorted(set(out))


# ---------- migrated workflow state (ADR-015 D-7) ----------
SKIP_NOTE_F1 = "pre-baked reference; no pipeline records of this stage exist"


def _stage_rows(table):
    return [dict(id=i, status=s, approval=a, note=n, files=f, art=ar) for i, s, a, n, f, ar in table]


def build_state(kit, typ, n, slug, title, rows, wf_status, old_paths, head, repo):
    """rows: list of dict(id, status, approval, note, files(old rels for the completed date), art(new rels))."""
    dates = {p: git_dates(repo, p) for p in old_paths}
    created = min(v[0] for v in dates.values())
    updated = max(v[1] for v in dates.values())
    s, defn = st.new_state(kit, typ, n, slug, title=title, at=created)
    s["updated"] = updated
    s["status"] = wf_status
    by_id = {r["id"]: r for r in rows}
    for stage in s["stages"]:
        r = by_id.get(stage["id"])
        if not r:
            continue
        stage["status"] = r["status"]
        if r["approval"]:
            stage["approval"] = {"state": r["approval"]}
        stage["note"] = r["note"]
        if r["status"] == "done":
            stage["attempts"] = 1
            stage["completed"] = max((dates[p][1] for p in r["files"] if p in dates), default=updated)
        if r["art"]:
            stage["artifacts"] = [{"path": p} for p in r["art"]]
    open_ids = [x["id"] for x in s["stages"] if x["status"] not in ("done", "skipped")]
    s["current_stage"] = open_ids[0] if open_ids else None
    s["migrated_from"] = {"paths": sorted(old_paths), "commit": head, "note": MIGRATED_NOTE}
    s["checkpoint"] = None
    errs = st.validate(s, defn, s["id"])
    if errs:
        raise Abort("state for %s is invalid: %s" % (s["id"], "; ".join(errs)))
    return s


def _title(text):
    m = re.search(r"(?m)^# (.+)$", text)
    return m.group(1).strip() if m else None


def migrated_states(repo, kit, moves, head):
    """Per-record stage tables with the evidence found (the owner reads them in the dry run). Returns [(state, evidence_lines)]."""
    repo = Path(repo)
    mv = dict(moves)
    out = []
    old_index = read(repo, "pipeline/decisions/adr/_index.md")
    adr_info = {}
    for old, new in moves:
        if old.startswith("pipeline/decisions/adr/ADR-"):
            fm = re.match(r"^---\n(.*?)\n---", read(repo, old), re.S)
            fm = fm.group(1) if fm else ""
            feat = re.search(r"^feature:\s*(\S+)", fm, re.M)
            stat = re.search(r"^status:\s*(\S+)", fm, re.M)
            adr_info[old] = (feat.group(1) if feat else None, stat.group(1) if stat else None)

    # features
    for old, new in moves:
        m = re.match(r"pipeline/features/feature-(\d+)-(.+)\.md$", old)
        if not m:
            continue
        n, slug = int(m.group(1)), m.group(2)
        spec = read(repo, old)
        word = st._word(st._status_cell(repo / old), st.SPEC_WORDS)
        plan_old = next((o for o, _ in moves if o == f"pipeline/plans/feature-{n}-plan.md"), None)
        dec_old = next((o for o, _ in moves if o == f"pipeline/decisions/feature-{n}-decisions.md"), None)
        adr_olds = sorted(o for o, (feat, _) in adr_info.items() if feat == str(n))
        no_adr_row = bool(re.search(rf"(?m)^\|\s*{n}\s*\|", _sec(old_index, "Features without ADRs")))
        old_paths = [old] + ([plan_old] if plan_old else []) + ([dec_old] if dec_old else []) + adr_olds
        ev = []
        if n == 1:
            if word != "Pre" or plan_old or not no_adr_row:
                raise Abort("feature 1 no longer matches the D-7 expectation (spec Status Pre, no plan, a 'Features without ADRs' row): "
                            "status=%r plan=%s row=%s" % (word, bool(plan_old), no_adr_row))
            ev = ["spec Status is 'Pre' (pre-baked reference)", "no plan file", "index row 'Features without ADRs' for feature 1"]
            table = [("requirements", "done", "migrated", "", [old], [mv[old]]),
                     ("adr", "skipped", "not_required", SKIP_NOTE_F1, [], []),
                     ("design-review", "skipped", "migrated", SKIP_NOTE_F1, [], []),
                     ("plan", "skipped", "migrated", SKIP_NOTE_F1, [], []),
                     ("build", "skipped", "not_required", SKIP_NOTE_F1, [], []),
                     ("test", "skipped", "migrated", SKIP_NOTE_F1, [], []),
                     ("review", "skipped", "migrated", SKIP_NOTE_F1, [], [])]
        elif n == 2:
            plan_text = read(repo, plan_old) if plan_old else ""
            plan_word = st._word(st._status_cell(repo / plan_old), ("In Progress", "Approved", "Done", "Draft", "In Review")) if plan_old else None
            tasks = st._tasks(repo / plan_old) if plan_old else []
            adr_ok = bool(adr_olds) and all(adr_info[o][1] == "accepted" for o in adr_olds)
            has_merge = bool(re.search(r"(?m)^### 6\.1\b", plan_text)) and bool(re.search(r"(?i)merge[^\n]*approv|approv[^\n]*merge", plan_text))
            if word != "Verified" or plan_word != "Done" or not adr_ok or not tasks or any(t not in ("Built", "Verified") for t in tasks) or "Verified" not in tasks:
                raise Abort("feature 2 no longer matches the D-7 expectation: spec=%r plan=%r adrs_accepted=%s tasks=%s" % (
                    word, plan_word, adr_ok, sorted(set(tasks))))
            ev = ["spec Status is 'Verified'", "plan Status is 'Done' and all %d tasks Built or Verified (%d Verified)" % (len(tasks), tasks.count("Verified")),
                  "%d ADRs of feature 2, all accepted" % len(adr_olds),
                  "ADR index: ADR-000 to ADR-005 have no Design review table (accepted before it existed)",
                  "plan section 6.1 and a merge approval line" if has_merge else "no plan section 6.1 with a merge approval: review is skipped"]
            note_dr = "ADR-001 to ADR-005 were accepted before design review existed (ADR index)"
            table = [("requirements", "done", "migrated", "", [old], [mv[old]]),
                     ("adr", "done", "not_required", "", adr_olds, [mv[o] for o in adr_olds]),
                     ("design-review", "skipped", "migrated", note_dr, [], []),
                     ("plan", "done", "migrated", "", [plan_old], [mv[plan_old]]),
                     ("build", "done", "not_required", "", [plan_old], [mv[plan_old]]),
                     ("test", "done", "migrated", "", [plan_old], [mv[plan_old]]),
                     ("review", "done" if has_merge else "skipped", "migrated",
                      "" if has_merge else "no merge approval found in the plan", [plan_old], [mv[plan_old]] if has_merge else [])]
        else:
            raise Abort("no migration table for feature %d; add one before running S2" % n)
        rows = _stage_rows(table)
        title = _title(spec)
        s = build_state(kit, "feature", n, slug, title, rows, "done", old_paths, head, repo)
        out.append((s, ev, table))

    # bugs
    heads = {"reproduce": r"reproduc", "fix-proposal": r"root cause|fix option|fix", "regression-test": r"regression",
             "implement": r"artifacts|implemented|resolution", "verify": r"regression|verification"}
    for old, new in moves:
        m = re.match(r"pipeline/bugs/bug-(\d+)-(.+)\.md$", old)
        if not m:
            continue
        n, slug = int(m.group(1)), m.group(2)
        text = read(repo, old)
        word = st._word(st._status_cell(repo / old), st.BUG_ORDER + ["Deferred"])
        expect = {1: "Verified", 2: "Closed", 3: "Closed", 4: "Deferred"}.get(n)
        if word != expect:
            raise Abort("bug %d has status %r; the D-7 table expects %r. Update the table (ADR-015 D-7) before running S2." % (n, word, expect))
        titles = [h.lower() for h in re.findall(r"(?m)^##+ (.+)$", text)]
        ev = ["bug Status word is %r" % word]
        if word in ("Verified", "Closed"):
            table = [("triage", "done", "migrated", "", [old], [mv[old]])]
            for sid in ("reproduce", "fix-proposal", "regression-test", "implement", "verify"):
                has = any(re.search(heads[sid], t) for t in titles)
                appr = "migrated" if sid in ("fix-proposal", "verify") else "not_required"
                table.append((sid, "done" if has else "skipped", appr,
                              "" if has else "no section for this stage in the record", [old], [mv[old]] if has else []))
                ev.append("%s: %s" % (sid, "section found" if has else "no section: skipped"))
            wf = "done"
        elif word == "Deferred":
            table = [("triage", "done", "migrated", "", [old], [mv[old]])]
            ev.append("deferred: triage done, later stages not reached")
            wf = "deferred"
        else:
            raise Abort("bug %d has status %r; no migration rule for it" % (n, word))
        rows = _stage_rows(table)
        if wf == "deferred":
            s = build_state(kit, "bug", n, slug, _title(text), rows, wf, [old], head, repo)
        else:
            s = build_state(kit, "bug", n, slug, _title(text), rows, wf, [old], head, repo)
        out.append((s, ev, table))
    return out


def _sec(text, name):
    _, secs, _ = _sections(text.replace("\r\n", "\n"))
    return secs.get(name, "")


def audit_md(s, stamp):
    return ("# Audit: %s\n\nAppend-only. Entry format: timestamp, user input (verbatim), AI response, context.\n\n"
            "## Migration (stage S2)\n**Timestamp**: %s\n**User Input**: \"(not recorded: migrated record)\"\n"
            "**AI Response**: \"Record moved by git mv from %s; state.json imported with migrated stage values (ADR-015 D-7).\"\n"
            "**Context**: stage S2 of the layer separation (ADR-012), commit %s\n---\n" % (
                s["id"], stamp, ", ".join(s["migrated_from"]["paths"]), s["migrated_from"]["commit"]))


def metrics_md(s):
    return "# Metrics: %s\n\nAll values are `unavailable`: migrated record that predates metrics (ADR-015 D-2).\n" % s["id"]


# ---------- path map ----------
def path_map_md(moves, breaks, stamp):
    rows = ["| Old path | New path |", "|---|---|"] + ["| `%s` | `%s` |" % (o, n) for o, n in moves]
    br = ["| File (new path) | Relative link that no longer resolves |", "|---|---|"] + ["| `%s` | `%s` |" % b for b in breaks]
    return ("# Path map\n\nOld path to new path for every file moved by the layer separation (ADR-012). Accepted ADRs and moved "
            "records that cite old paths stay as written; use this table to follow them. No stub files were left behind.\n\n"
            "## Stage S2 (%s)\n\n" % stamp + "\n".join(rows) + "\n\n"
            "Not moved in S2: `pipeline/validation/tester-agent/` holds no tracked file (placed by a later stage if it gets one); "
            "framework files (`pipeline/*.md`, templates, agents, skills, scripts, guardrails, memory design documents, framework ADRs) move in S3. "
            "Until then guards and gates also search `pipeline/decisions/adr` (config key `extra_adr_dirs`).\n\n"
            "## Known broken relative links after S2\n\nLinks inside moved or unmoved Markdown files that resolved before S2 and do not now. "
            "They are not edited (ADR-012 D3, D5). A new entry is a failure of the S2 link check.\n\n" + "\n".join(br) + "\n")


# ---------- memory data rewrites ----------
def source_path_rewrite(text, pathmap, label, errors):
    """Rewrite "source_path" values (keeping #anchors). Returns (text, count)."""
    count = 0
    for old, new in pathmap.items():
        a, b = '"source_path": "%s' % old, '"source_path": "%s' % new
        n = text.count(a)
        count += n
        text = text.replace(a, b)
    left = re.findall(r'"source_path":\s*"(pipeline/(?:features|plans|bugs|decisions|rules)/[^"#]+)', text)
    if left:
        errors.append("%s: source_path values still on old paths: %s" % (label, sorted(set(left))))
    return text, count


SOURCES_EDITS = [
    ('"path": "pipeline/decisions/feature-1-decisions.md"', '"path": "%s/feature-001/decisions.md"' % WF, 1),
    ('"path": "pipeline/decisions/feature-2-decisions.md"', '"path": "%s/feature-002/decisions.md"' % WF, 1),
    ('    { "kind": "adr-index", "path": "pipeline/decisions/adr/_index.md",\n      "defaultDate": "2026-11-17" },\n',
     '    { "kind": "adr-index", "path": "%s/_index.md",\n      "defaultDate": "2026-11-17" },\n'
     '    { "kind": "adr-index", "path": "pipeline/decisions/adr/_index.md",\n      "defaultDate": "2026-11-17" },\n' % PRODUCT_ADR_DIR, 1),
    ('"path": "pipeline/rules/booking-conflicts.md"', '"path": "%s/development/booking-conflicts.md"' % KNOWLEDGE, 1),
    ('"path": "pipeline/rules/api-error-contract.md"', '"path": "%s/development/api-error-contract.md"' % KNOWLEDGE, 1),
    ('"dir": "pipeline/bugs"', '"dir": "%s"' % WF, 1),
]
PROJECT_EDITS = [
    ('"seedFile": "tools/memory_pipeline/data/replay-seed.json"', '"seedFile": "%s/config/replay-seed.json"' % MEMORY, 1),
    ('"sourcesFile": "tools/memory_pipeline/data/extract-sources.json"', '"sourcesFile": "%s/config/extract-sources.json"' % MEMORY, 1),
]


# ---------- the plan ----------
class Plan:
    def __init__(self):
        self.moves = []
        self.edits = {}      # rel (post-move) -> (old, new, count) for files that exist and are edited in place
        self.rewrites = {}   # rel (post-move) -> (old_text, new_text, count) for moved files changed by code
        self.creates = {}    # rel -> text
        self.states = []     # [(state, evidence, table)]
        self.breaks = []
        self.head = "unknown"
        self.errors = []
        self.empty_dirs = []


def compute(repo, kit, require_git=False):
    global STRICT_GIT
    STRICT_GIT = require_git
    repo = Path(repo)
    plan = Plan()
    plan.head = git_head(repo)
    plan.moves = list_moves(repo)
    if not plan.moves:
        raise Abort("nothing to move: S2 may already have run")
    mv = dict(plan.moves)
    pathmap = {o: n for o, n in plan.moves if re.match(r"pipeline/(features|plans|bugs|decisions|rules)/", o)}
    errors = plan.errors
    # exact-text edits (files that are not moved)
    for rel, items in EDITS.items():
        f = repo / rel
        if not f.is_file():
            errors.append("missing file: " + rel)
            continue
        old = f.read_bytes().decode("utf-8")
        new, count = apply_text_edits(old, items, rel, errors)
        plan.edits[rel] = (old, new, count)
    # moved data files changed by code
    def moved_text(new_rel):
        old_rel = next(o for o, n in plan.moves if n == new_rel)
        return (repo / old_rel).read_bytes().decode("utf-8")
    for new_rel, items in ((f"{MEMORY}/config/extract-sources.json", SOURCES_EDITS), (f"{MEMORY}/config/memory-project.json", PROJECT_EDITS)):
        if any(n == new_rel for _, n in plan.moves):
            old = moved_text(new_rel)
            new, count = apply_text_edits(old, items, new_rel, errors)
            plan.rewrites[new_rel] = (old, new, count)
    for new_rel in (f"{MEMORY}/config/replay-seed.json", f"{MEMORY}/memory_store.json"):
        if any(n == new_rel for _, n in plan.moves):
            old = moved_text(new_rel)
            new, count = source_path_rewrite(old, pathmap, new_rel, errors)
            if count == 0:
                errors.append("%s: no source_path was rewritten" % new_rel)
            plan.rewrites[new_rel] = (old, new, count)
    # indexes
    idx_rel = "pipeline/decisions/adr/_index.md"
    raw = (repo / idx_rel).read_bytes().decode("utf-8")
    bom = "\ufeff" if raw.startswith("\ufeff") else ""
    eol = eol_of(raw)
    link_over = {}
    try:
        frame_text, product_text = split_index(raw.lstrip("\ufeff").replace("\r\n", "\n"), pathmap)
        plan.edits[idx_rel] = (raw, bom + frame_text.replace("\n", eol), 1)
        plan.creates[f"{PRODUCT_ADR_DIR}/_index.md"] = product_text
        link_over[idx_rel] = frame_text
    except Abort as e:
        errors.append(str(e))
    # migrated workflows
    plan.states = migrated_states(repo, kit, plan.moves, plan.head)
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    for s, _, _ in plan.states:
        base = f"{WF}/{s['id']}"
        plan.creates[f"{base}/state.json"] = json.dumps(s, indent=2, ensure_ascii=False) + "\n"
        plan.creates[f"{base}/state.md"] = st.render_md(s)
        plan.creates[f"{base}/audit.md"] = audit_md(s, stamp)
        plan.creates[f"{base}/metrics.md"] = metrics_md(s)
    gi = repo / "pipeline/memory/.gitignore"
    if gi.is_file():  # same ignores for the new memory folder; the old file stays until S3 moves the design documents
        plan.creates[f"{MEMORY}/.gitignore"] = gi.read_bytes().decode("utf-8")
    if (repo / "pipeline/memory/.sync.lock").exists():
        errors.append("pipeline/memory/.sync.lock exists: a memory sync may be running; wait for it, then retry")
    for d in KNOWLEDGE_DIRS:
        if not any(n.startswith(f"{KNOWLEDGE}/{d}/") for _, n in plan.moves) and not any(k.startswith(f"{KNOWLEDGE}/{d}/") for k in plan.creates):
            plan.creates[f"{KNOWLEDGE}/{d}/.gitkeep"] = ""
    plan.breaks = link_breaks(repo, plan.moves, plan.creates, link_over)
    plan.creates["ai-sdlc/docs/path-map.md"] = path_map_md(plan.moves, plan.breaks, stamp[:10])
    # destination clashes
    for _, n in plan.moves:
        if (repo / n).exists():
            errors.append("destination already exists: " + n)
    for k in plan.creates:
        if (repo / k).exists():
            errors.append("new file already exists: " + k)
    return plan


INTERIM = """## State between S2 and S3 (read before --apply)

S2 moves the records and flips the layout, but agents, skills, `AGENTS.md`, `CLAUDE.md`, the hook descriptions and Java comments
still name the old folders until S3 moves the framework files. Until then:
* Do not start a new feature, bug or ADR run. The spec, ADR and bug skills and ten agents write to `pipeline/features`,
  `pipeline/plans`, `pipeline/bugs`; the gates look in `sdlc-docs/state/workflows/<type>-NNN/`, so a new feature reports "no spec file".
* New product ADRs go to `sdlc-docs/knowledge/architecture/decisions/` and their "Features without ADRs" rows to the product index;
  framework ADRs stay in `pipeline/decisions/adr/` (config key `extra_adr_dirs`, removed in S3). The ADR skill still writes to the old index.
* `python scripts/pipeline.py paths --check` exits 1 under v2 (framework files name old roots); it is an S3 gate (ADR-012 D4).
* `next_id.py` prints v2 paths for new bugs and product ADRs while the bug skill text says `pipeline/bugs/`.
* `AGENTS.md`, the memory-sync hook description and `.pushscan-allow` name `pipeline/memory`; the memory tool itself reads the new folder.
* Deviations from the ADR text: no file is moved for `pipeline/validation/tester-agent/` (it has no tracked file); the three derived
  memory files (extracted store, sync.log, .sync.lock) are not moved, the hook rebuilds them; `pipeline/memory/.gitignore` stays and a copy is created in `sdlc-docs/memory/`.
"""


def digest(plan, extra=None):
    """Short hash of what the script would do. The dry run prints it; --apply refuses to run if it differs."""
    import hashlib
    h = lambda t: hashlib.sha256(t.encode("utf-8")).hexdigest()  # noqa: E731
    skip = ("/audit.md", "ai-sdlc/docs/path-map.md")  # these carry the run date
    parts = [plan.head, json.dumps(plan.moves)]
    parts += [rel + h(new) for rel, (_, new, _) in sorted({**plan.edits, **plan.rewrites}.items())]
    parts += [rel + h(t) for rel, t in sorted({**plan.creates, **(extra or {})}.items()) if not rel.endswith(skip)]
    return h("\n".join(parts))[:16]


def report(plan, repo, extra=None):
    L = ["# S2 dry run (%s)" % datetime.date.today(), "",
         "Moves use `git mv`; edits are exact-text replacements; new files are added. Nothing is deleted. Layout flips to `v2`.", "",
         "## Moves (%d)" % len(plan.moves), ""]
    L += ["* `%s` -> `%s`" % m for m in plan.moves]
    L += ["", "## Edited in place (%d)" % len(plan.edits), ""]
    L += ["* `%s`: %d replacement(s)" % (r, c) for r, (_, _, c) in plan.edits.items()]
    L += ["", "## Moved files rewritten by code (%d)" % len(plan.rewrites), ""]
    L += ["* `%s`: %d replacement(s)" % (r, c) for r, (_, _, c) in plan.rewrites.items()]
    L += ["", "## New files (%d)" % (len(plan.creates) + len(extra or {})), ""]
    L += ["* `%s` (%d lines)" % (r, t.count("\n")) for r, t in sorted({**plan.creates, **(extra or {})}.items())]
    L += ["* `%s` (written by --apply, the stage log)" % "sdlc-docs/state/runs/s2-generated-log.md"]
    L += ["", "## Migrated workflow state (owner reads this before --apply)", "",
          "Evidence rule: the record wins. `migrated` = no human approval claimed (ADR-015 D-5, D-7).", ""]
    for s, ev, table in plan.states:
        L += ["### %s (%s), workflow status `%s`, current stage `%s`" % (s["id"], s.get("title") or s["slug"], s["status"], s["current_stage"]),
              "Created %s, updated %s. Evidence: %s." % (s["created"], s["updated"], "; ".join(ev)), "",
              "| Stage | Status | Approval | Note |", "|---|---|---|---|"]
        for sid, status, appr, note, _, _ in table:
            L.append("| %s | %s | %s | %s |" % (sid, status, appr, note))
        for x in s["stages"]:
            if x["id"] not in {t[0] for t in table}:
                L.append("| %s | %s | %s | |" % (x["id"], x["status"], x["approval"]["state"]))
        L.append("")
    L += ["## Relative links that stop resolving (%d)" % len(plan.breaks), "",
          "Not edited (ADR-012 D3, D5); listed in `ai-sdlc/docs/path-map.md`.", ""]
    L += ["* `%s`: `%s`" % b for b in plan.breaks]
    L += ["", INTERIM.rstrip("\n"), "", "Plan digest: %s (HEAD %s). --apply refuses to run if the plan has changed since this report." % (digest(plan, extra), plan.head)]
    if plan.errors:
        L += ["", "## ERRORS (the script will not run)", ""] + ["* " + e for e in plan.errors]
    return "\n".join(L) + "\n"
