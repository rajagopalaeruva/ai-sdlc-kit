#!/usr/bin/env python
"""Stage S3a (ADR-012): create ai-sdlc/, move the framework into it, add init. Owner-run.
  python ai-sdlc-kit/scripts/s3_framework.py                      dry run: lists every move, edit and new file, writes the report
  python ai-sdlc-kit/scripts/s3_framework.py --apply              do it (clean tree on main, baseline, tag pre-S3a, branch stage/S3a)
  python ai-sdlc-kit/scripts/s3_framework.py --target DIR         trial: apply to a plain copy of ServiceForge (no .git), run the checks
  python ai-sdlc-kit/scripts/s3_framework.py --repo DIR --apply   test --apply on a git clone of ServiceForge
Run from ServiceForge-AI-SDLC/. Report: ai-sdlc-kit/baseline/s3-dry-run.md. Apply log: ai-sdlc-kit/baseline/s3-apply.log.
--apply refuses to run unless the plan still matches the digest in the report you read. It stages the changes on stage/S3a
and does not commit. The tag pre-S3a stays local.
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
sys.path.insert(0, str(HERE / "s3"))
import s3_lib as lib  # noqa: E402

PAYLOAD = HERE / "s3" / "payload"
KIT_AISDLC = KIT / "ai-sdlc"
REPORT = KIT / "baseline" / "s3-dry-run.md"
APPLY_LOG = KIT / "baseline" / "s3-apply.log"
LOG_REL = "sdlc-docs/state/runs/s3a-framework-log.md"
# Only the folders and files the plan writes. The old scripts/, tools/ and pipeline/ folders are not added: the moves and the git rm
# are already staged, and untracked leftovers there (derived memory files) must not be swept in (Reviewer finding 1).
STAGE_PATHS = ["ai-sdlc", "sdlc-docs", ".claude", ".kiro/agents", ".kiro/skills", ".kiro/hooks", ".githooks", ".gitignore",
               ".pushscan-allow", "AGENTS.md", "CLAUDE.md", "README.md"]
ABANDON = ("To abandon (run in ServiceForge/, in this order):\n"
           "  git restore --staged --worktree .\n"
           "  if (Test-Path ai-sdlc/tools/memory_pipeline/node_modules) { Move-Item ai-sdlc/tools/memory_pipeline/node_modules tools/memory_pipeline/node_modules }   # untracked: git does not put it back, and the next line would delete it\n"
           "  git clean -fd -- ai-sdlc .kiro/agents .kiro/skills sdlc-docs/state/runs/s3a-framework-log.md\n"
           "  git switch main ; git branch -D stage/S3a ; git tag -d pre-S3a\n"
           "  Then run the baseline (py ai-sdlc-kit/scripts/baseline.py ServiceForge).")


def git(*args, repo=None, check=True):
    p = subprocess.run(["git", *args], cwd=repo or REPO, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and p.returncode != 0:
        raise SystemExit("git %s failed:\n%s%s" % (" ".join(args), p.stdout, p.stderr))
    return p


def run(cmd, cwd, timeout=900):
    env = {k: v for k, v in os.environ.items() if k != "PIPELINE_LAYOUT"}
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                          stdin=subprocess.DEVNULL, timeout=timeout, env=env)


def tracked(repo, rel):
    return git("ls-files", "--error-unmatch", "--", rel, repo=repo, check=False).returncode == 0


# ---------- writing ----------
def write_all(repo, plan, use_git):
    repo = Path(repo)
    clash = [r for r in plan.creates if (repo / r).exists() and r not in plan.edits]
    if clash:
        raise SystemExit("new files already exist: %s" % clash[:5])
    for old, new in plan.moves:
        (repo / new).parent.mkdir(parents=True, exist_ok=True)
        if use_git and tracked(repo, old):
            git("mv", old, new, repo=repo)
        else:
            shutil.move(str(repo / old), str(repo / new))
    for old, kept in plan.dups:
        if use_git and tracked(repo, old):
            git("rm", "-q", "--", old, repo=repo)
        else:
            (repo / old).unlink()
    for old, new in plan.dir_moves:
        if (repo / old).is_dir():
            (repo / new).parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(repo / old), str(repo / new))
    for new, (_, text, _) in plan.edited_moves.items():
        (repo / new).write_bytes(lib.emit(text, plan.crlf.get(new, False)).encode("utf-8"))
    for rel, (_, text, _) in plan.edits.items():
        (repo / rel).write_bytes(lib.emit(text, plan.crlf.get(rel, False)).encode("utf-8"))
    for rel, text in plan.creates.items():
        if rel in plan.edits:
            continue
        f = repo / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(text.encode("utf-8"))


def verify_staged(repo, plan):
    out = git("diff", "--cached", "-M", "--name-status", repo=repo).stdout.splitlines()
    renames, rest, seen = {}, [], set()
    for ln in out:
        parts = ln.split("\t")
        if parts[0].startswith("R"):
            renames[(parts[1], parts[2])] = parts[0]
            seen.update(parts[1:])
        else:
            rest.append((parts[0], parts[1]))
            seen.add(parts[1])
    problems = []
    for old, new in plan.moves:
        code = renames.get((old, new))
        if new in plan.edited_moves:
            if code is None and not (("D", old) in rest and ("A", new) in rest):
                problems.append("%s -> %s is neither a rename nor delete plus add" % (old, new))
        elif code != "R100":
            problems.append("%s -> %s is %s, expected R100" % (old, new, code or "not a rename"))
    for o, _ in plan.dups:
        if ("D", o) not in rest:
            problems.append("duplicate %s was not removed" % o)
    allowed = set(plan.edits) | set(plan.creates) | {LOG_REL} | {n for _, n in plan.moves} | {o for o, _ in plan.moves} | {o for o, _ in plan.dups}
    problems += ["unexpected change: %s" % p for p in sorted(seen - allowed)]
    adr = [p for p in plan.moves if "/adr/ADR-" in p[0]]
    problems += ["ADR %s is not R100" % o for o, n in adr if renames.get((o, n)) != "R100"]
    return problems


# ---------- checks ----------
def memory_ids(repo, where):
    node = shutil.which("node")
    tool = Path(repo) / ("ai-sdlc/tools/memory_pipeline" if where == "after" else "tools/memory_pipeline")
    if not node or not (tool / "node_modules").exists():
        return None
    script = HERE / "s3" / "memory_ids.mjs" if where == "after" else HERE / "s2" / "memory_ids.mjs"
    p = run([node, str(script), str(repo)], repo, timeout=180)
    try:
        return json.loads(p.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        raise SystemExit("memory_ids.mjs (%s) failed:\n%s%s" % (where, p.stdout, p.stderr[-800:]))


def checks(repo, plan, before, strict=False, fast=False):
    repo = Path(repo)
    res = []
    py = [sys.executable, "ai-sdlc/scripts/pipeline.py"]

    def skip(name, why):
        res.append((name, not strict, ("MISSING PREREQUISITE: " if strict else "SKIPPED: ") + why))
    out = run([sys.executable, str(KIT / "scripts" / "baseline.py"), str(repo)] + (["--fast"] if fast else []), ROOT).stdout
    res.append(("baseline commands", "MATCHES BASELINE: yes" in out, " | ".join(out.strip().splitlines()[-4:])))
    p = run(py + ["paths", "--check"], repo)
    fails = [ln for ln in p.stdout.splitlines() if ln.startswith("FAIL")]
    real = [ln for ln in fails if not re.search(r"memory_store\.extracted\.json|sync\.log", ln)]  # untracked derived files of a plain copy
    res.append(("paths --check exits 0", p.returncode == 0 or (not real and not (repo / ".git").exists()),
                " | ".join(real[:3]) or ("ok" if p.returncode == 0 else "only untracked derived files (plain copy)")))
    p = run([sys.executable, "ai-sdlc/scripts/aisdlc.py", "init", "--check"], repo)
    res.append(("init --check (installed copies equal sources)", p.returncode == 0, p.stdout.strip()[-200:]))
    for sub in (["policy", "--validate"], ["scopes", "--check"]):
        p = run([sys.executable, "ai-sdlc/scripts/aisdlc.py", *sub], repo)
        res.append(("aisdlc " + " ".join(sub), p.returncode == 0, p.stdout.strip()[-160:]))
    bad = []
    for d in sorted((repo / "sdlc-docs/state/workflows").iterdir()):
        p = run([sys.executable, "ai-sdlc/scripts/aisdlc.py", "state", "check", d.name, "--root", str(repo)], repo)
        if p.returncode != 0:
            bad.append("%s: %s" % (d.name, p.stdout.strip()[-100:]))
    res.append(("state check on every workflow", not bad, "; ".join(bad[:2]) or "all valid"))
    derived = {"memory_store.extracted.json", "sync.log", ".sync.lock"}  # untracked, regenerated; the old copies stay behind
    gone = [d for d in ("pipeline", "scripts", "tools/memory_pipeline") if (repo / d).is_dir() and any(
        f.is_file() and not ({"__pycache__", "node_modules"} & set(f.parts)) and f.name not in derived for f in (repo / d).rglob("*"))]
    res.append(("old framework folders hold no files", not gone, ", ".join(gone) or "none"))
    after = memory_ids(repo, "after")
    if before["memory"] is None or after is None:
        skip("memory ids and pointers", "node or node_modules not found")
    else:
        lost = sorted(set(before["memory"]["ids"]) - set(after["ids"]))
        new = sorted(set(after["ids"]) - set(before["memory"]["ids"]))
        res.append(("memory record ids: none lost; only ADR-015 is new", not lost and new in ([], ["mem-x-adr-015"]),
                    "%d ids; lost %s; new %s" % (len(after["ids"]), lost[:5], new[:5])))
        res.append(("memory source paths resolve", not after["unresolved"], "; ".join(after["unresolved"][:4]) or "all resolve"))
    files = lib.list_files(repo)
    paths = set(files)
    got = lib.broken_links(paths, {f: (repo / f).read_bytes().decode("utf-8", "replace") for f in files if f.endswith(".md")})
    known = set(plan.new_breaks)
    mv = dict(plan.moves)
    already = {(mv.get(f, f), l) for f, l in before["links"]}  # broken before S3a, so not caused by it
    new = [b for b in got if b in known]
    unexpected = [b for b in got if b not in known and b not in already]
    res.append(("relative links: no new breaks beyond the dry run", not unexpected, ("unexpected: %s" % unexpected[:3]) if unexpected
                else "%d predicted new breaks present, none unexpected" % len(new)))
    lm = run([sys.executable, str(KIT / "scripts" / "layer_manifest.py"), str(repo), "--layout", "v2"], ROOT)
    if lm.returncode in (0, 1) and (repo / ".git").exists():
        res.append(("layer manifest --layout v2 exits 0", lm.returncode == 0, " | ".join(lm.stdout.strip().splitlines()[-3:])))
    else:
        skip("layer manifest --layout v2", "needs a git repo (use --repo on a clone)")
    return res


def before_facts(repo):
    files = lib.list_files(repo)
    texts = {}
    for f in files:
        if f.endswith(".md"):
            try:
                texts[f] = (Path(repo) / f).read_bytes().decode("utf-8", "replace")
            except OSError:
                pass
    return {"memory": memory_ids(repo, "before"), "links": lib.broken_links(set(files), texts)}


# ---------- report ----------
def report(plan, repo, head):
    L = ["# S3a dry run: framework layer (ADR-012)", "",
         "Plan digest: %s (HEAD %s). Generated by `s3_framework.py`; nothing was changed." % (lib.digest(plan), head), "",
         "| What | Count |", "|---|---|", "| renames (git mv) | %d |" % len(plan.moves),
         "| renames whose content is edited (not R100) | %d |" % len(plan.edited_moves),
         "| files edited in place | %d |" % len(plan.edits), "| new files | %d |" % len(plan.creates),
         "| identical duplicates removed (git rm) | %d |" % len(plan.dups), "| untracked folders moved | %d |" % len(plan.dir_moves), "| errors | %d |" % len(plan.errors), ""]
    if plan.errors:
        L += ["## Errors", ""] + ["* " + e for e in plan.errors] + [""]
    if plan.notes:
        L += ["## Notes", ""] + ["* " + n for n in plan.notes] + [""]
    L += ["## Renames", "", "| Old | New | Content |", "|---|---|---|"]
    L += ["| `%s` | `%s` | %s |" % (o, n, "edited" if n in plan.edited_moves else "R100") for o, n in plan.moves]
    for o, kept in plan.dups:
        L.append("| `%s` | removed: identical copy already at `%s` | git rm |" % (o, kept))
    for o, n in plan.dir_moves:
        L.append("| `%s` (untracked) | `%s` | moved, not tracked |" % (o, n))
    L += ["", "## Edits in place", "", "| File | Lines changed |", "|---|---|"]

    def dl(a, b):
        import difflib
        return sum(1 for x in difflib.ndiff(a.split("\n"), b.split("\n")) if x[:1] in "+-")
    for rel, (a, b, _) in sorted(plan.edits.items()):
        L.append("| `%s` | %d |" % (rel, dl(a, b)))
    L += ["", "## Edited renames (content changed after the move)", "", "| File | Lines changed |", "|---|---|"]
    for rel, (a, b, _) in sorted(plan.edited_moves.items()):
        L.append("| `%s` | %d |" % (rel, dl(a, b)))
    L += ["", "## New files", "", "| File | Origin |", "|---|---|"]
    for rel in sorted(plan.creates):
        L.append("| `%s` | %s |" % (rel, plan.sources.get(rel, "payload (written by this script)")))
    L += ["", "## Protected files this change touches (owner-run only)", ""]
    prot = lib.protected_touched(repo, plan)
    L += ["* `%s`" % p for p in prot]
    L += ["", "## Known breakage this change leaves (decision for the owner)", "",
          "* `.github/hooks/guard.json` still calls `python scripts/pipeline.py ...`. That path no longer exists, so the Copilot CLI guard "
          "does not work until ADR-010 is decided and the file is updated. `guard-selftest` still passes (it checks the file text only). "
          "No stage edits `.github/` (owner decision, ADR-012 precondition).",
          "* The guard patterns do not cover `.kiro/agents/*.json`, `.claude/agents/*` or `ai-sdlc/agents/*`. Option: protect them as well "
          "(every agent edit would then ask). Not done; say if you want it.",
          "* `.kiro/steering/` is git-ignored, so `.kiro/steering/sdlc/` (installed by `init` once `ai-sdlc/steering/` has files, S3b) "
          "would be ignored too. S3b adds the `.gitignore` exception.", "",
          "## Files that still name the product (temporary exclusions, removed by S3b)", ""]
    L += ["* `%s`" % p for p in plan.leftovers] + ["", "## Old-root tokens left in files this script writes (must be empty)", ""]
    L += (["* " + h for h in plan.old_root_hits] or ["none"]) + ["", "## Relative links that break because of the moves", ""]
    L += (["* `%s` -> `%s`" % b for b in plan.new_breaks] or ["none"]) + [""]
    return "\n".join(L)


# ---------- modes ----------
def dry_run():
    plan = lib.compute(REPO, KIT_AISDLC, PAYLOAD)
    head = git("rev-parse", "--short", "HEAD").stdout.strip() if (REPO / ".git").exists() else "no git"
    REPORT.write_text(report(plan, REPO, head), encoding="utf-8")
    print("renames %d (edited %d), edits %d, new files %d, S3b exclusions %d, old-root leftovers %d, new broken links %d, errors %d" % (
        len(plan.moves), len(plan.edited_moves), len(plan.edits), len(plan.creates), len(plan.leftovers), len(plan.old_root_hits),
        len(plan.new_breaks), len(plan.errors)))
    print("plan digest %s (HEAD %s)" % (lib.digest(plan), head))
    for e in plan.errors[:20]:
        print("ERROR:", e)
    for h in plan.old_root_hits[:10]:
        print("OLD ROOT:", h)
    print("Report written to", REPORT)
    return 1 if plan.errors or plan.old_root_hits else 0


def trial(target, fast):
    target = Path(target).resolve()
    if target == REPO.resolve() or (target / ".git").exists():
        raise SystemExit("--target must be a plain copy of ServiceForge without .git (found %s); use --repo for a clone." % target)
    plan = lib.compute(target, KIT_AISDLC, PAYLOAD)
    if plan.errors:
        raise SystemExit("S3a cannot run:\n  " + "\n  ".join(plan.errors))
    before = before_facts(target)
    write_all(target, plan, False)
    bad = 0
    for name, ok, detail in checks(target, plan, before, fast=fast):
        print("%s: %s %s" % ("SKIP" if detail.startswith("SKIPPED") else "PASS" if ok else "FAIL", name, detail))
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
    if not shutil.which("node") or not (REPO / "tools/memory_pipeline/node_modules").exists():
        raise SystemExit("node and tools/memory_pipeline/node_modules are required: the memory checks must run.")
    head = git("rev-parse", "--short", "HEAD").stdout.strip()
    print("repo: %s (branch main at %s)" % (REPO, head))
    plan = lib.compute(REPO, KIT_AISDLC, PAYLOAD)
    if plan.errors or plan.old_root_hits:
        raise SystemExit("S3a cannot run:\n  " + "\n  ".join(plan.errors + plan.old_root_hits))
    want = re.search(r"Plan digest: (\w+) ", REPORT.read_text(encoding="utf-8")) if REPORT.is_file() else None
    have = lib.digest(plan)
    if not want or want.group(1) != have:
        raise SystemExit("the plan (%s) differs from the dry-run report (%s). Run the dry run again, read the report, then --apply."
                         % (have, want.group(1) if want else "no report"))
    base = [sys.executable, str(KIT / "scripts" / "baseline.py"), str(REPO)]
    before_b = run(base, ROOT).stdout
    log("baseline before:\n" + "\n".join(before_b.strip().splitlines()[-12:]))
    if "MATCHES BASELINE: yes" not in before_b:
        finish()
        raise SystemExit("baseline does not match before S3a; stop.")
    if git("tag", "--list", "pre-S3a").stdout.strip():
        finish()
        raise SystemExit("tag pre-S3a already exists (an earlier attempt). `git tag -d pre-S3a` if that attempt was abandoned, then retry.")
    facts = before_facts(REPO)
    git("tag", "pre-S3a")
    log("tag pre-S3a at %s (local, not pushed)" % head)
    sw = git("switch", "-c", "stage/S3a", check=False)
    if sw.returncode != 0:
        git("tag", "-d", "pre-S3a")
        finish()
        raise SystemExit("could not create branch stage/S3a (exists?). The tag was removed again.\n" + sw.stderr)
    try:
        write_all(REPO, plan, True)
        log("moved %d files, edited %d, created %d" % (len(plan.moves), len(plan.edits) + len(plan.edited_moves), len(plan.creates)))
        results = checks(REPO, plan, facts, strict=True)
        body = ["# S3a framework layer log (ADR-012)", "",
                "Starting commit `%s` (tag `pre-S3a`), branch `stage/S3a`, %s. Plan digest %s." % (head, datetime.date.today(), have), "",
                "## Checks", ""] + ["* %s: %s %s" % ("PASS" if ok else "FAIL", n, d) for n, ok, d in results]
        body += ["", "## Relative links broken by the moves (known breaks, ADR-012 D3)", ""]
        body += ["* `%s` -> `%s`" % b for b in plan.new_breaks] or ["none"]
        body += ["", "## Known breakage", "", "* `.github/hooks/guard.json` still calls `python scripts/pipeline.py`, which no longer exists: "
                 "the Copilot guard does not work until ADR-010 is decided.", ""]
        body += ["## Baseline before", "```"] + before_b.strip().splitlines()[-12:] + ["```", ""]
        (REPO / LOG_REL).parent.mkdir(parents=True, exist_ok=True)
        (REPO / LOG_REL).write_text("\n".join(body) + "\n", encoding="utf-8")
        git("add", "-A", "--", *[p for p in STAGE_PATHS if (REPO / p).exists() or tracked(REPO, p)])
        problems = verify_staged(REPO, plan)
        results.append(("staged diff: moves are R100 (or listed), nothing else", not problems, "; ".join(problems[:3]) or "ok"))
    except BaseException as e:
        log("ERROR after writing files: %r. Files may be half written." % (e,))
        log(ABANDON)
        finish()
        raise
    for name, ok, detail in results:
        log("%s: %s %s" % ("PASS" if ok else "FAIL", name, detail))
    ok = all(r[1] for r in results)
    log("\nS3a RESULT: %s. Changes are staged on stage/S3a, not committed." % ("OK" if ok else "CHECK FAILURES, see above"))
    log("Next: review `git diff --cached -M --stat`, then commit on stage/S3a (owner)." if ok else ABANDON)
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
