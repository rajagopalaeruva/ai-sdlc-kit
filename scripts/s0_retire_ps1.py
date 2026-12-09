#!/usr/bin/env python
"""Stage S0 (ADR-013): retire the PowerShell pipeline scripts. Owner-run.

Default is a DRY RUN: nothing in the repository changes. It computes every edit, writes a report to
ai-sdlc-kit/baseline/s0-dry-run.md and prints a summary.

  python ai-sdlc-kit/scripts/s0_retire_ps1.py            dry run
  python ai-sdlc-kit/scripts/s0_retire_ps1.py --apply    do it (asks before the tag push)

--apply: checks a clean tree on main, runs the baseline, tags pre-S0 and pushes the tag to origin
(this also publishes the commits the tag contains), creates branch stage/S0, git rm of the seven scripts,
edits the files, writes pipeline/runs/s0-retirement-log.md, runs the checks of the ADR-013 Confirmation,
and stages the changes. It does not commit. Log: ai-sdlc-kit/baseline/s0-apply.log.
"""
import argparse
import datetime
import re
import shutil
import subprocess
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
ROOT = KIT.parent
REPO = ROOT / "ServiceForge"
PAYLOAD = Path(__file__).resolve().parent / "s0"
REPORT = KIT / "baseline" / "s0-dry-run.md"
APPLY_LOG = KIT / "baseline" / "s0-apply.log"
LOG_REL = "pipeline/runs/s0-retirement-log.md"

SUB = {"check-gates": "gate", "check-plan": "plan", "check-traceability": "traceability",
       "pipeline-status": "status", "check-push": "push", "guard-accepted-adr": "guard-adr"}
SCRIPTS_PS1 = ["_adr", *SUB]
RE_MATCH = r"(check-(gates|plan|traceability|push)|pipeline-status|guard-accepted-adr|_adr)\.ps1"
NAMES = "|".join(re.escape(n) for n in SUB)
ARGS = r"(?:[ ]-[A-Za-z]+(?:[ ](?!-)[^\s`]+)?)*"
CMD = re.compile(r"(?:powershell -NoProfile -File )?(?:scripts/)?(" + NAMES + r")\.ps1(" + ARGS + r")")
OLDER = re.compile(r"[ ]\((?:the )?older:?[^()]*\.ps1[^()]*\)")
OLDER_SEMI = re.compile(r";[ ]older `[^`]*\.ps1[^`]*` until retired")
OLDER_SENT = re.compile(r"[ ]The older `[^`]*\.ps1[^`]*` remains until retired\.")
PORT = re.compile(r"Port of scripts/([\w-]+)\.ps1")
# Files whose text is left as written (ADR-013 step 4 and 5), or handled by a special rule below.
SKIP_PREFIX = ("pipeline/decisions/adr/ADR-", "pipeline/features/feature-2", "pipeline/plans/feature-2-plan.md")
SPECIAL = {"scripts/tests/test_cli_and_parity.py", "scripts/tests/test_guard_shell.py", ".githooks/pre-push"}
USAGE_PY = ["bug-analysis-skill/scripts/next_id.py", "migration-safety-skill/scripts/find_consumers.py",
            "spec-generation-skill/scripts/lint_spec.py"]
USAGE_PY = [f".claude/skills/{u}" for u in USAGE_PY]
STEERING = REPO / ".kiro" / "steering" / "working-agreement.md"


def git(*args, check=True):
    p = subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and p.returncode != 0:
        raise SystemExit("git %s failed:\n%s%s" % (" ".join(args), p.stdout, p.stderr))
    return p


def cmd_sub(m):
    args = re.sub(r"(?<= )-([A-Za-z]+)", lambda a: "--" + a.group(1).lower(), m.group(2))
    return "python scripts/pipeline.py " + SUB[m.group(1)] + args


def transform(rel, text):
    if rel.endswith(".py"):
        text = PORT.sub(lambda m: "Port of the retired scripts/%s script (tag pre-S0)" % m.group(1), text)
        text = text.replace("(check-push.ps1 loses the text after it)", "(the retired check-push script lost the text after it)")
    text = OLDER.sub("", text)
    text = OLDER_SEMI.sub("", text)
    text = OLDER_SENT.sub("", text)
    text = CMD.sub(cmd_sub, text)
    text = text.replace(" (`python3` on macOS/Linux; ADR-006)", " (launcher `python`, ADR-014)")
    text = re.sub(r"`python scripts/pipeline\.py (plan)` \(or `(python scripts/pipeline\.py plan --feature <n>)`\)", r"`\2`", text)
    if rel.endswith("git-push-review-agent.md"):
        text = text.replace("(add `-Range` if needed)", "(add `--range` if needed)").replace("Use `-Strict`", "Use `--strict`")
    if rel in USAGE_PY:
        text = text.replace("Usage: py ", "Usage: python ")
    return text


