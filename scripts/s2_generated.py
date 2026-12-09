#!/usr/bin/env python
"""Stage S2 (ADR-012, ADR-015): create sdlc-docs/, move the generated records, create state.json, flip the layout to v2. Owner-run.
  python ai-sdlc-kit/scripts/s2_generated.py                      dry run: lists every move, edit and new file, writes the report
  python ai-sdlc-kit/scripts/s2_generated.py --apply              do it (clean tree on main, baseline, tag pre-S2, branch stage/S2)
  python ai-sdlc-kit/scripts/s2_generated.py --target DIR         trial: apply to a plain copy of ServiceForge (no .git), run the checks
  python ai-sdlc-kit/scripts/s2_generated.py --repo DIR --apply   test --apply on a git clone of ServiceForge
Run from ServiceForge-AI-SDLC/. Report: ai-sdlc-kit/baseline/s2-dry-run.md. Apply log: ai-sdlc-kit/baseline/s2-apply.log.
--apply refuses to run unless the plan still matches the digest in the report you read. It stages the changes on stage/S2
and does not commit. The tag pre-S2 stays local.
"""
import argparse
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parent
ROOT = KIT.parent
REPO = ROOT / "ServiceForge"
sys.path.insert(0, str(HERE / "s2"))
sys.path.insert(0, str(HERE))
import s2_lib as lib  # noqa: E402
from aisdlc_lib import state as st  # noqa: E402

PAYLOAD = HERE / "s2" / "payload"
AISDLC = KIT / "ai-sdlc"
REPORT = KIT / "baseline" / "s2-dry-run.md"
APPLY_LOG = KIT / "baseline" / "s2-apply.log"
LOG_REL = "sdlc-docs/state/runs/s2-generated-log.md"
ABANDON = ("To abandon (run in ServiceForge/): git restore --staged --worktree . ; git clean -fdx -- sdlc-docs ai-sdlc ; "
           "git switch main ; git branch -D stage/S2 ; git tag -d pre-S2\n"
           "  (this puts every moved file and the resolver config back, so the layout is legacy again; the new folders hold only files "
           "this script made, so -x is safe there; derived memory files were never moved).")


def git(*args, repo=None, check=True):
    repo = repo or REPO  # looked up at call time, so --repo works
    p = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and p.returncode != 0:
        raise SystemExit("git %s failed:\n%s%s" % (" ".join(args), p.stdout, p.stderr))
    return p


def run(cmd, cwd, timeout=900):
    env = {k: v for k, v in os.environ.items() if k != "PIPELINE_LAYOUT"}  # the checks must use the layout in the config
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                          stdin=subprocess.DEVNULL, timeout=timeout, env=env)


def payload_files():
    out = {}
    for p in sorted(PAYLOAD.rglob("*")) if PAYLOAD.is_dir() else []:
        if p.is_file() and "__pycache__" not in p.parts:
            out[p.relative_to(PAYLOAD).as_posix()] = p.read_bytes().decode("utf-8")
    return out


# ---------- writing ----------
def tracked(repo, rel):
    return git("ls-files", "--error-unmatch", "--", rel, repo=repo, check=False).returncode == 0


def write_all(repo, plan, use_git, extra):
    repo = Path(repo)
    clash = [rel for rel in extra if (repo / rel).exists()]
    if clash:
        raise SystemExit("new test file already exists: %s" % clash)
    for old, new in plan.moves:
        (repo / new).parent.mkdir(parents=True, exist_ok=True)
        if use_git and tracked(repo, old):
            git("mv", old, new, repo=repo)
        else:
            shutil.move(str(repo / old), str(repo / new))
    for rel, (_, new, _) in plan.edits.items():
        (repo / rel).write_bytes(new.encode("utf-8"))
    for rel, (_, new, _) in plan.rewrites.items():
        (repo / rel).write_bytes(new.encode("utf-8"))
    for rel, text in {**plan.creates, **extra}.items():
        f = repo / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(text.encode("utf-8"))


