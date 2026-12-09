import io
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import aisdlc  # noqa: E402
from aisdlc_lib.miniyaml import YamlError, loads  # noqa: E402

REAL = HERE.parent / "ai-sdlc"


def run(*argv):
    buf = io.StringIO()
    with redirect_stdout(buf):
        try:
            code = aisdlc.main(list(argv))
        except SystemExit as e:
            code = 2
            buf.write(str(e.code))
    return code, buf.getvalue()


class KitCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.kit = Path(self.tmp) / "ai-sdlc"
        shutil.copytree(REAL, self.kit)
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def edit(self, rel, old, new):
        p = self.kit / rel
        t = p.read_text(encoding="utf-8")
        self.assertIn(old, t)
        p.write_text(t.replace(old, new, 1), encoding="utf-8", newline="\n")

    def policy(self):
        return run("--kit", str(self.kit), "policy", "--validate")


class MiniYaml(unittest.TestCase):
    def test_subset(self):
        d = loads("a: 1\nb:\n  - x\n  - y: true\n    z: [1, 2]\nc: null # c\n")
        self.assertEqual(d, {"a": 1, "b": ["x", {"y": True, "z": [1, 2]}], "c": None})

    def test_rejects(self):
        for bad in ("a: 1\na: 2\n", "a: {b: 1}\n", "a: |\n", "\ta: 1\n", "a: [1, 2\n"):
            with self.assertRaises(YamlError, msg=bad):
                loads(bad)


class Shipped(KitCase):
    def test_policy_validates(self):
        self.assertEqual(self.policy()[0], 0)

    def test_agents_in_sync_and_nine(self):
        code, out = run("agents", "--check")
        self.assertEqual(code, 0, out)
        self.assertEqual(len(list((REAL / "agents").glob("*.md"))), 9)

    def test_every_workflow_present(self):
        self.assertEqual({f.stem for f in (REAL / "workflows").glob("*.yaml")},
                         {"feature", "bug", "migration", "discovery", "tech-debt"})


class PolicyFails(KitCase):
    def assert_fails(self, text):
        code, out = self.policy()
        self.assertEqual(code, 1, out)
        self.assertIn(text, out)

    def test_negative_retries(self):
        self.edit("config/policies.yaml", "max_retries: 2", "max_retries: -1")
        self.assert_fails("max_retries")

    def test_bad_on_limit(self):
        self.edit("config/policies.yaml", "on_limit: escalate", "on_limit: shrug")
        self.assert_fails("on_limit")

    def test_unknown_stage(self):
        self.edit("config/policies.yaml", "stage: build", "stage: nope")
        self.assert_fails("no stage 'nope'")

    def test_unknown_workflow(self):
        self.edit("config/policies.yaml", "workflow: feature\n    stage: build", "workflow: zzz\n    stage: build")
        self.assert_fails("unknown workflow 'zzz'")

    def test_malformed_yaml_exits_2(self):
        (self.kit / "config" / "policies.yaml").write_text("version: 1\nversion: 1\n", encoding="utf-8")
        code, out = self.policy()
        self.assertEqual(code, 2, out)

    def test_maker_equals_checker(self):
        self.edit("workflows/feature.yaml", "maker: ba-agent\n    checker: reviewer-agent",
                  "maker: reviewer-agent\n    checker: reviewer-agent")
        self.assert_fails("same agent")

    def test_unknown_agent(self):
        self.edit("workflows/feature.yaml", "maker: ba-agent", "maker: ghost-agent")
        self.assert_fails("unknown maker")

    def test_checker_must_be_checker_kind(self):
        self.edit("workflows/feature.yaml", "maker: ba-agent\n    checker: reviewer-agent",
                  "maker: ba-agent\n    checker: developer-agent")
        self.assert_fails("not a checker agent")

    def test_checker_without_resources(self):
        self.edit("agents/code-review-agent.md", '    - "code-review-skill"', "")
        self.edit("agents/code-review-agent.md", '    - "AGENTS.md"', "")
        self.edit("agents/code-review-agent.md", "  files:\n\n  skills:", "  files: []\n  skills: []")
        self.assert_fails("narrow resources")

    def test_agent_id_mismatch(self):
        self.edit("agents/ba-agent.md", "id: ba-agent", "id: other")
        self.assert_fails("does not match file name")


class Drift(KitCase):
    def check(self):
        return run("--kit", str(self.kit), "agents", "--check")

    def test_generate_then_check(self):
        self.assertEqual(run("--kit", str(self.kit), "agents", "--generate")[0], 0)
        self.assertEqual(self.check()[0], 0)

    def test_changed_definition_is_drift(self):
        self.edit("agents/ba-agent.md", '  - "write"', '  - "write"\n  - "shell"')
        code, out = self.check()
        self.assertEqual(code, 1)
        self.assertIn("differs ba-agent.json", out)

    def test_edited_generated_file_is_drift(self):
        p = self.kit / "generated/kiro/agents/ba-agent.json"
        p.write_text(p.read_text(encoding="utf-8").replace("ba-agent", "ba-agentX", 1), encoding="utf-8")
        self.assertIn("differs ba-agent.json", self.check()[1])

    def test_missing_and_orphan(self):
        (self.kit / "generated/kiro/agents/bug-agent.json").unlink()
        (self.kit / "generated/kiro/agents/old.json").write_text("{}", encoding="utf-8")
        out = self.check()[1]
        self.assertIn("missing bug-agent.json", out)
        self.assertIn("orphan old.json", out)


class Scopes(KitCase):
    def repo(self, skills=(), rules=()):
        r = Path(self.tmp) / "repo"
        for s in skills:
            (r / ".claude/skills" / s).mkdir(parents=True)
            (r / ".claude/skills" / s / "SKILL.md").write_text("x", encoding="utf-8")
        (r / "pipeline/rules").mkdir(parents=True)
        for n in rules:
            (r / "pipeline/rules" / f"{n}.md").write_text("x", encoding="utf-8")
        return r

    def test_unmarked_and_stale(self):
        marks = aisdlc.read_yaml(self.kit / "config/scope-marks.yaml")
        r = self.repo(skills=list(marks["skills"]) + ["new-skill"], rules=list(marks["rules"])[:-1])
        code, out = run("--kit", str(self.kit), "scopes", "--check", "--repo", str(r))
        self.assertEqual(code, 1)
        self.assertIn("'new-skill' has no scope mark", out)
        self.assertIn("but no such file", out)

    def test_invalid_scope(self):
        self.edit("config/scope-marks.yaml", "review-skill: framework", "review-skill: both")
        marks = aisdlc.read_yaml(self.kit / "config/scope-marks.yaml")
        r = self.repo(skills=list(marks["skills"]), rules=list(marks["rules"]))
        self.assertIn("invalid scope 'both'", run("--kit", str(self.kit), "scopes", "--check", "--repo", str(r))[1])


if __name__ == "__main__":
    unittest.main()
