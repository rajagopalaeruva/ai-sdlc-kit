"""S1c: guard fix after the S1a re-review (problems A and B). Owner-run; touches protected files.

  A  resolver.py holds DEFAULT_PROTECTED but no protected pattern covers it -> add one.
  B  an invalid regex (or non-string) in the config 'protected' list crashed guard_shell at import
     -> ignore invalid entries, keep the built-in list (fail closed).

Run from ServiceForge-AI-SDLC/:
  py ai-sdlc-kit/scripts/s1c_guard_fix.py          dry run: applies to a temp copy, runs the tests there
  py ai-sdlc-kit/scripts/s1c_guard_fix.py --apply  clean tree on main, baseline, tag pre-S1c, branch stage/S1c,
                                                   edits, tests, baseline. Does not commit.
Abandon after --apply (run in ServiceForge/): git restore --staged --worktree . ; git clean -f -- scripts/tests/test_resolver_guard.py ;
  git switch main ; git branch -D stage/S1c ; git tag -d pre-S1c
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPO = ROOT / "ServiceForge"
BASELINE = ROOT / "ai-sdlc-kit" / "scripts" / "baseline.py"
LOG = ROOT / "ai-sdlc-kit" / "baseline" / "s1c-apply.log"
RES = "scripts/pipeline_tools/resolver.py"
NEW_TEST = "scripts/tests/test_resolver_guard.py"

ANCHOR = "editing it is a protected change\n"
ADD_A = ('    r"(^|/)scripts/pipeline_tools/resolver\\.py$",  # holds DEFAULT_PROTECTED: editing it can shrink the guard\n')
OLD_B = '        extra = [p for p in load(root)["protected"] if p not in DEFAULT_PROTECTED]\n'
NEW_B = ('        extra = [p for p in load(root)["protected"] if p not in DEFAULT_PROTECTED and _is_regex(p)]\n')
HELPER = '''def _is_regex(p: Any) -> bool:
    """A config entry is used only if it is a non-empty string that compiles; others are ignored."""
    import re
    if not isinstance(p, str) or not p:
        return False
    try:
        re.compile(p, re.I)
    except re.error:
        return False
    return True
'''
TEST = '''"""S1c tests: the resolver file is protected; bad config patterns are ignored (stage S1c)."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline_tools import guard_shell, resolver  # noqa: E402


class GuardFixTests(unittest.TestCase):
    def test_resolver_file_is_protected(self):
        self.assertTrue(guard_shell.is_protected("scripts/pipeline_tools/resolver.py"))
        self.assertTrue(guard_shell.is_protected("ServiceForge/scripts/pipeline_tools/resolver.py"))
        self.assertFalse(guard_shell.is_protected("scripts/pipeline_tools/status.py"))

    def _root_with(self, protected):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        cfg = Path(d.name) / "pipeline" / "config"
        cfg.mkdir(parents=True)
        (cfg / "paths.json").write_text(json.dumps({"layout": "legacy", "protected": protected}), encoding="utf-8")
        return Path(d.name)

    def test_invalid_regex_and_non_strings_are_ignored(self):
        root = self._root_with(["(unclosed", 5, None, "", "^ok/"])
        self.assertEqual(resolver.protected_patterns(root), resolver.DEFAULT_PROTECTED + ["^ok/"])

    def test_defaults_survive_all_bad_entries(self):
        root = self._root_with(["[", "*bad"])
        self.assertEqual(resolver.protected_patterns(root), resolver.DEFAULT_PROTECTED)

    def test_every_returned_pattern_compiles(self):
        import re
        for p in resolver.protected_patterns(self._root_with(["(x", "^fine$"])):
            re.compile(p, re.I)


if __name__ == "__main__":
    unittest.main()
