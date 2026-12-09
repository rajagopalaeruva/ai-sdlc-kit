#!/usr/bin/env python
"""Stage S3b (ADR-012): neutral framework text, project values moved to sdlc-docs, generated blocks. Owner-run.
  python ai-sdlc-kit/scripts/s3b_neutral.py                      dry run: lists every edit and new file, writes the report
  python ai-sdlc-kit/scripts/s3b_neutral.py --target DIR         trial: apply to a plain copy of ServiceForge (no .git), run the checks
  python ai-sdlc-kit/scripts/s3b_neutral.py --repo DIR --apply   test --apply on a git clone of ServiceForge
  python ai-sdlc-kit/scripts/s3b_neutral.py --apply              do it (clean tree on main, baseline, tag pre-S3b, branch stage/S3b)
Run from ServiceForge-AI-SDLC/. Report: ai-sdlc-kit/baseline/s3b-dry-run.md. Apply log: ai-sdlc-kit/baseline/s3b-apply.log.
--apply refuses to run unless the plan still matches the digest in the report you read. It stages the changes on stage/S3b
and does not commit. The tag pre-S3b stays local.
"""
import argparse
import datetime
import difflib
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parent
ROOT = KIT.parent
REPO = ROOT / "ServiceForge"
sys.path.insert(0, str(HERE / "s3"))
sys.path.insert(0, str(HERE / "s3b"))
import s3_framework as s3a  # noqa: E402  (git, run, tracked, memory_ids helpers)
import s3_lib as lib  # noqa: E402
import s3b_lib as plib  # noqa: E402

REPORT = KIT / "baseline" / "s3b-dry-run.md"
APPLY_LOG = KIT / "baseline" / "s3b-apply.log"
LOG_REL = "sdlc-docs/state/runs/s3b-neutral-log.md"
STAGE_PATHS = ["ai-sdlc", "sdlc-docs", ".claude", ".kiro/agents", ".kiro/skills", ".kiro/steering/sdlc", ".gitignore", "AGENTS.md", "CLAUDE.md"]
ABANDON = ("To abandon (run in ServiceForge/, in this order):\n"
           "  git restore --staged --worktree .\n"
           "  git clean -fd -- ai-sdlc sdlc-docs/knowledge/development .claude/sdlc-roster.md sdlc-docs/state/runs/s3b-neutral-log.md\n"
           "  git clean -fdx -- .kiro/steering/sdlc   # ignored again after the .gitignore restore, so -x\n"
           "  git switch main ; git branch -D stage/S3b ; git tag -d pre-S3b\n"
           "  Then run the baseline (py ai-sdlc-kit/scripts/baseline.py ServiceForge).")


def write_all(repo, plan):
    repo = Path(repo)
    for rel, (_, text) in plan.edits.items():
        (repo / rel).write_bytes(lib.emit(text, plan.crlf.get(rel, False)).encode("utf-8"))
    for rel, text in plan.creates.items():
        f = repo / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(text.encode("utf-8"))
    p = s3a.run([sys.executable, "ai-sdlc/scripts/aisdlc.py", "init"], repo)  # installed copies, the AGENTS.md block, the roster
    if p.returncode != 0:
        raise SystemExit("init failed:\n" + p.stdout + p.stderr)
    return p.stdout.strip()


def consumers_equal(repo, plan):
    """The new find_consumers.py lists the same files and lines as the old one on this repo."""
    old_rel = "ai-sdlc/skills/migration-safety-skill/scripts/find_consumers.py"
    if not (Path(repo) / "backend").is_dir():
        return True, "SKIPPED: no backend/ folder"
    with tempfile.TemporaryDirectory() as d:
        old = Path(d) / "old.py"
        old.write_bytes(plan.edits[old_rel][0].encode("utf-8"))
        a = s3a.run([sys.executable, str(old), "Technician", "Job", "--json"], repo).stdout
        b = s3a.run([sys.executable, old_rel, "Technician", "Job", "--json"], repo).stdout
    import json
    try:
        ja, jb = json.loads(a), json.loads(b)
    except ValueError:
        return False, "output is not JSON (old %r, new %r)" % (a[:60], b[:60])
    key = lambda h: (h["file"], h["line"])  # noqa: E731
    same = all(sorted(ja[m], key=key) == sorted(jb[m], key=key) for m in ja) and ja.keys() == jb.keys()
    return same, "%d references, same files and lines" % sum(len(v) for v in jb.values()) if same else "differs"