def parity_edit(text):
    cls = re.search(r'@unittest\.skipUnless\(POWERSHELL.*?(?=^if __name__)', text, re.S | re.M)
    meth = re.search(r"    def ps\(self.*?(?=^class JsonShapeTests)", text, re.S | re.M)
    head = re.match(r'""".*?"""\n', text, re.S)
    assert cls and meth and head, "test_cli_and_parity.py layout changed"
    text = text.replace(cls.group(0), "").replace(meth.group(0), "")
    text = re.sub(r"^POWERSHELL = .*\n", "", text, flags=re.M)
    doc = ('"""CLI and regression tests for scripts/pipeline.py.\n'
           "Each test copies scripts/ into a throw-away repo layout, so the real pipeline files are never read.\n"
           "The PowerShell parity tests were removed with the .ps1 scripts (ADR-013, stage S0; tag pre-S0).\n"
           '"""\n')
    text = text.replace(head.group(0), doc, 1)
    return text.rstrip("\n") + "\n" if text.count("\r\n") == 0 else text


def read(path):
    return path.read_bytes().decode("utf-8")


def compute():
    """Returns (edits {rel: (old, new)}, new_files {rel: text}, removed [rel], notes [str])."""
    edits, notes = {}, []
    tracked = git("grep", "-l", "-E", RE_MATCH).stdout.split()
    targets = [t for t in tracked if not t.endswith(".ps1") and t not in SPECIAL and not t.startswith(SKIP_PREFIX)]
    targets += [u for u in USAGE_PY if u not in targets]
    for rel in targets:
        old = read(REPO / rel)
        new = transform(rel, old)
        if new != old:
            edits[rel] = (old, new)
    # special files
    p = "scripts/tests/test_guard_shell.py"
    old = read(REPO / p)
    line = "powershell -NoProfile -File scripts/pipeline-status.ps1 -Feature 2"
    assert old.count(line) == 1, "test_guard_shell.py line 295 not found once"
    edits[p] = (old, old.replace(line, "python scripts/pipeline.py status --feature 2"))
    p = "scripts/tests/test_cli_and_parity.py"
    old = read(REPO / p)
    edits[p] = (old, parity_edit(old))
    p = ".githooks/pre-push"
    old = read(REPO / p)
    edits[p] = (old, (PAYLOAD / "pre-push").read_bytes().decode("utf-8"))
    if STEERING.exists():
        old = read(STEERING)
        edits[".kiro/steering/working-agreement.md"] = (old, transform("steering", old))
    else:
        notes.append("steering file not found: skipped")
    new_files = {"scripts/tests/test_pre_push_hook.py": (PAYLOAD / "test_pre_push_hook.py").read_text(encoding="utf-8")}
    removed = ["scripts/%s.ps1" % n for n in SCRIPTS_PS1]
    return edits, new_files, removed, notes


def leftovers(edits):
    out = []
    for rel, (_, new) in edits.items():
        for i, l in enumerate(new.splitlines(), 1):
            if re.search(RE_MATCH, l) and not (rel == "scripts/tests/test_guard_shell.py"):
                out.append("%s:%d: %s" % (rel, i, l.strip()[:160]))
    return out


