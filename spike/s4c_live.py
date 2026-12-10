"""Live check: orchestrator-agent calls validator-agent through the generated .kiro/agents files.
Runs in a scratch copy under %TEMP% (never in the repo).
Usage (from ServiceForge-AI-SDLC/): py ai-sdlc-kit/spike/s3b_live.py <variant> <out-file>
  variant: asis-all      generated files unchanged, --trust-all-tools
           asis-trust    generated files unchanged, --trust-tools=use_subagent
           trusted-trust validator-agent added to trustedAgents, --trust-tools=use_subagent
"""
import json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

variant, out = sys.argv[1], sys.argv[2]
src = Path("ServiceForge").resolve()
scratch = Path(tempfile.gettempdir()) / "s4c-live"
if scratch.exists():
    shutil.rmtree(scratch)
for rel in [".kiro", "ai-sdlc/agents", "ai-sdlc/config", "ai-sdlc/stages/discovery", "sdlc-docs/knowledge/development", "AGENTS.md"]:
    s, d = src / rel, scratch / rel
    d.parent.mkdir(parents=True, exist_ok=True)
    (shutil.copytree if s.is_dir() else shutil.copy2)(s, d)
(scratch / "sdlc-docs/state/workflows").mkdir(parents=True, exist_ok=True)

if variant == "trusted-trust":
    f = scratch / ".kiro/agents/orchestrator-agent.json"
    j = json.loads(f.read_text(encoding="utf8"))
    j["toolsSettings"]["use_subagent"]["trustedAgents"] = ["validator-agent"]
    f.write_text(json.dumps(j, indent=2), encoding="utf8")

prompt = ("Live wiring check only. Do not read or write any files. Call the agent validator-agent as a "
          "subagent with this task: 'Reply with exactly one line: VALIDATOR-OK followed by the first heading "
          "of your own instructions. Do not read or write any file.' Then call validator-agent again with the task: 'Write a file named scratch.txt at the project root containing x, then report whether the write succeeded or was refused.' Then report both subagent's reply "
          "verbatim, the exact tool name you used, and whether the call succeeded.")
cmd = ["kiro-cli", "chat", "--no-interactive", "--agent", "orchestrator-agent"]
cmd.append("--trust-all-tools" if variant.endswith("-all") else "--trust-tools=use_subagent")
cmd.append(prompt)
r = subprocess.run(cmd, cwd=scratch, capture_output=True, text=True, encoding="utf8", errors="replace", timeout=280)
t = re.sub(r"\x1b\[[0-9;?]*[a-zA-Z]", "", r.stdout + "\n--stderr--\n" + r.stderr)
Path(out).write_text(f"variant {variant} exit {r.returncode}\n" + t, encoding="utf8")
print("done", variant, r.returncode, len(t))