'''


def run(cmd, cwd, check=True):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and p.returncode:
        raise SystemExit("failed: %s\n%s%s" % (" ".join(cmd), p.stdout[-1500:], p.stderr[-1500:]))
    return p


def edit(repo):
    f = repo / RES
    raw = f.read_bytes().decode("utf-8")
    eol = "\r\n" if "\r\n" in raw else "\n"
    t = raw.replace("\r\n", "\n")
    for needle in (ANCHOR, OLD_B, "def protected_patterns("):
        if t.count(needle) != 1:
            raise SystemExit("S1c cannot run: expected one match in resolver.py for %r, found %d" % (needle[:50], t.count(needle)))
    if "_is_regex" in t or "resolver\\.py$" in t:
        raise SystemExit("S1c already applied")
    # insert the new default pattern as a new line after the line that ends with ANCHOR
    i = t.index(ANCHOR) + len(ANCHOR)
    t = t[:i] + ADD_A + t[i:]
    t = t.replace(OLD_B, NEW_B, 1)
    t = t.replace("def protected_patterns(", HELPER + "def protected_patterns(", 1)
    f.write_bytes(t.replace("\n", eol).encode("utf-8"))
    (repo / NEW_TEST).write_text(TEST, encoding="utf-8", newline="\n")


def checks(repo):
    out = []
    u = run([sys.executable, "-m", "unittest", "discover", "-s", "scripts/tests"], repo, check=False)
    tail = (u.stderr.strip().splitlines() or ["?"])[-1]
    out.append("unittest: %s (%s)" % (tail, "ok" if u.returncode == 0 else "FAIL"))
    g = run([sys.executable, "scripts/pipeline.py", "guard-selftest"], repo, check=False)
    out.append("guard-selftest: exit %d" % g.returncode)
    p = run([sys.executable, "scripts/pipeline.py", "paths", "--check"], repo, check=False)
    out.append("paths --check: exit %d" % p.returncode)
    return out, u.returncode == 0 and g.returncode == 0 and p.returncode == 0


def baseline():
    p = run([sys.executable, str(BASELINE), "ServiceForge", "--fast"], ROOT, check=False)
    ok = "MATCHES BASELINE: yes" in p.stdout
    return "baseline: %s" % ("matches" if ok else "DOES NOT MATCH"), ok


def main():
    apply_ = "--apply" in sys.argv
    if not apply_:
        tmp = Path(tempfile.mkdtemp(prefix="s1c-"))
        files = run(["git", "ls-files"], REPO).stdout.splitlines()
        for rel in files:
            if (REPO / rel).is_file():
                (tmp / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(REPO / rel, tmp / rel)
        edit(tmp)
        out, ok = checks(tmp)
        print("DRY RUN on a copy (%s)\n%s\n%s" % (tmp, "\n".join(out), "OK" if ok else "FAILED"))
        shutil.rmtree(tmp, ignore_errors=True)
        return 0 if ok else 1
    if run(["git", "status", "--porcelain"], REPO).stdout.strip():
        raise SystemExit("working tree is not clean")
    if run(["git", "branch", "--show-current"], REPO).stdout.strip() != "main":
        raise SystemExit("not on main")
    for ref in ("refs/tags/pre-S1c", "refs/heads/stage/S1c"):
        if run(["git", "show-ref", "--verify", "--quiet", ref], REPO, check=False).returncode == 0:
            raise SystemExit("%s already exists (an earlier attempt); see the abandon commands in the script header" % ref)
    line, ok = baseline()
    if not ok:
        raise SystemExit("baseline before: " + line)
    run(["git", "tag", "pre-S1c"], REPO)
    log = ["before: " + line]
    if run(["git", "switch", "-c", "stage/S1c"], REPO, check=False).returncode:
        run(["git", "tag", "-d", "pre-S1c"], REPO)
        raise SystemExit("could not create stage/S1c")
    try:
        edit(REPO)
        run(["git", "add", RES, NEW_TEST], REPO)
        out, ok1 = checks(REPO)
        line2, ok2 = baseline()
        log += out + ["after: " + line2]
        ok = ok1 and ok2
    except BaseException as e:
        log.append("ERROR: %r" % (e,))
        ok = False
        raise
    finally:
        log.append("RESULT: " + ("OK, staged on stage/S1c, not committed" if ok else "FAILED, see the abandon commands in the script header"))
        LOG.write_text("\n".join(log) + "\n", encoding="utf-8")
        print("\n".join(log))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