def checks(repo, plan, before, strict=False, fast=False):
    repo = Path(repo)
    res = []
    py = [sys.executable, "ai-sdlc/scripts/pipeline.py"]
    aisdlc = [sys.executable, "ai-sdlc/scripts/aisdlc.py"]

    def skip(name, why):
        res.append((name, not strict, ("MISSING PREREQUISITE: " if strict else "SKIPPED: ") + why))
    out = s3a.run([sys.executable, str(KIT / "scripts" / "baseline.py"), str(repo)] + (["--fast"] if fast else []), ROOT).stdout
    res.append(("baseline commands and test suites", "MATCHES BASELINE: yes" in out, " | ".join(out.strip().splitlines()[-4:])))
    p = s3a.run(py + ["paths", "--check"], repo)
    real = [ln for ln in p.stdout.splitlines() if ln.startswith("FAIL") and not re.search(r"memory_store\.extracted\.json|sync\.log", ln)]
    res.append(("paths --check exits 0 (product-token check without the S3b exclusions)",
                p.returncode == 0 or (not real and not (repo / ".git").exists()), " | ".join(real[:3]) or "ok"))
    p = s3a.run(aisdlc + ["init", "--check"], repo)
    res.append(("init --check (installed copies, AGENTS.md block, roster equal their sources)", p.returncode == 0, p.stdout.strip()[-200:]))
    for sub in (["policy", "--validate"], ["scopes", "--check"]):
        p = s3a.run(aisdlc + sub, repo)
        res.append(("aisdlc " + " ".join(sub), p.returncode == 0, p.stdout.strip()[-160:]))
    bad = []
    for d in sorted((repo / "sdlc-docs/state/workflows").iterdir()):
        p = s3a.run(aisdlc + ["state", "check", d.name, "--root", str(repo)], repo)
        if p.returncode != 0:
            bad.append("%s: %s" % (d.name, p.stdout.strip()[-100:]))
    res.append(("state check on every workflow", not bad, "; ".join(bad[:2]) or "all valid"))
    res.append(("no product token left under ai-sdlc/ (plan scan)", not plan.leftover_hits, "; ".join(plan.leftover_hits[:3]) or "none"))
    ok, detail = consumers_equal(repo, plan)
    res.append(("find_consumers.py: same result as the old script", ok, detail))
    if shutil.which("kiro-cli"):
        agents = sorted((repo / ".kiro/agents").glob("*.json"))
        codes = [subprocess.run(["kiro-cli", "agent", "validate", "--path", str(a)], cwd=repo, capture_output=True, text=True,
                                encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL, timeout=120).returncode for a in agents]
        res.append(("kiro-cli agent validate on the generated agents", bool(codes) and not any(codes),
                    "%d files, exit codes %s" % (len(agents), sorted(set(codes)))))
    else:
        skip("kiro-cli agent validate", "kiro-cli not found")
    after = s3a.memory_ids(repo, "after")
    if before["memory"] is None or after is None:
        skip("memory ids and pointers", "node or node_modules not found")
    else:
        lost = sorted(set(before["memory"]["ids"]) - set(after["ids"]))
        res.append(("memory record ids: none lost", not lost, "%d ids (was %d); lost %s" % (len(after["ids"]), len(before["memory"]["ids"]), lost[:5])))
        res.append(("memory source paths resolve", not after["unresolved"], "; ".join(after["unresolved"][:4]) or "all resolve"))
    files = lib.list_files(repo)
    texts = {f: (repo / f).read_bytes().decode("utf-8", "replace") for f in files if f.endswith(".md")}
    got = lib.broken_links(set(files), texts)
    new = [b for b in got if b not in before["links"]]
    res.append(("relative links: no new breaks", not new, ("new: %s" % new[:3]) if new else "none new (%d existing)" % len(got)))
    lm = s3a.run([sys.executable, str(KIT / "scripts" / "layer_manifest.py"), str(repo), "--layout", "v2"], ROOT)
    if (repo / ".git").exists():
        res.append(("layer manifest --layout v2 exits 0", lm.returncode == 0, " | ".join(lm.stdout.strip().splitlines()[-3:])))
    else:
        skip("layer manifest --layout v2", "needs a git repo (use --repo on a clone)")
    return res


