#!/usr/bin/env python
"""Stage S1a (ADR-012): path resolver, layout switch, `paths --check`, memory project config. Owner-run.
Nothing moves. The layout stays `legacy`, so every command gives the same result as before.
  python ai-sdlc-kit/scripts/s1_resolver.py                       dry run: lists every edit and new file, writes the report
  python ai-sdlc-kit/scripts/s1_resolver.py --apply               do it (clean tree on main, baseline, tag pre-S1, branch stage/S1)
  python ai-sdlc-kit/scripts/s1_resolver.py --target DIR          trial: write the changes into a copy of the repo, no git
Report: ai-sdlc-kit/baseline/s1-dry-run.md. Apply log: ai-sdlc-kit/baseline/s1-apply.log.
--apply stages the changes on stage/S1 and does not commit. The tag pre-S1 stays local.
"""
import argparse
import datetime
import subprocess
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
KIT = HERE.parent
ROOT = KIT.parent
REPO = ROOT / "ServiceForge"
PAYLOAD = HERE / "s1" / "payload"
sys.path.insert(0, str(HERE / "s1"))
from s1_edits import EDITS  # noqa: E402
REPORT = KIT / "baseline" / "s1-dry-run.md"
APPLY_LOG = KIT / "baseline" / "s1-apply.log"
LOG_REL = "pipeline/runs/s1-resolver-log.md"
ABANDON = ("To abandon (run in ServiceForge/): git restore --staged --worktree . ; git clean -f -- %s %s ; git switch main ; git branch -D stage/S1 ; git tag -d pre-S1\n"
           "  (the new files are untracked after the restore, so they are removed by the clean; nothing else is touched).")
def git(*args, check=True):
    p = subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and p.returncode != 0:
        raise SystemExit("git %s failed:\n%s%s" % (" ".join(args), p.stdout, p.stderr))
    return p