def dry_run():
    edits, new_files, removed, notes = compute()
    lines = ["# S0 dry run (%s)" % datetime.date.today(), "",
             "Repository: `ServiceForge/`, branch `%s`, HEAD `%s`." % (git("branch", "--show-current").stdout.strip(),
                                                                   git("rev-parse", "--short", "HEAD").stdout.strip()),
             "", "## Git operations (with --apply)", "",
             "1. `git tag pre-S0` and `git push origin pre-S0` (publishes the commits in the tag; asks first).",
             "2. `git switch -c stage/S0`.",
             "3. `git rm` " + ", ".join("`%s`" % r for r in removed) + ".", "",
             "## New files", ""] + ["* `%s`" % f for f in [*new_files, LOG_REL]]
    lines += ["", "## Edited files (%d)" % len(edits), ""]
    for rel, (old, new) in sorted(edits.items()):
        ol, nl = old.splitlines(), new.splitlines()
        changed = [(a, b) for a, b in zip(ol, nl) if a != b] if len(ol) == len(nl) else None
        n = len(changed) if changed is not None else abs(len(ol) - len(nl))
        lines.append("### `%s` (%s)" % (rel, ("%d lines changed" % n) if changed is not None else "line count %d -> %d" % (len(ol), len(nl))))
        for a, b in (changed or [])[:8]:
            lines += ["```", "- " + a.strip()[:200], "+ " + b.strip()[:200], "```"]
        lines.append("")
    left = leftovers(edits)
    lines += ["## Not edited, still naming a script (allowlist)", ""]
    allow = [f for f in git("grep", "--untracked", "-l", "-E", RE_MATCH).stdout.split()
             if f.startswith(SKIP_PREFIX) or f.endswith(".ps1")]
    lines += ["* `%s`" % f for f in allow]
    lines += ["", "## Problems", "", *(["* " + l for l in left] or ["none: no edited file still matches the retirement regex"]),
              *["* " + n for n in notes]]
    REPORT.parent.mkdir(exist_ok=True)
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("DRY RUN. Nothing changed in the repository.")
    print("edited files: %d, new: %d, removed: %d, leftover matches: %d" % (len(edits), len(new_files) + 1, len(removed), len(left)))
    print("report: %s" % REPORT)


# ---------------------------------------------------------------- apply
class Log:
    def __init__(self):
        APPLY_LOG.parent.mkdir(exist_ok=True)
        self.f = APPLY_LOG.open("a", encoding="utf-8")

    def __call__(self, msg):
        print(msg)
        self.f.write(msg + "\n")
        self.f.flush()


def run_checks(log):
    """Returns (list of (name, ok, detail))."""
    res = []
    out = git("grep", "--untracked", "-l", "-E", RE_MATCH, check=False).stdout.split()
    bad = [f for f in out if not (f.startswith("pipeline/decisions/adr/ADR-") or f.startswith("pipeline/features/feature-2")
                                  or f == "pipeline/plans/feature-2-plan.md" or f == LOG_REL)]
    res.append(("grep allowlist", not bad, "unexpected: %s" % bad if bad else "%d files, all allowlisted" % len(out)))
    steer = STEERING.exists() and re.search(RE_MATCH, read(STEERING))
    res.append(("steering has no .ps1", not steer, "ok" if not steer else "still names a script"))
    res.append(("git ls-files scripts/*.ps1 empty", git("ls-files", "--", "scripts/*.ps1").stdout.strip() == "", ""))
    res.append(("pre-S0 tree lists scripts", "pipeline-status.ps1" in git("ls-tree", "pre-S0", "scripts/").stdout, ""))
    rt = git("ls-remote", "--tags", "origin", "pre-S0", check=False).stdout
    res.append(("remote tag pre-S0", "pre-S0" in rt, ""))
    g = git("grep", "-nE", r"(^|[^A-Za-z0-9_])(py|python3) [A-Za-z0-9_./-]+\.py", "--", ".",
            ":!pipeline/decisions/adr/ADR-00*", ":!pipeline/decisions/adr/ADR-01*", check=False).stdout.split("\n")
    allowed = ("pipeline/guardrails/hook-probe-findings.md", "scripts/tests/test_guard_selftest.py",
               "scripts/tests/test_guard_shell.py", "scripts/tests/test_run_summary.py")
    bad = [l for l in g if l and not l.startswith(allowed)]
    res.append(("ADR-014 launcher grep 1", not bad, "; ".join(bad)[:300]))
    g = git("grep", "-nE", r"(^|[^[:alnum:]_./])(py|python3)([^[:alnum:]_.]|$)", "--", ".githooks/pre-push",
            ".claude/skills/build-code-skill/SKILL.md", check=False).stdout.strip()
    res.append(("ADR-014 launcher grep 2 empty", g == "", g[:300]))
    return res


