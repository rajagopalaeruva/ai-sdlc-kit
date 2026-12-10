"""Build the S4g payload: the ai-sdlc/ files that changed between two ServiceForge commits (S4c-fix 08c07df -> S4f 9e1d333).
Run once from ServiceForge-AI-SDLC/:  py ai-sdlc-kit/scripts/s4g/make_payload.py [BASE] [FINAL]
Writes payload/<path> (LF, from the FINAL blob) and manifest.json (sha256 of the BASE and FINAL blob, LF)."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2] / "ServiceForge"
BASE = sys.argv[1] if len(sys.argv) > 1 else "08c07df"
FINAL = sys.argv[2] if len(sys.argv) > 2 else "9e1d333"


def git(*a):
    return subprocess.run(["git", "-C", str(REPO)] + list(a), capture_output=True, check=True).stdout


def sha(b):
    return hashlib.sha256(b).hexdigest()


files = git("diff", "--name-status", "--no-renames", BASE, FINAL, "--", "ai-sdlc").decode().splitlines()
manifest = {"base": BASE, "final": FINAL, "files": {}}
for ln in files:
    st, rel = ln.split("\t")
    if st not in ("A", "M"):
        raise SystemExit("unsupported change %s" % ln)
    data = git("show", "%s:%s" % (FINAL, rel))
    base = git("show", "%s:%s" % (BASE, rel)) if st == "M" else None
    out = HERE / "payload" / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    manifest["files"][rel] = {"base_sha256": sha(base) if base is not None else None, "final_sha256": sha(data)}
(HERE / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
print("%d files, base %s, final %s" % (len(files), BASE, FINAL))