def compute(repo):
    """Return (edits {rel: (old, new, n_replacements)}, new_files {rel: text}). Aborts on any mismatch."""
    edits, errors = {}, []
    for rel, items in EDITS.items():
        f = repo / rel
        if not f.is_file():
            errors.append("missing file: " + rel)
            continue
        old = f.read_bytes().decode("utf-8")
        eol = "\r\n" if "\r\n" in old else "\n"
        text, count = old, 0
        for a, b, expected in items:
            a, b = a.replace("\n", eol), b.replace("\n", eol)
            got = text.count(a)
            if got != expected:
                errors.append("%s: expected %d match(es), found %d for: %r" % (rel, expected, got, a[:70]))
                continue
            text, count = text.replace(a, b), count + got
        edits[rel] = (old, text, count)
    new_files = {}
    for p in sorted(PAYLOAD.rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts:
            rel = p.relative_to(PAYLOAD).as_posix()
            if (repo / rel).exists():
                errors.append("new file already exists: " + rel)
            new_files[rel] = p.read_bytes().decode("utf-8")
    if errors:
        raise SystemExit("S1 cannot run:\n  " + "\n  ".join(errors))
    return edits, new_files
def report(edits, new_files):
    lines = ["# S1a dry run (%s)" % datetime.date.today(), "",
             "Nothing moves. Layout stays `legacy`. Edits are exact-text replacements (counts shown); new files are added.", "",
             "## Edited files (%d)" % len(edits), ""]
    lines += ["* `%s`: %d replacement(s)" % (r, c) for r, (_, _, c) in edits.items()]
    lines += ["", "## New files (%d)" % len(new_files), ""]
    lines += ["* `%s` (%d lines)" % (r, t.count("\n") + 1) for r, t in new_files.items()]
    return "\n".join(lines) + "\n"
def write_all(repo, edits, new_files):
    for rel, (_, new, _) in edits.items():
        (repo / rel).write_bytes(new.encode("utf-8"))
    for rel, text in new_files.items():
        f = repo / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(text.encode("utf-8"))
def run(cmd, cwd):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
def checks(repo):
    """Post-change checks. Returns [(name, ok, detail)]."""
    res = []
    ut = run([sys.executable, "-m", "unittest", "discover", "-s", "scripts/tests"], repo)
    res.append(("python unit tests", ut.returncode == 0, " | ".join((ut.stderr or ut.stdout).strip().splitlines()[-3:])))
    for name, args in (("guard-selftest", ["guard-selftest"]), ("paths --check", ["paths", "--check"])):
        p = run([sys.executable, "scripts/pipeline.py", *args], repo)
        res.append((name, p.returncode == 0, (p.stdout.strip().splitlines() or [""])[-1]))
    return res
def dry_run():
    edits, new_files = compute(REPO)
    text = report(edits, new_files)
    REPORT.write_text(text, encoding="utf-8")
    print(text)
    print("Report written to", REPORT)
    print("Next: python ai-sdlc-kit/scripts/s1_resolver.py --target <copy of ServiceForge> to trial it, then --apply.")
def trial(target):
    target = Path(target)
    edits, new_files = compute(target)
    write_all(target, edits, new_files)
    for name, ok, detail in checks(target):
        print("%s: %s %s" % ("PASS" if ok else "FAIL", name, detail))
def apply():
    log_lines = []
    def log(s):
        print(s)
        log_lines.append(s)
    def finish():
        APPLY_LOG.write_text("\n".join(log_lines) + "\n", encoding="utf-8")
    if git("status", "--short").stdout.strip():
        raise SystemExit("working tree is not clean; commit or park the changes first.")
    if git("branch", "--show-current").stdout.strip() != "main":
        raise SystemExit("not on main; stop.")
    head = git("rev-parse", "--short", "HEAD").stdout.strip()
    edits, new_files = compute(REPO)
    def baseline():
        return run([sys.executable, str(KIT / "scripts" / "baseline.py"), "ServiceForge"], ROOT).stdout
    before = baseline()
    log("baseline before:\n" + "\n".join(before.strip().splitlines()[-12:]))
    if "MATCHES BASELINE: yes" not in before:
        finish()
        raise SystemExit("baseline does not match before S1; stop.")
    if git("tag", "--list", "pre-S1").stdout.strip():
        finish()
        raise SystemExit("tag pre-S1 already exists (an earlier attempt). Delete it with `git tag -d pre-S1` if that attempt was abandoned, then retry.")
    git("tag", "pre-S1")
    log("tag pre-S1 at %s (local, not pushed)" % head)
    sw = git("switch", "-c", "stage/S1", check=False)
    if sw.returncode != 0:
        git("tag", "-d", "pre-S1")
        finish()
        raise SystemExit("could not create branch stage/S1 (exists?). The tag was removed again.\n" + sw.stderr)
    try:
        write_all(REPO, edits, new_files)
        log("edited %d files, wrote %d new" % (len(edits), len(new_files)))
        results = checks(REPO)
    except BaseException as e:
        log("ERROR after writing files: %r. Files may be half written; see the abandon commands in the log." % (e,))
        log(ABANDON % (" ".join(sorted(new_files)), LOG_REL))
        finish()
        raise
    after = baseline()
    log("baseline after:\n" + "\n".join(after.strip().splitlines()[-12:]))
    log_text = "# S1a resolver log (ADR-012)\n\nStarting commit `%s` (tag `pre-S1`), branch `stage/S1`, %s.\n\n## Edited\n%s\n\n## New\n%s\n\n## Checks\n%s\n\n## Baseline before\n```\n%s\n```\n## Baseline after\n```\n%s\n```\n" % (
        head, datetime.date.today(), "\n".join("* `%s`" % r for r in edits), "\n".join("* `%s`" % r for r in new_files),
        "\n".join("* %s: %s %s" % ("PASS" if ok else "FAIL", n, d) for n, ok, d in results),
        "\n".join(before.strip().splitlines()[-12:]), "\n".join(after.strip().splitlines()[-12:]))
    (REPO / LOG_REL).write_text(log_text, encoding="utf-8")
    git("add", "-A", "--", *edits, *new_files, LOG_REL)
    for name, ok, detail in results:
        log("%s: %s %s" % ("PASS" if ok else "FAIL", name, detail))
    ok = all(r[1] for r in results) and "MATCHES BASELINE: yes" in after
    log("\nS1a RESULT: %s. Changes are staged on stage/S1, not committed." % ("OK" if ok else "CHECK FAILURES, see above"))
    if ok:
        log("Next: review `git diff --cached --stat`, then commit on stage/S1 (owner).")
    else:
        log(ABANDON % (" ".join(sorted(new_files)), LOG_REL))
    finish()
    return 0 if ok else 1
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--target", help="trial: apply to this copy of the repo, no git")
    a = ap.parse_args()
    if a.apply:
        sys.exit(apply())
    if a.target:
        trial(a.target)
    else:
        dry_run()
if __name__ == "__main__":
    main()