def verify_staged(repo, plan, extra):
    """After `git add`: every move is a 100% rename (data files rewritten by code may differ), nothing else changed."""
    out = git("diff", "--cached", "-M", "--name-status", repo=repo).stdout.splitlines()
    problems, seen = [], set()
    renames = {}
    rest = []
    for ln in out:
        parts = ln.split("\t")
        if parts[0].startswith("R"):
            renames[(parts[1], parts[2])] = parts[0]
            seen.update(parts[1:])
        else:
            rest.append((parts[0], parts[1]))
            seen.add(parts[1])
    moved_new = {n for _, n in plan.moves}
    for old, new in plan.moves:
        code = renames.get((old, new))
        if new in plan.rewrites:
            if code is None and not (("D", old) in rest and ("A", new) in rest):
                problems.append("%s -> %s is neither a rename nor a delete plus add" % (old, new))
        elif code != "R100":
            problems.append("%s -> %s is %s, expected R100" % (old, new, code or "not a rename"))
    allowed = set(plan.edits) | set(plan.creates) | set(extra) | {LOG_REL} | moved_new | {o for o, _ in plan.moves}
    problems += ["unexpected change: %s" % p for p in sorted(seen - allowed)]
    return problems


# ---------- checks ----------
FR = re.compile(r"\b(?:FR|NFR|AC|EC)-[0-9]+")


def d6_sets(repo, files):
    ids, bugs = set(), set()
    for f in files:
        p = Path(repo) / f
        if p.is_file():
            t = p.read_bytes().decode("utf-8-sig")
            ids |= set(FR.findall(t))
            bugs |= set(re.findall(r"(?m)^# (BUG-\d+)", t))
    return ids, bugs