def before_facts(repo):
    files = lib.list_files(repo)
    texts = {f: (Path(repo) / f).read_bytes().decode("utf-8", "replace") for f in files if f.endswith(".md")}
    return {"memory": s3a.memory_ids(repo, "after"), "links": lib.broken_links(set(files), texts)}


def report(plan, repo, head):
    def dl(a, b):
        return sum(1 for x in difflib.ndiff(a.split("\n"), b.split("\n")) if x[:1] in "+-")
    L = ["# S3b dry run: neutral framework text (ADR-012)", "",
         "Plan digest: %s (HEAD %s). Generated by `s3b_neutral.py`; nothing was changed." % (plib.digest(plan), head), "",
         "| What | Count |", "|---|---|", "| files edited in place | %d |" % len(plan.edits), "| new files | %d |" % len(plan.creates),
         "| errors | %d |" % len(plan.errors), "| product tokens left under `ai-sdlc/` | %d |" % len(plan.leftover_hits), ""]
    if plan.errors:
        L += ["## Errors", ""] + ["* " + e for e in plan.errors] + [""]
    if plan.leftover_hits:
        L += ["## Product tokens still present (must be empty)", ""] + ["* " + h for h in plan.leftover_hits] + [""]
    L += ["## Edits in place", "", "| File | Lines changed |", "|---|---|"]
    L += ["| `%s` | %d |" % (r, dl(a, b)) for r, (a, b) in sorted(plan.edits.items())]
    L += ["", "## New files", "", "| File |", "|---|"] + ["| `%s` |" % r for r in sorted(plan.creates)]
    L += ["", "## Written by `init` after the edits (installed copies, not in the plan digest)", "",
          "* `.kiro/agents/*.json` and `.claude/agents/*.md` for edited agents (tester write rules from `project.yaml`; `trustedAgents: [reviewer-agent]`)",
          "* `.kiro/skills/**` and `.claude/skills/**` for the edited skills, `.claude/sdlc-roster.md` (new)",
          "* `.kiro/steering/sdlc/sdlc-core.md` (new, installed from `ai-sdlc/steering/`)",
          "* The text between the `ai-sdlc` markers in `AGENTS.md`", "",
          "## Protected files this change touches (owner-run only)", ""]
    L += ["* `%s`" % p for p in plib.protected_touched(repo, plan)]
    L += ["", "## Permanent exclusions after S3b (`ai-sdlc/config/product-exclusions.txt`)", ""]
    L += ["* `%s`" % ln for ln in plan.edits[plib.EXCL_FILE][1].split("\n") if ln and not ln.startswith("#") or "history" in ln][:12]
    L += ["", "## Decisions applied (owner, 2026-12-09)", "",
          "D1 trust `reviewer-agent` only; D2 generated block in `AGENTS.md`; D3 generated roster for `CLAUDE.md`; D4 build-code split; "
          "D5 migration split with `consumer-roots.txt`; Q1 neutral test names; Q2 permanent exclusion for `workflows/history/*`; "
          "Q3 note the unexplained `agent not found` message, run 3 was clean.", ""]
    return "\n".join(L)


