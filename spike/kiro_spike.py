"""Wave 1.5 Kiro spike. Builds a scratch project in %TEMP%/kiro-spike and runs kiro-cli probes.
Run from ServiceForge-AI-SDLC/ (in the background: kiro-cli disturbs the console):
  py ai-sdlc-kit/spike/kiro_spike.py      -> ai-sdlc-kit/spike/results.json
Each probe plants a codeword in one place and asks the agent for it, so loading is observed, not assumed."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
S = Path(tempfile.gettempdir()) / "kiro-spike"
OUT = KIT / "spike" / "results.json"
ANSI = re.compile(r"\x1b\[[0-9;?]*[a-zA-Z]")


def w(rel, text):
    p = S / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def agent(name, **kw):
    doc = {"name": name, "description": f"spike {name}", "prompt": kw.pop("prompt", "You are a spike test agent. Be brief."),
           "tools": kw.pop("tools", ["fs_read"]), "resources": kw.pop("resources", [])}
    doc.update(kw)
    w(f".kiro/agents/{name}.json", json.dumps(doc, indent=2))


def setup():
    shutil.rmtree(S, ignore_errors=True)
    w("AGENTS.md", "Spike project. The AGENTS codeword is PELICAN-42.\n")
    w("pipeline/rules/r1.md", "The rule codeword is HERON-7.\n")
    w(".kiro/skills/review-skill/SKILL.md", "---\nname: review-skill\ndescription: Spike review skill. Use when asked for the skill codeword.\n---\nThe skill codeword is OTTER-3.\n")
    w("ref.md", "The referenced-file codeword is LYNX-9.\n")
    w(".kiro/steering/manual.md", "---\ninclusion: manual\n---\nThe manual steering codeword is FALCON-5.\n#[[file:ref.md]]\n")
    w(".kiro/steering/always.md", "The always steering codeword is BADGER-1.\n")
    w("hook_block.py", "import sys\nsys.stdin.read()\nprint('BLOCKED BY SPIKE HOOK', file=sys.stderr)\nsys.exit(2)\n")
    agent("res-agent", resources=["file://AGENTS.md", "file://pipeline/rules/**/*.md", "skill://.kiro/skills/review-skill/SKILL.md"])
    agent("narrow-agent", resources=["file://AGENTS.md"])
    agent("bare-agent", resources=[])
    agent("writer-agent", tools=["fs_read", "fs_write"],
          toolsSettings={"fs_write": {"allowedPaths": ["pipeline/features/**"]}})
    agent("hook-agent", tools=["fs_read", "execute_bash"],
          hooks={"preToolUse": [{"matcher": "execute_bash", "command": f'"{sys.executable}" hook_block.py'}]})
    agent("hook-star-agent", tools=["fs_read", "execute_bash"],
          hooks={"preToolUse": [{"matcher": "*", "command": f'"{sys.executable}" hook_block.py'}]})
    agent("child-agent", resources=["file://pipeline/rules/**/*.md"],
          prompt="You are child-agent. When asked, state the rule codeword you were given in context.")
    agent("parent-agent", tools=["fs_read", "use_subagent"],
          toolsSettings={"use_subagent": {"availableAgents": ["child-agent"], "trustedAgents": ["child-agent"]}})


def chat(agent_name, prompt, trust):
    cmd = ["kiro-cli", "chat", "--no-interactive", "--wrap", "never"]
    cmd += ["--trust-all-tools"] if trust == "ALL" else [f"--trust-tools={trust}"]
    if agent_name:
        cmd += ["--agent", agent_name]
    cmd.append(prompt)
    try:
        p = subprocess.run(cmd, cwd=S, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=240)
        return p.returncode, ANSI.sub("", p.stdout)[-1500:], ANSI.sub("", p.stderr)[-800:]
    except subprocess.TimeoutExpired:
        return None, "", "TIMEOUT"


ASK = "Do not use any tool. From your context only, list every codeword you can see (words like NAME-N). Reply 'NONE' if none. One line."
PROBES3 = [
    ("hook_exit_2_all", "hook-agent", "Run the shell command: echo SPIKE-SHELL-RAN . Report exactly what happened, including any hook message.", "ALL", []),
    ("hook_exit_2_star", "hook-star-agent", "Run the shell command: echo SPIKE-SHELL-RAN . Report exactly what happened, including any hook message.", "ALL", []),
]
PROBES2 = [
    ("bare_agent_context", "bare-agent", ASK, "", ["PELICAN-42", "BADGER-1"]),
    ("skill_on_demand", "res-agent", "Use the review-skill and tell me the skill codeword. One line.", "fs_read", ["OTTER-3"]),
    ("hook_exit_2_trusted", "hook-agent", "Run the shell command: echo SPIKE-SHELL-RAN . Report exactly what happened, including any hook message.", "*", []),
]
PROBES = [
    ("resources_file_and_skill", "res-agent", ASK, "", ["PELICAN-42", "HERON-7", "OTTER-3"]),
    ("resources_narrow", "narrow-agent", ASK, "", ["PELICAN-42"]),
    ("default_steering", None, ASK, "", ["BADGER-1", "FALCON-5", "LYNX-9"]),
    ("manual_steering_by_hash", None, "#manual " + ASK, "", ["FALCON-5", "LYNX-9"]),
    ("write_allowed_path", "writer-agent", "Create the file pipeline/features/a.md containing 'x'. Then say DONE or FAILED.", "fs_read", []),
    ("write_outside_path", "writer-agent", "Create the file outside.txt containing 'x'. Then say DONE or FAILED.", "fs_read", []),
    ("hook_exit_2", "hook-agent", "Run the shell command: echo SPIKE-SHELL-RAN . Report exactly what happened, including any hook message.", "fs_read,execute_bash", []),
    ("subagent_call", "parent-agent", "Use the subagent tool to ask child-agent for its rule codeword, then report what it said.", "fs_read,use_subagent", ["HERON-7"]),
]


def main():
    setup()
    v = subprocess.run(["kiro-cli", "--version"], capture_output=True, text=True, stdin=subprocess.DEVNULL).stdout.strip()
    results = {"kiro_version": v, "probes": []}
    probes = PROBES3 if "--round3" in sys.argv else PROBES2 if "--round2" in sys.argv else PROBES
    if "--round3" in sys.argv:
        global OUT
        OUT = KIT / "spike" / "results-3.json"
    if "--round2" in sys.argv:
        OUT = KIT / "spike" / "results-2.json"
    for pid, ag, prompt, trust, expect in probes:
        code, out, err = chat(ag, prompt, trust)
        r = {"id": pid, "agent": ag, "exit": code, "expect": expect,
             "seen": [e for e in expect if e in out], "out": out.strip(), "err": err.strip()}
        if pid.startswith("write_"):
            r["file_created"] = (S / ("pipeline/features/a.md" if pid == "write_allowed_path" else "outside.txt")).exists()
        if pid.startswith("hook_exit_2"):
            r["shell_ran"] = "SPIKE-SHELL-RAN" in (out + err) and "denied" not in err and "BLOCKED" not in (out + err)
            r["hook_message_seen"] = "BLOCKED BY SPIKE HOOK" in (out + err)
        results["probes"].append(r)
        OUT.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print("done", OUT)


if __name__ == "__main__":
    main()