def memory_ids(repo):
    node = shutil.which("node")
    if not node or not (Path(repo) / "tools/memory_pipeline/node_modules").exists():
        return None
    p = run([node, str(HERE / "s2" / "memory_ids.mjs"), str(repo)], repo, timeout=120)
    try:
        return json.loads(p.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        raise SystemExit("memory_ids.mjs failed:\n%s%s" % (p.stdout, p.stderr))


def before_facts(repo, plan):
    """Facts that must be the same after S2: FR/AC/EC ids, bug numbers, memory record ids."""
    mds = [o for o, n in plan.moves if n.endswith(".md") and not n.startswith("sdlc-docs/state/runs/")]
    ids, bugs = d6_sets(repo, mds + ["pipeline/decisions/adr/_index.md"])
    return {"ids": ids, "bugs": bugs, "memory": memory_ids(repo)}


def checks(repo, plan, before, strict=False):
    """[(name, ok, detail)] after the change. strict: a check that cannot run counts as a failure."""
    repo = Path(repo)
    res = []

    def skip(name, why):
        res.append((name, not strict, ("MISSING PREREQUISITE: " if strict else "SKIPPED: ") + why))
    out = run([sys.executable, str(KIT / "scripts" / "baseline.py"), str(repo)], ROOT).stdout
    res.append(("baseline commands", "MATCHES BASELINE: yes" in out, " | ".join(out.strip().splitlines()[-3:])))
    # slug shown by status comes from state.json (ADR-015 After S2)
    slugs = []
    for n, want in ((1, "technician-availability"), (2, "parts-reservation")):
        o = run([sys.executable, "scripts/pipeline.py", "status", "--feature", str(n)], repo).stdout
        slugs.append("feature %d: %s" % (n, "ok" if "Feature %d : %s" % (n, want) in o else "WRONG slug"))
    res.append(("status shows the slug", all(x.endswith("ok") for x in slugs), "; ".join(slugs)))
    # workflow state
    wf = repo / "sdlc-docs" / "state" / "workflows"
    errs = []
    for s, _, _ in plan.states:
        folder = wf / s["id"]
        try:
            cur = st.load(folder)
            defn = st.definition(AISDLC, cur["workflow"]["id"], cur["workflow"]["version"])
            errs += ["%s: %s" % (s["id"], e) for e in st.validate(cur, defn, folder.name)
                     + st.consistency(cur, folder, repo / lib.PRODUCT_ADR_DIR) + st.hash_findings(cur, repo)]
            if cur != s:
                errs.append("%s: committed state.json differs from the dry-run table" % s["id"])
        except st.StateError as e:
            errs.append("%s: %s" % (s["id"], e))
    res.append(("state check x%d" % len(plan.states), not errs, "; ".join(errs[:3]) or "all valid and consistent"))
    missing = [d for d in lib.KNOWLEDGE_DIRS if not (repo / lib.KNOWLEDGE / d).is_dir()]
    res.append(("knowledge folders", not missing, ", ".join(missing) or "8 folders present"))
    mds = [n for o, n in plan.moves if n.endswith(".md") and not n.startswith("sdlc-docs/state/runs/")]
    ids, bugs = d6_sets(repo, mds + [lib.PRODUCT_ADR_DIR + "/_index.md", "pipeline/decisions/adr/_index.md"])
    res.append(("FR/NFR/AC/EC ids unchanged", ids == before["ids"],
                "%d ids; lost %s; new %s" % (len(ids), sorted(before["ids"] - ids)[:5], sorted(ids - before["ids"])[:5])))
    res.append(("bug numbers unchanged", bugs == before["bugs"], "%s" % sorted(bugs)))
    after = memory_ids(repo)
    if before["memory"] is None or after is None:
        skip("memory ids and pointers", "node or tools/memory_pipeline/node_modules not found")
    else:
        res.append(("memory record ids unchanged", before["memory"]["ids"] == after["ids"], "%d ids; lost %s; new %s" % (
            len(after["ids"]), sorted(set(before["memory"]["ids"]) - set(after["ids"]))[:5],
            sorted(set(after["ids"]) - set(before["memory"]["ids"]))[:5])))
        res.append(("memory source paths resolve", not after["unresolved"], "; ".join(after["unresolved"][:4]) or "all resolve"))
    got = set(lib.actual_breaks(repo, lib.list_md(repo)))
    known = set(plan.breaks)
    new_breaks = sorted(got - known)
    res.append(("relative links", not new_breaks, ("new breaks: %s" % new_breaks[:3]) if new_breaks
                else "%d broken now, %d expected from the dry run, none new" % (len(got), len(known))))
    lm = run([sys.executable, str(KIT / "scripts" / "layer_manifest.py"), str(repo), "--layout", "v2", "--json"], ROOT)
    try:
        cross = json.loads(lm.stdout)["cross_layer"]
        res.append(("layer manifest: no CROSS-LAYER", not cross, "%d line(s): %s" % (len(cross), cross[:2]) if cross else "none"))
    except (ValueError, KeyError):
        skip("layer manifest: no CROSS-LAYER", "layer_manifest.py needs a git repo (%s)" % (lm.stderr.strip().splitlines() or ["no output"])[-1][:80])
    return res


# ---------- modes ----------
def dry_run():
    plan = lib.compute(REPO, AISDLC)
    extra = payload_files()
    text = lib.report(plan, REPO, extra)
    REPORT.write_text(text, encoding="utf-8")
    print("moves %d, edits %d, rewrites %d, new files %d, workflows %d, links broken %d, errors %d" % (
        len(plan.moves), len(plan.edits), len(plan.rewrites), len(plan.creates) + len(extra) + 1, len(plan.states),
        len(plan.breaks), len(plan.errors)))
    print("plan digest %s (HEAD %s)" % (lib.digest(plan, extra), plan.head))
    for e in plan.errors:
        print("ERROR:", e)
    print("Report written to", REPORT)
    print("Next: read it, then trial: python ai-sdlc-kit/scripts/s2_generated.py --target <copy of ServiceForge>")
    return 1 if plan.errors else 0


def trial(target):
    target = Path(target).resolve()
    if target == REPO.resolve() or (target / ".git").exists() or \
            git("rev-parse", "--is-inside-work-tree", repo=target if target.is_dir() else ROOT, check=False).stdout.strip() == "true":
        raise SystemExit("--target must be a plain copy of ServiceForge outside any git work tree (found %s); use --repo for a clone." % target)
    plan = lib.compute(target, AISDLC)
    if plan.errors:
        raise SystemExit("S2 cannot run:\n  " + "\n  ".join(plan.errors))
    print("note: dates in the state files come from file modification times in a trial copy")
    before = before_facts(target, plan)
    write_all(target, plan, False, payload_files())
    bad = 0
    for name, ok, detail in checks(target, plan, before):
        print("%s: %s %s" % ("PASS" if ok else "FAIL", name, detail))
        bad += 0 if ok else 1
    return 1 if bad else 0


def apply():
    log_lines = []

    def log(s):
        print(s)
        log_lines.append(s)

    def finish():
        APPLY_LOG.write_text("\n".join(log_lines) + "\n", encoding="utf-8")
    top = Path(git("rev-parse", "--show-toplevel").stdout.strip()).resolve()
    if top != REPO.resolve():
        raise SystemExit("git top level is %s, not %s; stop." % (top, REPO.resolve()))
    if git("status", "--short").stdout.strip():
        raise SystemExit("working tree is not clean; commit or park the changes first.")
    if git("branch", "--show-current").stdout.strip() != "main":
        raise SystemExit("not on main; stop.")
    if not shutil.which("node") or not (REPO / "tools/memory_pipeline/node_modules").exists():
        raise SystemExit("node and tools/memory_pipeline/node_modules are required: the memory checks must run.")
    head = git("rev-parse", "--short", "HEAD").stdout.strip()
    print("repo: %s (branch main at %s)" % (REPO, head))
    plan = lib.compute(REPO, AISDLC, require_git=True)
    if plan.errors:
        raise SystemExit("S2 cannot run:\n  " + "\n  ".join(plan.errors))
    extra = payload_files()
    want = re.search(r"Plan digest: (\w+) ", REPORT.read_text(encoding="utf-8")) if REPORT.is_file() else None
    have = lib.digest(plan, extra)
    if not want or want.group(1) != have:
        raise SystemExit("the plan (%s) differs from the dry-run report (%s). Run the dry run again, read the report, then --apply."
                         % (have, want.group(1) if want else "no report"))
    base = [sys.executable, str(KIT / "scripts" / "baseline.py"), str(REPO)]
    before_b = run(base, ROOT).stdout
    log("baseline before:\n" + "\n".join(before_b.strip().splitlines()[-12:]))
    if "MATCHES BASELINE: yes" not in before_b:
        finish()
        raise SystemExit("baseline does not match before S2; stop.")
    if git("tag", "--list", "pre-S2").stdout.strip():
        finish()
        raise SystemExit("tag pre-S2 already exists (an earlier attempt). Delete it with `git tag -d pre-S2` if that attempt was abandoned, then retry.")
    facts = before_facts(REPO, plan)
    git("tag", "pre-S2")
    log("tag pre-S2 at %s (local, not pushed)" % head)
    sw = git("switch", "-c", "stage/S2", check=False)
    if sw.returncode != 0:
        git("tag", "-d", "pre-S2")
        finish()
        raise SystemExit("could not create branch stage/S2 (exists?). The tag was removed again.\n" + sw.stderr)
    try:
        write_all(REPO, plan, True, extra)
        log("moved %d files, edited %d, rewrote %d, created %d" % (len(plan.moves), len(plan.edits), len(plan.rewrites), len(plan.creates) + len(extra)))
        results = checks(REPO, plan, facts, strict=True)
        body = ["# S2 generated layer log (ADR-012, ADR-015)", "",
                "Starting commit `%s` (tag `pre-S2`), branch `stage/S2`, %s. Plan digest %s." % (head, datetime.date.today(), have), "",
                "## Checks", ""] + ["* %s: %s %s" % ("PASS" if ok else "FAIL", n, d) for n, ok, d in results]
        body += ["", lib.INTERIM, "## Baseline before", "```"] + before_b.strip().splitlines()[-12:] + ["```", ""]
        (REPO / LOG_REL).parent.mkdir(parents=True, exist_ok=True)
        (REPO / LOG_REL).write_text("\n".join(body) + "\n", encoding="utf-8")
        git("add", "-A", "--", *sorted({"sdlc-docs", "ai-sdlc"} | set(plan.edits) | set(extra)))
        problems = verify_staged(REPO, plan, extra)
        results.append(("staged diff: moves are R100, nothing else", not problems, "; ".join(problems[:3]) or "ok"))
    except BaseException as e:
        log("ERROR after writing files: %r. Files may be half written." % (e,))
        log(ABANDON)
        finish()
        raise
    for name, ok, detail in results:
        log("%s: %s %s" % ("PASS" if ok else "FAIL", name, detail))
    ok = all(r[1] for r in results)
    log("\nS2 RESULT: %s. Changes are staged on stage/S2, not committed." % ("OK" if ok else "CHECK FAILURES, see above"))
    log("\n" + lib.INTERIM)
    if ok:
        log("Next: review `git diff --cached -M --stat`, then commit on stage/S2 (owner).")
    else:
        log(ABANDON)
    finish()
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--target", help="trial: apply to this plain copy of the repo, no git")
    ap.add_argument("--repo", help="work on this git repo instead of ServiceForge/ (to test --apply on a clone)")
    a = ap.parse_args()
    if a.repo:
        global REPO
        REPO = Path(a.repo).resolve()
    if a.apply:
        sys.exit(apply())
    sys.exit(trial(a.target) if a.target else dry_run())


if __name__ == "__main__":
    main()
