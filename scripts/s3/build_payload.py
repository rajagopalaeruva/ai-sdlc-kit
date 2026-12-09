"""One-time build of payload/ai-sdlc/scripts/aisdlc.py from the kit's aisdlc.py (S3). Kept for the record; the payload file is the source from now on."""
from pathlib import Path

H = Path(__file__).resolve().parent
p = H / "payload/ai-sdlc/scripts/aisdlc.py"
t = (H.parent / "aisdlc.py").read_text(encoding="utf-8")
blk = (H / "init_block.txt").read_text(encoding="utf-8")
a, b = t.index("def kiro_agent"), t.index("def load_workflows")
t = t[:a] + blk + "\n\n" + t[b:]
t = t.replace('KIRO_TOOL = {"read": "fs_read", "search": "fs_read", "write": "fs_write", "edit": "fs_write",\n'
              '             "shell": "execute_bash", "delegate": "use_subagent"}\n', "")
t = t.replace('KIT = Path(__file__).resolve().parents[1] / "ai-sdlc"',
              'KIT = Path(__file__).resolve().parents[1]  # ai-sdlc/\nROOT = Path(__file__).resolve().parents[2]  # repository root')
doc_end = t.index('"""', 3) + 3
doc = '''"""AI SDLC framework tools. Run from the repository root.

  python ai-sdlc/scripts/aisdlc.py init [--check] [--root DIR]    install ai-sdlc/ into .kiro/, .claude/, .githooks/; --check = drift test
  python ai-sdlc/scripts/aisdlc.py policy --validate
  python ai-sdlc/scripts/aisdlc.py scopes --check [--repo DIR]
  python ai-sdlc/scripts/aisdlc.py workflows --check | --record
  python ai-sdlc/scripts/aisdlc.py state <command> [id] --root DIR   (ADR-015; commands in the ADR, D-6)

Optional --kit DIR points at another ai-sdlc folder (used by the tests).
Exit codes: 0 ok, 1 findings, 2 usage or unreadable input.
"""'''
t = doc + t[doc_end:]
old = ('repo.glob(".claude/skills/*/SKILL.md")},\n'
       '             "rules": {p.stem for p in repo.glob("pipeline/rules/*.md")}}')
new = ('repo.glob("ai-sdlc/skills/*/SKILL.md")},\n'
       '             "rules": {p.stem for p in [*repo.glob("sdlc-docs/knowledge/development/*.md"),\n'
       '                                        *repo.glob("ai-sdlc/config/security-baseline.md")]}}')
assert old in t
t = t.replace(old, new)
t = t.replace('s.add_argument("--repo", default="ServiceForge")', 's.add_argument("--repo", default=str(ROOT))')
i, j = t.index('    a = sub.add_parser("agents")'), t.index('    p = sub.add_parser("policy")')
t = t[:i] + ('    a = sub.add_parser("init")\n    a.add_argument("--check", action="store_true")\n'
             '    a.add_argument("--root", default=str(ROOT))\n') + t[j:]
t = t.replace('{"agents": cmd_agents,', '{"init": cmd_init,')
p.write_text(t, encoding="utf-8", newline="\n")
print("written", len(t))
