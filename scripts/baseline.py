"""Run the Wave 0 baseline commands once and print one line per command.

Standard library only. Read-only: it runs the repo's own check commands and compares each
result with the recorded baseline (baseline/wave0-baseline.md). Output is compact on purpose.

Usage (from anywhere):
    py scripts/baseline.py <ServiceForge-root> [--fast] [--json]
--fast skips the two slow suites (Python unit tests, memory tool tests).
Exit code 0 when every result matches the baseline, 1 otherwise.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

# name -> (expected exit code, expected number of lines starting with "FAIL")
PIPELINE = [
    ("status f1", ["status", "--feature", "1"], 0, 0),
    ("gate f1", ["gate", "--role", "Developer", "--feature", "1"], 1, 2),
    ("plan f1", ["plan", "--feature", "1"], 1, 1),
    ("traceability f1", ["traceability", "--feature", "1"], 0, 0),
    ("status f2", ["status", "--feature", "2"], 0, 0),
    ("gate f2", ["gate", "--role", "Developer", "--feature", "2"], 1, 1),
    ("plan f2", ["plan", "--feature", "2"], 0, 0),
    ("traceability f2", ["traceability", "--feature", "2"], 1, 1),
    ("guard-selftest", ["guard-selftest"], 0, 0),
]


def run(cmd, cwd, timeout=600):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, errors="replace", timeout=timeout)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--fast", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    root = Path(a.root).resolve()
    results = []

    # the framework moved from scripts/ and tools/ to ai-sdlc/ in stage S3a
    moved = (root / "ai-sdlc" / "scripts" / "pipeline.py").is_file()
    scripts = "ai-sdlc/scripts" if moved else "scripts"
    mem = root / ("ai-sdlc/tools/memory_pipeline" if moved else "tools/memory_pipeline")
    for name, args, exp_code, exp_fail in PIPELINE:
        code, out = run([sys.executable, scripts + "/pipeline.py", *args], root)
        fails = sum(1 for ln in out.splitlines() if ln.startswith("FAIL"))
        results.append((name, code, "%d FAIL line(s)" % fails, code == exp_code and fails == exp_fail))

    if not a.fast:
        code, out = run([sys.executable, "-m", "unittest", "discover", "-s", scripts + "/tests"], root)
        m = re.search(r"Ran (\d+) tests", out)
        ok = code == 0
        results.append(("python unit tests", code, "%s tests, %s" % (m.group(1) if m else "?", "OK" if ok else "FAILED"), ok))

        node = shutil.which("node")
        if node and (mem / "node_modules").exists():
            code, out = run([node, "--test", "--test-reporter=tap", *[str(p) for p in sorted((mem / "test").glob("*.test.mjs"))]], mem)
            nums = {k: int(v) for k, v in re.findall(r"^# (tests|pass|fail|skipped) (\d+)", out, re.M)}
            # baseline: 171 tests, 7 fail, 4 skipped; compare fail and skipped, not the total
            good = nums.get("fail") == 7 and nums.get("skipped") == 4
            results.append(("memory tests", code, "tests %s, pass %s, fail %s, skipped %s" % (
                nums.get("tests", "?"), nums.get("pass", "?"), nums.get("fail", "?"), nums.get("skipped", "?")), good))
        else:
            results.append(("memory tests", -1, "skipped (node or node_modules missing)", True))

    allok = all(r[3] for r in results)
    if a.json:
        print(json.dumps({"matches_baseline": allok, "results": [dict(name=r[0], exit=r[1], detail=r[2], ok=r[3]) for r in results]}, indent=2))
    else:
        for name, code, detail, ok in results:
            print("%-18s exit %-3s %-40s %s" % (name, code, detail, "ok" if ok else "DIFFERS FROM BASELINE"))
        print("MATCHES BASELINE: " + ("yes" if allok else "NO"))
    return 0 if allok else 1


if __name__ == "__main__":
    sys.exit(main())
