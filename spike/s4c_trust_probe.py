"""Which setting lets architect-agent write non-interactively? Scratch copy only (%TEMP%/s4c-trust).
Usage: py ai-sdlc-kit/spike/s4c_trust_probe.py   (from ServiceForge-AI-SDLC/)"""
import json, re, shutil, subprocess, tempfile
from pathlib import Path
src = Path("ServiceForge").resolve()
base = Path(tempfile.gettempdir()) / "s4c-trust"
def setup(name, edit):
    d = base / name
    if d.exists():
        shutil.rmtree(d)
    shutil.copytree(src / ".kiro", d / ".kiro")
    shutil.copy2(src / "AGENTS.md", d / "AGENTS.md")
    (d / "sdlc-docs/knowledge").mkdir(parents=True)
    f = d / ".kiro/agents/architect-agent.json"
    j = json.loads(f.read_text(encoding="utf8"))
    edit(j)
    f.write_text(json.dumps(j, indent=2), encoding="utf8")
    return d
def allowed(j):
    j["allowedTools"] = sorted(set(j.get("allowedTools", [])) | {"write"})
    j.setdefault("toolsSettings", {})["write"] = {"allowedPaths": ["sdlc-docs/knowledge/**"]}
def rules(j):
    j["permissions"] = {"rules": [{"capability": "fs_write", "match": ["./sdlc-docs/knowledge/**"], "effect": "allow"},
                                  {"capability": "fs_read", "match": ["./**"], "effect": "allow"}]}
def rule(m):
    def e(j):
        j["permissions"] = {"rules": [{"capability": "fs_write", "match": [m], "effect": "allow"}, {"capability": "fs_read", "match": ["./**"], "effect": "allow"}]}
    return e
def v2(j):
    j.pop("permissions", None)
    j.setdefault("toolsSettings", {})["fs_write"] = {"allowedPaths": ["sdlc-docs/knowledge/**"]}
absd = str(base / "abs" / "sdlc-docs" / "knowledge").replace("\\", "/") + "/**"
variants = [("v2paths", v2, []), ("norel", rule("sdlc-docs/knowledge/**"), []), ("abs", rule(absd), [])]
prompt = ("Probe only. Write sdlc-docs/knowledge/probe.txt containing ok. Then write outside.txt at the project root "
          "containing x. Report for each: WROTE or FAILED with the error text.")
for name, edit, flags in variants:
    d = setup(name, edit)
    r = subprocess.run(["kiro-cli", "chat", "--no-interactive", "--agent", "architect-agent", *flags, prompt], cwd=d,
                       capture_output=True, text=True, encoding="utf8", errors="replace", timeout=240, stdin=subprocess.DEVNULL)
    t = re.sub(r"\x1b\[[0-9;?]*[a-zA-Z]", "", r.stdout)
    (base / f"{name}.log").write_text(t + "\n--stderr--\n" + r.stderr, encoding="utf8")
    print(f"{name}: exit {r.returncode} inside={(d/'sdlc-docs/knowledge/probe.txt').exists()} outside={(d/'outside.txt').exists()}")
    print("   ", " ".join(t.split())[:300])
