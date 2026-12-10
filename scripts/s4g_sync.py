#!/usr/bin/env python
"""Stage S4g: bring the framework from the S4c-fix state (ServiceForge 08c07df) to the S4f state plus one later tooling-guide note (ServiceForge 81a1d1e; S4f itself is 9e1d333).
Covers S4d (discovery baseline), S4e (dry-run, state check, slug and timestamp fixes) and S4f (architect write_patterns,
long-command guidance). 11 files under ai-sdlc/, full contents from the payload (scripts/s4g/payload), built by
scripts/s4g/make_payload.py. Each file is only replaced if it still equals its S4c-fix content (manifest.json), so a
repo with local changes is refused, and a file already at the final content is skipped. Owner-run.
  python ai-sdlc-kit/scripts/s4g_sync.py                      dry run: lists each file's state, writes the report
  python ai-sdlc-kit/scripts/s4g_sync.py --target DIR         trial: apply to a plain copy (no .git), run the checks
  python ai-sdlc-kit/scripts/s4g_sync.py --repo DIR --apply   test --apply on a git clone
  python ai-sdlc-kit/scripts/s4g_sync.py --apply              do it (clean tree on main, tag pre-S4g, branch stage/S4g)
Run from ServiceForge-AI-SDLC/. Report: ai-sdlc-kit/baseline/s4g-dry-run.md. Apply log: ai-sdlc-kit/baseline/s4g-apply.log.
--apply refuses unless the plan matches the digest in the report you read. It stages the changes and does not commit.
Generated agent files (.kiro/agents) are rewritten by `aisdlc.py init`, not by the payload. The tag stays local.
"""
import argparse
import datetime
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parent
ROOT = KIT.parent
REPO = ROOT / "ServiceForge"
PAYLOAD = HERE / "s4g" / "payload"
MANIFEST = json.loads((HERE / "s4g" / "manifest.json").read_text(encoding="utf-8"))
REPORT = KIT / "baseline" / "s4g-dry-run.md"
APPLY_LOG = KIT / "baseline" / "s4g-apply.log"
MARKER = "ai-sdlc/scripts/aisdlc.py"
STAGE_PATHS = ["ai-sdlc", ".claude", ".kiro/agents"]
ABANDON = ("To abandon (run in ServiceForge/, in this order):\n"
           "  git restore --staged --worktree .\n"
           "  git clean -f -- ai-sdlc/scripts/tests/test_s4d_baseline.py ai-sdlc/scripts/tests/test_s4e_fixes.py\n"
           "  git switch main ; git branch -D stage/S4g ; git tag -d pre-S4g")


def run(cmd, cwd, check=False):
    p = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    if check and p.returncode:
        raise SystemExit("%s failed:\n%s%s" % (cmd, p.stdout, p.stderr))
    return p


def git(*a, repo=None, check=True):
    return run(["git"] + list(a), repo or REPO, check)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def lf(b):
    return b.replace(b"\r\n", b"\n")


def plan(repo):
    """Return (actions, errors). actions: rel -> (state, final_bytes_lf); state in apply, skip."""
    repo = Path(repo)
    acts, errs = {}, []
    for rel, m in sorted(MANIFEST["files"].items()):
        data = (PAYLOAD / rel).read_bytes()
        if sha(data) != m["final_sha256"]:
            errs.append("payload file does not match the manifest: " + rel)
            continue
        f = repo / rel
        if not f.is_file():
            if m["base_sha256"] is None:
                acts[rel] = ("apply", data)
            else:
                errs.append("missing (expected the S4c-fix version): " + rel)
            continue
        cur = sha(lf(f.read_bytes()))
        if cur == m["final_sha256"]:
            acts[rel] = ("skip", data)
        elif cur == m["base_sha256"]:
            acts[rel] = ("apply", data)
        elif m["base_sha256"] is None:
            errs.append("exists with other content (expected absent or final): " + rel)
        else:
            errs.append("differs from both the S4c-fix and the S4f version (local change?): " + rel)
    return acts, errs