def apply(args):
    log = Log()
    log("=== S0 apply %s ===" % datetime.datetime.now().isoformat(timespec="seconds"))
    if git("status", "--porcelain").stdout.strip():
        raise SystemExit("working tree is not clean; stop.")
    if git("branch", "--show-current").stdout.strip() != "main":
        raise SystemExit("not on main; stop.")
    if not (shutil.which("sh") or Path(r"C:\Program Files\Git\bin\sh.exe").exists()):
        raise SystemExit("sh (Git for Windows) not found; the hook test needs it.")
    head = git("rev-parse", "--short", "HEAD").stdout.strip()
    edits, new_files, removed, notes = compute()
    left = leftovers(edits)
    if left:
        raise SystemExit("edited files still match the regex (run the dry run):\n" + "\n".join(left[:10]))

    def baseline():
        p = subprocess.run([sys.executable, str(KIT / "scripts" / "baseline.py"), "ServiceForge", "--fast"],
                           cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
        return p.stdout
    before = baseline()
    log("baseline before:\n" + "\n".join(before.strip().splitlines()[-12:]))
    if "MATCHES BASELINE: yes" not in before:
        raise SystemExit("baseline does not match before S0; stop.")
    if not args.yes:
        print("\nPushing tag pre-S0 also publishes every commit it contains (7 commits ahead of origin/main) to the public remote.")
        if input("Push tag pre-S0 to origin? Type yes: ").strip() != "yes":
            raise SystemExit("stopped before any change.")
    git("tag", "pre-S0")
    log("tag pre-S0 at %s" % head)
    pr = git("push", "origin", "pre-S0", check=False)
    log("push tag: exit %d %s" % (pr.returncode, (pr.stderr or pr.stdout).strip()[-400:]))
    if pr.returncode != 0:
        raise SystemExit("tag push failed (nothing else changed except the local tag). Fix and delete the tag with: git tag -d pre-S0")
    git("switch", "-c", "stage/S0")
    git("rm", "-q", "--", *removed)
    log("git rm: %d files" % len(removed))
    for rel, (_, new) in edits.items():
        (REPO / rel).write_bytes(new.encode("utf-8"))
    for rel, text in new_files.items():
        (REPO / rel).write_bytes(text.encode("utf-8"))
    log("edited %d files, wrote %d new" % (len(edits), len(new_files)))
    ut = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "scripts/tests"], cwd=REPO,
                        capture_output=True, text=True, encoding="utf-8", errors="replace")
    tail = (ut.stderr or ut.stdout).strip().splitlines()[-3:]
    log("unit tests after: exit %d, %s" % (ut.returncode, " | ".join(tail)))
    after = baseline()
    log("baseline after:\n" + "\n".join(after.strip().splitlines()[-12:]))
    listed = git("grep", "--untracked", "-l", "-E", RE_MATCH, check=False).stdout.split()
    (REPO / LOG_REL).write_text(build_log(head, removed, edits, listed, tail, before, after), encoding="utf-8")
    git("add", "-A", "--", *[r for r in edits if not r.startswith(".kiro/")], *new_files, LOG_REL)
    results = run_checks(log)
    for name, ok, detail in results:
        log("%s: %s %s" % ("PASS" if ok else "FAIL", name, detail))
    ok = ut.returncode == 0 and "MATCHES BASELINE: yes" in after and all(r[1] for r in results)
    log("\nS0 RESULT: %s. Changes are staged on stage/S0, not committed." % ("OK" if ok else "CHECK FAILURES, see above"))
    if ok:
        log("Next: review `git diff --cached --stat`, then commit on stage/S0 (owner).")
    else:
        log("To abandon: git restore --staged --worktree . ; git switch main ; git branch -D stage/S0   (the pre-S0 tag stays).")
    return 0 if ok else 1


def build_log(head, removed, edits, listed, tail, before, after):
    rows = "\n".join("| `%s` | `python scripts/pipeline.py %s` |" % (r, SUB.get(Path(r).stem, "(internal helper, no command)")) for r in removed)
    files = "\n".join("* `%s`" % f for f in sorted(listed))
    edited = "\n".join("* `%s`" % f for f in sorted(edits))
    keep = lambda s: "\n".join(s.strip().splitlines()[-12:])
    return f"""# S0 retirement log (ADR-013)

Date: {datetime.date.today()}. Starting commit `{head}` (tag `pre-S0`, pushed to origin). Branch `stage/S0`.

## Retired scripts and their replacements

| Retired (restore from tag `pre-S0`) | Replacement |
|---|---|
{rows}

## Files that still name a retired script (output of `git grep --untracked -l`)

Accepted and proposed ADRs are history. The Feature 2 spec and plan record commands that were run, so they stay as written.

{files}

## Files edited by S0

{edited}

## Tests

* After S0, `python -m unittest discover -s scripts/tests`: {' | '.join(tail)}. Before S0: 173 tests (8 parity tests removed, 4 hook tests added).

## Baseline before

```
{keep(before)}
```

## Baseline after

```
{keep(after)}
```
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--yes", action="store_true", help="do not ask before pushing the tag")
    args = ap.parse_args()
    if args.apply:
        sys.exit(apply(args))
    dry_run()


if __name__ == "__main__":
    main()
