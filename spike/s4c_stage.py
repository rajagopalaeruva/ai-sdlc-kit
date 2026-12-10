"""S4c: run one agent session non-interactively in the real ServiceForge repo, then check the tree.
Usage (from ServiceForge-AI-SDLC/): py ai-sdlc-kit/spike/s4c_stage.py <agent> <brief-file> <out-file> [timeout-s]
Trusted tools: read, write (no shell). Fails if anything outside sdlc-docs/ changed.
"""
import re, subprocess, sys
from pathlib import Path
agent, brief, out = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
timeout = int(sys.argv[4]) if len(sys.argv) > 4 else 1500
repo = Path("ServiceForge").resolve()
cmd = ["kiro-cli", "chat", "--no-interactive", "--agent", agent, "--trust-tools=read,write", brief.read_text(encoding="utf8")]
try:
    r = subprocess.run(cmd, cwd=repo, capture_output=True, text=True, encoding="utf8", errors="replace", timeout=timeout)
    code, text = r.returncode, r.stdout + "\n--stderr--\n" + r.stderr
except subprocess.TimeoutExpired as e:
    code, text = "timeout", str(e.stdout or "") + "\n--stderr--\n" + str(e.stderr or "")
text = re.sub(r"\x1b\[[0-9;?]*[a-zA-Z]", "", text)
out.write_text(f"agent {agent} exit {code}\n" + text, encoding="utf8")
st = subprocess.run(["git", "-c", "core.quotePath=false", "status", "--porcelain", "-uall"], cwd=repo, capture_output=True, text=True, encoding="utf8").stdout.splitlines()
outside = [l for l in st if not l[3:].startswith("sdlc-docs/")]
print(f"agent {agent} exit {code}, output {len(text)} chars -> {out}")
print("changed:", len(st), "outside sdlc-docs:", outside[:10] or "none")