def digest(acts, errs):
    h = hashlib.sha256()
    for rel in sorted(acts):
        h.update(("%s %s %s\n" % (rel, acts[rel][0], sha(acts[rel][1]))).encode())
    for e in errs:
        h.update(e.encode())
    return h.hexdigest()[:12]


def write_all(repo, acts):
    repo = Path(repo)
    crlf = (repo / MARKER).is_file() and b"\r\n" in (repo / MARKER).read_bytes()
    for rel, (state, data) in acts.items():
        if state != "apply":
            continue
        f = repo / rel
        if f.is_file():
            crlf_f = b"\r\n" in f.read_bytes()
        else:
            crlf_f = crlf
            f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(data.replace(b"\n", b"\r\n") if crlf_f else data)
    p = run([sys.executable, "ai-sdlc/scripts/aisdlc.py", "init"], repo)
    if p.returncode:
        raise SystemExit("init failed:\n" + p.stdout + p.stderr)
    return p.stdout.strip()


def checks(repo, acts):
    repo = Path(repo)
    res = []
    aisdlc = [sys.executable, "ai-sdlc/scripts/aisdlc.py"]
    bad = [rel for rel, (s, d) in acts.items() if sha(lf((repo / rel).read_bytes())) != sha(d)]
    res.append(("every payload file equals its final content (line endings ignored)", not bad, "; ".join(bad[:3]) or "ok"))
    p = run(aisdlc + ["init", "--check"], repo)
    res.append(("init --check", p.returncode == 0, p.stdout.strip()[-160:]))
    for sub in (["policy", "--validate"], ["scopes", "--check"], ["stages", "--check"], ["workflows", "--check"]):
        p = run(aisdlc + sub, repo)
        res.append(("aisdlc " + " ".join(sub), p.returncode == 0, p.stdout.strip()[-160:]))
    p = run(aisdlc + ["discovery", "check", "--root", str(repo)], repo)
    res.append(("aisdlc discovery check", p.returncode == 0, p.stdout.strip()[-160:]))
    wf = repo / "sdlc-docs/state/workflows"
    badw = []
    for d in sorted(wf.iterdir()) if wf.is_dir() else []:
        p = run(aisdlc + ["state", "check", d.name, "--root", str(repo)], repo)
        if p.returncode:
            badw.append(d.name)
    res.append(("state check on every workflow", not badw, "; ".join(badw) or "all valid"))
    p = run([sys.executable, "-m", "unittest", "discover", "-s", "ai-sdlc/scripts/tests"], repo)
    res.append(("ai-sdlc unit tests", p.returncode == 0, " | ".join(p.stderr.strip().splitlines()[-3:])))
    return res


def report(acts, errs, head):
    L = ["# S4g dry run: framework S4c-fix state to S4f state", "",
         "Plan digest: %s (HEAD %s). Generated by `s4g_sync.py`; nothing was changed." % (digest(acts, errs), head), "",
         "Base %s, final %s (ServiceForge commits). Covers S4d, S4e, S4f." % (MANIFEST["base"], MANIFEST["final"]), "",
         "| File | State |", "|---|---|"]
    L += ["| `%s` | %s |" % (r, {"apply": "to apply", "skip": "already final"}[s]) for r, (s, _) in sorted(acts.items())]
    if errs:
        L += ["", "## Errors", ""] + ["* " + e for e in errs]
    L += ["", "## Written by `aisdlc.py init` after the files (not in the digest)", "",
          "* `.kiro/agents/architect-agent.json` (write_patterns, allowedPaths) and the other installed copies", ""]
    return "\n".join(L)


def head_of(repo):
    return git("rev-parse", "--short", "HEAD", repo=repo).stdout.strip() if (Path(repo) / ".git").exists() else "no git"


def dry_run():
    acts, errs = plan(REPO)
    REPORT.write_text(report(acts, errs, head_of(REPO)), encoding="utf-8")
    n = sum(1 for s, _ in acts.values() if s == "apply")
    print("to apply %d, already final %d, errors %d" % (n, len(acts) - n, len(errs)))
    print("plan digest %s (HEAD %s)" % (digest(acts, errs), head_of(REPO)))
    for e in errs:
        print("PROBLEM:", e)
    print("Report written to", REPORT)
    return 1 if errs else 0