def dry_run():
    plan = plib.compute(REPO, lib.list_files)
    head = s3a.git("rev-parse", "--short", "HEAD").stdout.strip() if (REPO / ".git").exists() else "no git"
    REPORT.write_text(report(plan, REPO, head), encoding="utf-8")
    print("edits %d, new files %d, product tokens left %d, errors %d" % (len(plan.edits), len(plan.creates), len(plan.leftover_hits), len(plan.errors)))
    print("plan digest %s (HEAD %s)" % (plib.digest(plan), head))
    for e in plan.errors[:20] + plan.leftover_hits[:10]:
        print("PROBLEM:", e)
    print("Report written to", REPORT)
    return 1 if plan.errors or plan.leftover_hits else 0


def trial(target, fast):
    target = Path(target).resolve()
    if target == REPO.resolve() or (target / ".git").exists():
        raise SystemExit("--target must be a plain copy of ServiceForge without .git (found %s); use --repo for a clone." % target)
    plan = plib.compute(target, lib.list_files)
    if plan.errors or plan.leftover_hits:
        raise SystemExit("S3b cannot run:\n  " + "\n  ".join(plan.errors + plan.leftover_hits))
    before = before_facts(target)
    write_all(target, plan)
    bad = 0
    for name, ok, detail in checks(target, plan, before, fast=fast):
        print("%s: %s %s" % ("SKIP" if detail.startswith("SKIPPED") else "PASS" if ok else "FAIL", name, detail))
        bad += 0 if ok else 1
    return 1 if bad else 0


def verify_staged(repo, plan):
    out = s3a.git("diff", "--cached", "-M", "--name-status", repo=repo).stdout.splitlines()
    allowed_prefix = (".kiro/agents/", ".kiro/skills/", ".claude/", ".kiro/steering/sdlc/")
    allowed = set(plan.edits) | set(plan.creates) | {LOG_REL, "AGENTS.md"}
    problems = []
    for ln in out:
        status, path = ln.split("\t")[0], ln.split("\t")[-1]
        if status.startswith("R"):
            problems.append("unexpected rename: " + ln)
        elif path not in allowed and not path.startswith(allowed_prefix):
            problems.append("unexpected change: " + ln)
    pats, listed = plib.protected_patterns(repo), set(plib.protected_touched(repo, plan))
    for ln in out:  # a protected file that the report did not list must not be staged
        path = ln.split("\t")[-1]
        if any(x.search(path) for x in pats) and path not in listed:
            problems.append("protected file not listed in the report: " + path)
    missing = [p for p in set(plan.edits) | set(plan.creates) if p not in {ln.split("\t")[-1] for ln in out}]
    problems += ["not staged: " + p for p in sorted(missing)]
    return problems


