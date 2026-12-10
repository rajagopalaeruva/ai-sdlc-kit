"""S4f (framework bug 6): architect-agent feature outputs work with `kiro-cli --no-interactive`.
Adds `write_patterns` (paths with '*' for numbered folders and files) next to `write_files`, and lists the architect's feature outputs.
Run from ServiceForge/ on branch stage/S4f-architect-feature-writes. Not idempotent: run once on a clean tree."""
import pathlib


def patch(path, old, new):
    p = pathlib.Path(path)
    b = p.read_bytes().decode("utf-8")
    crlf = "\r\n" in b
    t = b.replace("\r\n", "\n")
    assert t.count(old) == 1, (path, old[:50], t.count(old))
    t = t.replace(old, new)
    p.write_bytes((t.replace("\n", "\r\n") if crlf else t).encode("utf-8"))


A = "ai-sdlc/scripts/aisdlc.py"
patch(A, '''            bad("write_files must be a list of project-relative file paths without wildcards")
''', '''            bad("write_files must be a list of project-relative file paths without wildcards")
        wp = a.get("write_patterns")
        if wp is not None and (not isinstance(wp, list) or any(
                not isinstance(x, str) or not re.fullmatch(r"[A-Za-z0-9_.-]+(/[A-Za-z0-9_.*-]+)*", x) or ".." in x.split("/") or "**" in x
                or "*" not in x or "*" in x.split("/")[0] for x in wp)):
            bad("write_patterns must be a list of project-relative paths, each with a '*' (but not in the first folder and not '**')")
''')
patch(A, '''    allowed = [p.strip("/") + "/**" for p in paths] + list(a.get("write_files") or [])
''', '''    allowed = [p.strip("/") + "/**" for p in paths] + list(a.get("write_files") or []) + list(a.get("write_patterns") or [])
''')
patch(A, "refused); writes outside the list are refused. In allowedPaths '*' also matches '/', so write_files are exact paths.",
      "refused); writes outside the list are refused. In allowedPaths '*' also matches '/', so write_files are exact paths and write_patterns\n        # (S4f, for numbered folders and files such as feature-*/plan.md) name the fixed part of the path.")

M = "ai-sdlc/agents/architect-agent.md"
patch(M, "version: 0.2.0\nkind: maker", "version: 0.3.0\nkind: maker")
patch(M, '''  - "sdlc-docs/knowledge/discovery/discovery-report.md"
contract:''', '''  - "sdlc-docs/knowledge/discovery/discovery-report.md"
  - "sdlc-docs/knowledge/architecture/decisions/_index.md"
write_patterns:
  - "sdlc-docs/knowledge/architecture/decisions/ADR-*.md"
  - "sdlc-docs/state/workflows/feature-*/planning/workflow-plan.md"
  - "sdlc-docs/state/workflows/feature-*/plan.md"
  - "sdlc-docs/state/workflows/feature-*/decisions.md"
contract:''')
print("patched")