def trial(target):
    target = Path(target).resolve()
    if target == REPO.resolve() or (target / ".git").exists():
        raise SystemExit("--target must be a plain copy without .git (found %s); use --repo for a clone." % target)
    acts, errs = plan(target)
    if errs:
        raise SystemExit("S4g cannot run:\n  " + "\n  ".join(errs))
    write_all(target, acts)
    bad = 0
    for name, ok, detail in checks(target, acts):
        print("%s: %s %s" % ("PASS" if ok else "FAIL", name, detail))
        bad += 0 if ok else 1
    return 1 if bad else 0


def apply():
    log_lines = []

    def log(s):
        print(s)
        log_lines.append(s)

    def finish():
        APPLY_LOG.write_bytes(("\n".join(log_lines) + "\n").encode("utf-8"))
    top = Path(git("rev-parse", "--show-toplevel").stdout.strip()).resolve()
    if top != REPO.resolve():
        raise SystemExit("git top level is %s, not %s; stop." % (top, REPO.resolve()))
    if git("status", "--short").stdout.strip():
        raise SystemExit("working tree is not clean; commit or park the changes first.")
    if git("branch", "--show-current").stdout.strip() != "main":
        raise SystemExit("not on main; stop.")
    head = git("rev-parse", "--short", "HEAD").stdout.strip()
    acts, errs = plan(REPO)
    if errs:
        raise SystemExit("S4g cannot run:\n  " + "\n  ".join(errs))
    if not any(s == "apply" for s, _ in acts.values()):
        raise SystemExit("nothing to apply: every file is already at the S4f content.")
    want = REPORT.read_text(encoding="utf-8").split("Plan digest: ")[1].split(" ")[0] if REPORT.is_file() and "Plan digest: " in REPORT.read_text(encoding="utf-8") else None
    have = digest(acts, errs)
    if want != have:
        raise SystemExit("the plan (%s) differs from the dry-run report (%s). Run the dry run again, read the report, then --apply." % (have, want))
    if git("tag", "--list", "pre-S4g").stdout.strip():
        raise SystemExit("tag pre-S4g already exists. `git tag -d pre-S4g` if an earlier attempt was abandoned, then retry.")
    git("tag", "pre-S4g")
    log("tag pre-S4g at %s (local, not pushed)" % head)
    sw = git("switch", "-c", "stage/S4g", check=False)
    if sw.returncode:
        git("tag", "-d", "pre-S4g")
        raise SystemExit("could not create branch stage/S4g (exists?). The tag was removed again.\n" + sw.stderr)
    try:
        out = write_all(REPO, acts)
        log("wrote %d files; init: %s" % (sum(1 for s, _ in acts.values() if s == "apply"), out))
        results = checks(REPO, acts)
        git("add", "-A", "--", *[p for p in STAGE_PATHS if (REPO / p).exists()])
        staged = git("diff", "--cached", "--name-only").stdout.split()
        extra = [p for p in staged if p not in acts and not p.startswith(".kiro/agents/") and not p.startswith(".claude/")]
        results.append(("staged diff: only payload files and installed copies", not extra, "; ".join(extra[:3]) or "ok"))
    except BaseException as e:
        log("ERROR after writing files: %r. Files may be half written." % (e,))
        log(ABANDON)
        finish()
        raise
    for name, ok, detail in results:
        log("%s: %s %s" % ("PASS" if ok else "FAIL", name, detail))
    ok = all(r[1] for r in results)
    log("\nS4g RESULT: %s (%s). Changes are staged on stage/S4g, not committed." % ("OK" if ok else "CHECK FAILURES", datetime.date.today()))
    log("Next: review `git diff --cached --stat`, run the baseline, then commit on stage/S4g (owner)." if ok else ABANDON)
    finish()
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--target", help="trial: apply to this plain copy of the repo, no git")
    ap.add_argument("--repo", help="work on this git repo instead of ServiceForge/")
    a = ap.parse_args()
    if a.repo:
        global REPO
        REPO = Path(a.repo).resolve()
    if a.apply:
        sys.exit(apply())
    sys.exit(trial(a.target) if a.target else dry_run())


if __name__ == "__main__":
    main()