def apply():
    log_lines = []

    def log(s):
        print(s)
        log_lines.append(s)

    def finish():
        APPLY_LOG.write_bytes(("\n".join(log_lines) + "\n").encode("utf-8"))
    git = s3a.git
    top = Path(git("rev-parse", "--show-toplevel", repo=REPO).stdout.strip()).resolve()
    if top != REPO.resolve():
        raise SystemExit("git top level is %s, not %s; stop." % (top, REPO.resolve()))
    if git("status", "--short", repo=REPO).stdout.strip():
        raise SystemExit("working tree is not clean; commit or park the changes first.")
    if git("branch", "--show-current", repo=REPO).stdout.strip() != "main":
        raise SystemExit("not on main; stop.")
    if not shutil.which("node") or not (REPO / "ai-sdlc/tools/memory_pipeline/node_modules").exists():
        raise SystemExit("node and ai-sdlc/tools/memory_pipeline/node_modules are required: the memory checks must run.")
    head = git("rev-parse", "--short", "HEAD", repo=REPO).stdout.strip()
    print("repo: %s (branch main at %s)" % (REPO, head))
    plan = plib.compute(REPO, lib.list_files)
    if plan.errors or plan.leftover_hits:
        raise SystemExit("S3b cannot run:\n  " + "\n  ".join(plan.errors + plan.leftover_hits))
    want = re.search(r"Plan digest: (\w+) ", REPORT.read_text(encoding="utf-8")) if REPORT.is_file() else None
    have = plib.digest(plan)
    if not want or want.group(1) != have:
        raise SystemExit("the plan (%s) differs from the dry-run report (%s). Run the dry run again, read the report, then --apply."
                         % (have, want.group(1) if want else "no report"))
    base = [sys.executable, str(KIT / "scripts" / "baseline.py"), str(REPO)]
    before_b = s3a.run(base, ROOT).stdout
    log("baseline before:\n" + "\n".join(before_b.strip().splitlines()[-12:]))
    if "MATCHES BASELINE: yes" not in before_b:
        finish()
        raise SystemExit("baseline does not match before S3b; stop.")
    if git("tag", "--list", "pre-S3b", repo=REPO).stdout.strip():
        finish()
        raise SystemExit("tag pre-S3b already exists (an earlier attempt). `git tag -d pre-S3b` if that attempt was abandoned, then retry.")
    facts = before_facts(REPO)
    git("tag", "pre-S3b", repo=REPO)
    log("tag pre-S3b at %s (local, not pushed)" % head)
    sw = git("switch", "-c", "stage/S3b", repo=REPO, check=False)
    if sw.returncode != 0:
        git("tag", "-d", "pre-S3b", repo=REPO)
        finish()
        raise SystemExit("could not create branch stage/S3b (exists?). The tag was removed again.\n" + sw.stderr)
    try:
        init_out = write_all(REPO, plan)
        log("edited %d files, created %d; init: %s" % (len(plan.edits), len(plan.creates), init_out))
        results = checks(REPO, plan, facts, strict=True)
        body = ["# S3b neutral framework log (ADR-012)", "",
                "Starting commit `%s` (tag `pre-S3b`), branch `stage/S3b`, %s. Plan digest %s." % (head, datetime.date.today(), have), "",
                "## Checks", ""] + ["* %s: %s %s" % ("PASS" if ok else "FAIL", n, d) for n, ok, d in results]
        body += ["", "## Baseline before", "```"] + before_b.strip().splitlines()[-12:] + ["```", ""]
        (REPO / LOG_REL).parent.mkdir(parents=True, exist_ok=True)
        (REPO / LOG_REL).write_text("\n".join(body) + "\n", encoding="utf-8")
        git("add", "-A", "--", *[p for p in STAGE_PATHS if (REPO / p).exists()], repo=REPO)
        problems = verify_staged(REPO, plan)
        results.append(("staged diff: only planned files and installed copies", not problems, "; ".join(problems[:3]) or "ok"))
    except BaseException as e:
        log("ERROR after writing files: %r. Files may be half written." % (e,))
        log(ABANDON)
        finish()
        raise
    for name, ok, detail in results:
        log("%s: %s %s" % ("PASS" if ok else "FAIL", name, detail))
    ok = all(r[1] for r in results)
    log("\nS3b RESULT: %s. Changes are staged on stage/S3b, not committed." % ("OK" if ok else "CHECK FAILURES, see above"))
    log("Next: review `git diff --cached --stat`, then commit on stage/S3b (owner)." if ok else ABANDON)
    finish()
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--target", help="trial: apply to this plain copy of the repo, no git")
    ap.add_argument("--repo", help="work on this git repo instead of ServiceForge/ (to test --apply on a clone)")
    ap.add_argument("--fast", action="store_true", help="trial only: skip the slow test suites")
    a = ap.parse_args()
    if a.repo:
        global REPO
        REPO = Path(a.repo).resolve()
    if a.apply:
        sys.exit(apply())
    sys.exit(trial(a.target, a.fast) if a.target else dry_run())


if __name__ == "__main__":
    main()
