"""S4c validation driver: runs validator-agent over every live fact of discovery-001 in batches, unattended.
Run from ServiceForge-AI-SDLC/ (owner, own terminal):
  py ai-sdlc-kit/spike/s4c_validate.py --plan             show the batches, run nothing
  py ai-sdlc-kit/spike/s4c_validate.py --test 5           one small test batch (first 5 facts), file verdicts/discovery-001-test.jsonl
  py ai-sdlc-kit/spike/s4c_validate.py                    all batches; a batch whose verdict file exists is skipped (resume)
  py ai-sdlc-kit/spike/s4c_validate.py --batch 3          only batch 3 (rerun: delete its verdict file first)
Each batch: one kiro-cli session of validator-agent (read + write to sdlc-docs/knowledge/discovery/verdicts/ only),
then `discovery check`, then a check that nothing outside sdlc-docs/ changed. Stops at the first problem.
Progress: ai-sdlc-kit/baseline/s4c-validation-log.md. Agent output: ai-sdlc-kit/spike/s4c-06-validator-<n>.txt.
Commits nothing."""
import argparse, datetime, json, re, subprocess, sys
from pathlib import Path

ROOT = Path.cwd()
REPO = ROOT / "ServiceForge"
KIT = ROOT / "ai-sdlc-kit"
LEDGER = REPO / "sdlc-docs/knowledge/discovery/facts.jsonl"
VDIR = REPO / "sdlc-docs/knowledge/discovery/verdicts"
LOG = KIT / "baseline/s4c-validation-log.md"
AISDLC = [sys.executable, "ai-sdlc/scripts/aisdlc.py"]


def live_facts():
    out = []
    for ln in LEDGER.read_text(encoding="utf-8").splitlines():
        if ln.strip():
            f = json.loads(ln)
            if not f.get("superseded_by"):
                out.append(f["id"])
    return out


def log(msg):
    line = "* %s %s" % (datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), msg)
    print(line, flush=True)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def run(cmd, cwd, timeout=None):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                          timeout=timeout, stdin=subprocess.DEVNULL)


def brief(ids, vfile, commit):
    utc = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    return f"""Dispatch brief from the orchestrator (workflow discovery-001, stage validation, step 1). You are the checker: validator-agent.
Read first: ai-sdlc/stages/discovery/validation.md and ai-sdlc/stages/discovery/ledger-format.md (Verdict section).
Repository ServiceForge, branch discovery/serviceforge-baseline, commit {commit}. Product code (backend, frontend, README.md) is identical to 08c07df.
Facts in scope (in sdlc-docs/knowledge/discovery/facts.jsonl): {", ".join(ids)}.
For each fact, read the cited source (file, symbol or line) yourself and decide from the code, not from the maker's documents:
* validated: the claim is true at this commit; contradicted: the claim is false or overstated (say what is true); unverifiable: the repository cannot settle it (for example support or end-of-life status from general knowledge).
* Unknown facts state that something cannot be found: validated if you confirm the repository does not answer it within backend, frontend, README.md; contradicted if it does (give the answer).
* Inferred facts: validated only if the cited evidence supports the inference.
* Facts citing sdlc-docs/knowledge/discovery/validation-commands.json: compare with that file; method "command".
Write exactly one JSON line per fact, in id order, to {vfile} (create the file; write nothing else anywhere):
{{"fact": "F-nnnn", "verdict": "validated|contradicted|unverifiable", "method": "cross-check|command|test", "evidence": "file:line or symbol you read, and what it shows", "by": "validator-agent", "at": "{utc[:10]}"}}
Evidence must name what you read. Do not edit the ledger, the documents or any other file. Do not ask questions; use unverifiable with a reason.
Reply with three counts (validated, contradicted, unverifiable) and the ids of contradicted facts."""


