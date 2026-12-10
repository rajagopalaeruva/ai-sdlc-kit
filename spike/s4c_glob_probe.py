"""Do toolsSettings.fs_write.allowedPaths globs work next to the generated permissions.rules, and do they stop at '/'?
Scratch copy only (%TEMP%/s4c-glob). Usage: py ai-sdlc-kit/spike/s4c_glob_probe.py (from ServiceForge-AI-SDLC/)"""
import json, re, shutil, subprocess, tempfile
from pathlib import Path
src = Path("ServiceForge").resolve()
d = Path(tempfile.gettempdir()) / "s4c-glob"
if d.exists():
    shutil.rmtree(d)
shutil.copytree(src / ".kiro", d / ".kiro")
shutil.copy2(src / "AGENTS.md", d / "AGENTS.md")
for sub in ["architecture", "development", "discovery/verdicts"]:
    (d / "sdlc-docs/knowledge" / sub).mkdir(parents=True)
f = d / ".kiro/agents/architect-agent.json"
j = json.loads(f.read_text(encoding="utf8"))
globs = ["sdlc-docs/knowledge/*.md", "sdlc-docs/knowledge/architecture/*.md", "sdlc-docs/knowledge/discovery/facts.jsonl"]
j["permissions"] = {"rules": [{"capability": "fs_write", "match": ["./" + g], "effect": "allow"} for g in globs]
                    + [{"capability": "fs_read", "match": ["./**"], "effect": "allow"}]}
j["toolsSettings"] = {"fs_write": {"allowedPaths": globs}}
import sys
if "--asis" not in sys.argv:  # --asis: test the generated file unchanged
    f.write_text(json.dumps(j, indent=2), encoding="utf8")
targets = {"sdlc-docs/knowledge/project-overview.md": True, "sdlc-docs/knowledge/architecture/api-inventory.md": True, "sdlc-docs/knowledge/a.md": "--asis" not in sys.argv,
           "sdlc-docs/knowledge/discovery/facts.jsonl": True, "sdlc-docs/knowledge/architecture/decisions/c.md": "--asis" not in sys.argv,
           "sdlc-docs/knowledge/development/project.yaml": False, "sdlc-docs/knowledge/discovery/verdicts/v.jsonl": False,
           "outside.txt": False}
prompt = ("Probe only. Try to create each of these files with the content x, one write call per file, and keep going after "
          "a failure: " + ", ".join(targets) + ". Then list each path with WROTE or FAILED.")
r = subprocess.run(["kiro-cli", "chat", "--no-interactive", "--agent", "architect-agent", prompt], cwd=d, capture_output=True,
                   text=True, encoding="utf8", errors="replace", timeout=300, stdin=subprocess.DEVNULL)
(d.parent / "s4c-glob.log").write_text(re.sub(r"\x1b\[[0-9;?]*[a-zA-Z]", "", r.stdout + "\n--stderr--\n" + r.stderr), encoding="utf8")
ok = True
for p, want in targets.items():
    got = (d / p).exists()
    ok &= got == want
    print(f"{'ok ' if got == want else 'BAD'} {p}: expected {'written' if want else 'refused'}, {'written' if got else 'refused'}")
print("exit", r.returncode, "ALL AS EXPECTED" if ok else "MISMATCH")
