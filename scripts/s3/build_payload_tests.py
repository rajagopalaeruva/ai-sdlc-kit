"""One-time adaptation of the kit tests for ai-sdlc/scripts/tests/ (S3). The payload files are the source from now on."""
from pathlib import Path

H = Path(__file__).resolve().parent
T = H / "payload/ai-sdlc/scripts/tests"

p = T / "test_s1b.py"
t = p.read_text(encoding="utf-8")
t = t.replace('sys.path.insert(0, str(HERE.parent / "scripts"))', "sys.path.insert(0, str(HERE.parent))  # ai-sdlc/scripts")
t = t.replace('REAL = HERE.parent / "ai-sdlc"', "REAL = HERE.parents[1]  # ai-sdlc/\nREPO = HERE.parents[2]")
t = t.replace('''        code, out = run("agents", "--check")
        self.assertEqual(code, 0, out)
        self.assertEqual(len(list((REAL / "agents").glob("*.md"))), 9)''',
              '''        code, out = run("init", "--check", "--root", str(REPO))  # D7: installed copies equal their sources
        self.assertEqual(code, 0, out)
        self.assertEqual(len(list((REAL / "agents").glob("*.md"))), 9)''')
a, b = t.index("class Drift(KitCase):"), t.index("class Scopes(KitCase):")
drift = '''class Drift(KitCase):
    """init --check: an installed copy must equal what the sources generate (ADR-012 D7)."""
    def setUp(self):
        super().setUp()
        self.root = Path(self.tmp)
        self.assertEqual(run("--kit", str(self.kit), "init", "--root", str(self.root))[0], 0)
    def check(self):
        return run("--kit", str(self.kit), "init", "--check", "--root", str(self.root))
    def test_install_then_check(self):
        self.assertEqual(self.check()[0], 0)
        self.assertTrue((self.root / ".kiro/agents/ba-agent.json").is_file())
        self.assertTrue((self.root / ".claude/agents/ba-agent.md").is_file())
    def test_changed_definition_is_drift(self):
        self.edit("agents/ba-agent.md", '  - "write"', '  - "write"\\n  - "shell"')
        code, out = self.check()
        self.assertEqual(code, 1)
        self.assertIn("differs .kiro/agents/ba-agent.json", out)
        self.assertIn("differs .claude/agents/ba-agent.md", out)
    def test_edited_installed_file_is_drift(self):
        p = self.root / ".kiro/agents/ba-agent.json"
        p.write_text(p.read_text(encoding="utf-8").replace("ba-agent", "ba-agentX", 1), encoding="utf-8")
        self.assertIn("differs .kiro/agents/ba-agent.json", self.check()[1])
    def test_crlf_is_not_drift(self):
        p = self.root / ".claude/agents/ba-agent.md"
        p.write_bytes(p.read_bytes().replace(b"\\n", b"\\r\\n"))
        self.assertEqual(self.check()[0], 0)
    def test_missing_and_orphan(self):
        (self.root / ".kiro/agents/bug-agent.json").unlink()
        (self.root / ".kiro/agents/old.json").write_text("{}", encoding="utf-8")
        out = self.check()[1]
        self.assertIn("missing .kiro/agents/bug-agent.json", out)
        self.assertIn("orphan .kiro/agents/old.json", out)
    def test_skill_and_hook_copies_are_checked(self):
        (self.kit / "hooks/kiro").mkdir(parents=True)
        (self.kit / "hooks/kiro/h.json").write_text("{}", encoding="utf-8")
        self.assertIn("missing .kiro/hooks/h.json", self.check()[1])
        self.assertEqual(run("--kit", str(self.kit), "init", "--root", str(self.root))[0], 0)
        self.assertEqual(self.check()[0], 0)
        (self.root / ".kiro/hooks/h.json").write_text("{ }", encoding="utf-8")
        self.assertIn("differs .kiro/hooks/h.json", self.check()[1])
    def test_kiro_file_is_v3_and_checker_agents_are_delegates_of_the_orchestrator(self):
        import json
        doc = json.loads((self.root / ".kiro/agents/orchestrator-agent.json").read_text(encoding="utf-8"))
        self.assertIn("use_subagent", doc["tools"])
        self.assertIn("subagent/reviewer-agent", doc["tools"])
        self.assertNotIn("kiroUpgrade", doc)
        self.assertEqual(doc["permissions"]["rules"][-1], {"capability": "fs_read", "match": ["./**"], "effect": "allow"})
        rev = json.loads((self.root / ".kiro/agents/reviewer-agent.json").read_text(encoding="utf-8"))
        self.assertEqual([r["match"] for r in rev["permissions"]["rules"] if r["capability"] == "fs_write"][0], ["./sdlc-docs/state/workflows/**"])
    def test_claude_files_match_the_files_of_before_the_move(self):
        text = (self.root / ".claude/agents/reviewer-agent.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\\nname: reviewer-agent\\ndescription: "))
        self.assertIn("\\ntools: Read, Grep, Glob, Edit\\nmodel: inherit\\n---\\n", text)
'''
t = t[:a] + drift + t[b:]
t = t.replace('''        for s in skills:
            (r / ".claude/skills" / s).mkdir(parents=True)
            (r / ".claude/skills" / s / "SKILL.md").write_text("x", encoding="utf-8")
        (r / "pipeline/rules").mkdir(parents=True)
        for n in rules:
            (r / "pipeline/rules" / f"{n}.md").write_text("x", encoding="utf-8")''',
              '''        for s in skills:
            (r / "ai-sdlc/skills" / s).mkdir(parents=True)
            (r / "ai-sdlc/skills" / s / "SKILL.md").write_text("x", encoding="utf-8")
        (r / "sdlc-docs/knowledge/development").mkdir(parents=True)
        (r / "ai-sdlc/config").mkdir(parents=True, exist_ok=True)
        for n in rules:
            where = r / "ai-sdlc/config" if n == "security-baseline" else r / "sdlc-docs/knowledge/development"
            (where / f"{n}.md").write_text("x", encoding="utf-8")''')
p.write_text(t, encoding="utf-8", newline="\n")

p = T / "test_state.py"
t = p.read_text(encoding="utf-8")
t = t.replace('sys.path.insert(0, str(HERE.parent / "scripts"))', "sys.path.insert(0, str(HERE.parent))  # ai-sdlc/scripts")
t = t.replace('KIT = HERE.parent / "ai-sdlc"', "KIT = HERE.parents[1]  # ai-sdlc/")
p.write_text(t, encoding="utf-8", newline="\n")
print("ok")