def batch(n, ids, name, timeout):
    vrel = "sdlc-docs/knowledge/discovery/verdicts/discovery-001-%s.jsonl" % name
    if (REPO / vrel).exists():
        log("batch %s skipped: %s exists" % (name, vrel))
        return True
    commit = run(["git", "rev-parse", "HEAD"], REPO).stdout.strip()
    bfile = KIT / ("spike/s4c-briefs/06-validation-%s.md" % name)
    bfile.write_text(brief(ids, vrel, commit), encoding="utf-8")
    out = KIT / ("spike/s4c-06-validator-%s.txt" % name)
    log("batch %s started: %d facts %s..%s" % (name, len(ids), ids[0], ids[-1]))
    p = run([sys.executable, str(KIT / "spike/s4c_stage.py"), "validator-agent", str(bfile), str(out), str(timeout)], ROOT, timeout + 120)
    log("batch %s agent: %s" % (name, " | ".join(p.stdout.strip().splitlines()[-2:])))
    if "outside sdlc-docs: none" not in p.stdout:
        log("STOP: a file outside sdlc-docs/ changed, or the runner failed. See %s" % out.name)
        return False
    vf = REPO / vrel
    if not vf.exists():
        log("STOP: the validator wrote no verdict file. See %s" % out.name)
        return False
    rows = [json.loads(x) for x in vf.read_text(encoding="utf-8").splitlines() if x.strip()]
    got = {r.get("fact") for r in rows}
    missing = [i for i in ids if i not in got]
    kinds = {k: sum(1 for r in rows if r.get("verdict") == k) for k in ("validated", "contradicted", "unverifiable")}
    log("batch %s verdicts: %d rows %s; missing %s" % (name, len(rows), kinds, missing or "none"))
    c = run(AISDLC + ["discovery", "check"], REPO)
    first = (c.stdout + c.stderr).strip().splitlines()
    log("batch %s discovery check: exit %d %s" % (name, c.returncode, " | ".join(first[:3])))
    if c.returncode != 0:
        log("STOP: discovery check failed after batch %s. Fix the verdict file, or delete it and rerun --batch %s." % (name, name))
        return False
    return True


def summary():
    s = run(AISDLC + ["discovery", "status"], REPO).stdout.strip().splitlines()
    log("status: %s" % (s[0] if s else "?"))
    rows = []
    for f in sorted(VDIR.glob("discovery-001-*.jsonl")):
        rows += [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]
    contra = sorted({r["fact"] for r in rows if r.get("verdict") == "contradicted"})
    unver = sorted({r["fact"] for r in rows if r.get("verdict") == "unverifiable"})
    nov = [i for i in live_facts() if i not in {r["fact"] for r in rows}]
    log("contradicted (%d): %s" % (len(contra), ", ".join(contra) or "none"))
    log("unverifiable (%d): %s" % (len(unver), ", ".join(unver) or "none"))
    log("no verdict (%d): %s" % (len(nov), ", ".join(nov[:40]) or "none"))
    st = run(AISDLC + ["discovery", "check", "--strict"], REPO)
    log("discovery check --strict: exit %d (%s)" % (st.returncode, " | ".join((st.stdout + st.stderr).strip().splitlines()[:2])))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--test", type=int, default=0)
    ap.add_argument("--batch", type=int, default=0)
    ap.add_argument("--size", type=int, default=50)
    ap.add_argument("--timeout", type=int, default=2700)
    a = ap.parse_args()
    if not (REPO / ".git").exists():
        sys.exit("run from ServiceForge-AI-SDLC/ (ServiceForge/ not found here)")
    br = run(["git", "branch", "--show-current"], REPO).stdout.strip()
    if br != "discovery/serviceforge-baseline":
        sys.exit("ServiceForge is on %r, expected discovery/serviceforge-baseline" % br)
    ids = live_facts()
    if a.test:
        ok = batch(0, ids[:a.test], "test", a.timeout)
        sys.exit(0 if ok else 1)
    batches = [ids[i:i + a.size] for i in range(0, len(ids), a.size)]
    if a.plan:
        for n, b in enumerate(batches, 1):
            print("batch %d: %d facts %s..%s" % (n, len(b), b[0], b[-1]))
        return
    log("validation run: %d live facts, %d batches of up to %d" % (len(ids), len(batches), a.size))
    for n, b in enumerate(batches, 1):
        if a.batch and n != a.batch:
            continue
        if not batch(n, b, str(n), a.timeout):
            sys.exit(1)
    summary()
    log("DONE. Next: new chat, 'Read ai-sdlc-kit/SESSION-BRIEF.md, last section'.")


if __name__ == "__main__":
    main()
