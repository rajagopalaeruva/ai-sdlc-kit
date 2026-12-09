"""Exact-text edits that stage S2 makes to existing ServiceForge files (ADR-012, ADR-015). Data only.
Each entry: relative path (after the moves) -> list of (old, new, expected_count). Texts use "\\n"; the S2 script
converts them to the file's own line ending. A mismatch aborts the script before anything is written.
Files that the S2 script rewrites by code (indexes, memory data, state files) are not listed here.
"""
WF = "sdlc-docs/state/workflows"

EDITS = {
    # --- resolver: flip the layout, keep framework ADRs searchable until S3, protect state.json (ADR-012 S2, ADR-015 D-6)
    "pipeline/config/paths.json": [
        ('  "layout": "legacy",\n',
         '  "layout": "v2",\n'
         '  "extra_adr_dirs": ["pipeline/decisions/adr"],\n'
         '  "_extra_adr_dirs_note": "Framework ADRs stay in pipeline/decisions/adr until S3 (ADR-012); guards and gates search it as well. Remove this key in S3.",\n', 1),
    ],
    "scripts/pipeline_tools/resolver.py": [
        ('    return {"layout": layout, "paths": layouts[layout], "protected": data.get("protected") or DEFAULT_PROTECTED}\n',
         '    extra = [p for p in (data.get("extra_adr_dirs") or []) if isinstance(p, str) and p]\n'
         '    return {"layout": layout, "paths": layouts[layout], "protected": data.get("protected") or DEFAULT_PROTECTED,\n'
         '            "extra_adr_dirs": extra}\n', 1),
        ('    p = load(root)["paths"]\n    return list(dict.fromkeys([p["product_adr_dir"], p["framework_adr_dir"]]))\n',
         '    cfg = load(root)\n    p = cfg["paths"]\n'
         '    return list(dict.fromkeys([p["product_adr_dir"], p["framework_adr_dir"], *cfg["extra_adr_dirs"]]))\n', 1),
        (r'''    r"(^|/)scripts/pipeline_tools/resolver\.py$",  # holds DEFAULT_PROTECTED: editing it can shrink the guard
''',
         r'''    r"(^|/)scripts/pipeline_tools/resolver\.py$",  # holds DEFAULT_PROTECTED: editing it can shrink the guard
    r"(^|/)sdlc-docs/state/workflows/[^/]+/state\.json$",  # ADR-015: only the state command writes it
''', 1),
    ],
    # --- status shows the slug from state.json (ADR-015 task 3)
    "scripts/pipeline_tools/status.py": [
        ("import re\nfrom pathlib import Path\n", "import json\nimport re\nfrom pathlib import Path\n", 1),
        ("def build_status(feature: int, root: Path | None = None) -> tuple[dict[str, Any], int]:\n",
         "def _state_slug(spec: Path) -> str | None:\n"
         '    """Slug from the workflow folder\'s state.json (ADR-015); None when there is no readable one."""\n'
         "    try:\n"
         '        return json.loads((spec.parent / "state.json").read_text(encoding="utf-8")).get("slug") or None\n'
         "    except (OSError, ValueError, AttributeError):\n"
         "        return None\n\n\n"
         "def build_status(feature: int, root: Path | None = None) -> tuple[dict[str, Any], int]:\n", 1),
        ('    slug = re.sub(rf"^feature-{feature}-", "", spec.stem)\n',
         '    slug = _state_slug(spec) or re.sub(rf"^feature-{feature}-", "", spec.stem)\n', 1),
    ],
    # --- S1 tests that assumed the legacy layout on the real repo
    "scripts/tests/test_resolver.py": [
        ('                if f.name.startswith("ADR-") or f.name == "_index.md":\n',
         '                if f.name.startswith("ADR-") or (f.name == "_index.md" and rel == resolver.adr_dirs(REAL)[0]):\n', 1),
        ("    def test_cli_on_real_repo_exits_zero(self):\n",
         "    def test_cli_on_real_repo_exits_zero(self):\n"
         '        if resolver.layout(REAL) == "v2":\n'
         '            self.skipTest("framework files name old roots until S3 moves them (ADR-012 D4)")\n', 1),
    ],
    # --- guard-selftest: state.json is protected (ADR-015 D-6)
    "scripts/pipeline_tools/guard_selftest.py": [
        ('        code, out, err = _call("guard-protected", _file("README.md"))\n'
         '        add("guard-protected allows README.md (no output)", code == 0 and not out, f"exit {code}")\n',
         '        code, out, err = _call("guard-protected", _file("README.md"))\n'
         '        add("guard-protected allows README.md (no output)", code == 0 and not out, f"exit {code}")\n'
         '        code, out, err = _call("guard-protected", _file("sdlc-docs/state/workflows/feature-001/state.json"))\n'
         '        add("guard-protected asks for a workflow state.json (ask JSON)", code == 0 and \'"permissionDecision":"ask"\' in out, f"exit {code}")\n', 1),
    ],
    "scripts/tests/test_guard_selftest.py": [
        ('        self.assertEqual(len(r["checks"]), 9)\n', '        self.assertEqual(len(r["checks"]), 10)\n', 1),
    ],
    # --- bug-analysis skill: next free number under both layouts
    ".claude/skills/bug-analysis-skill/scripts/next_id.py": [
        ('''KINDS = {
    "bug": ("pipeline/bugs", r"^bug-(\\d+)-", "BUG-{n}", "pipeline/bugs/bug-{n}-<slug>.md"),
    "adr": ("pipeline/decisions/adr", r"^ADR-(\\d+)-", "ADR-{n}", "pipeline/decisions/adr/ADR-{n}-<slug>.md"),
}
''',
         '''# (folders to scan, pattern for a file or folder name, label, path of the next record). Both the legacy and the
# v2 layout are scanned, so numbers are never reused (ADR-012, ADR-015). The ADR path shown is the product folder;
# framework ADRs (feature: all) stay in pipeline/decisions/adr until S3.
KINDS = {
    "bug": (("pipeline/bugs", "sdlc-docs/state/workflows"), r"^bug-(\\d+)(?:-|\\.md$|$)", "BUG-{n}",
            "sdlc-docs/state/workflows/bug-{n}/bug.md"),
    "adr": (("pipeline/decisions/adr", "sdlc-docs/knowledge/architecture/decisions"), r"^ADR-(\\d+)-", "ADR-{n}",
            "sdlc-docs/knowledge/architecture/decisions/ADR-{n}-<slug>.md"),
}
''', 1),
        ('''    folder, pattern, label, path = KINDS[args[0]]
    nums = [int(m.group(1)) for f in (root / folder).glob("*.md")
            if (m := re.match(pattern, f.name))]
''',
         '''    folders, pattern, label, path = KINDS[args[0]]
    nums = [int(m.group(1)) for folder in folders if (root / folder).is_dir() for f in (root / folder).iterdir()
            if (m := re.match(pattern, f.name)) and (f.is_dir() or f.suffix == ".md")]
''', 1),
    ],
    # --- memory extractor: bug records may be flat files (before S2) or bug-NNN/bug.md folders (ADR-015)
    "tools/memory_pipeline/src/extract.mjs": [
        ('''  const files = fs.readdirSync(dirFull).filter(f => BUG_FILE.test(f)).sort();
  for (const file of files) {
    const rel = `${src.dir}/${file}`;
    const text = read(ctx.repoRoot, rel);
    const num = BUG_FILE.exec(file)[1];
''',
         '''  // A record is a flat file `bug-NNN-slug.md` or a workflow folder `bug-NNN/bug.md` (ADR-015); the number comes from the name.
  const entries = fs.readdirSync(dirFull, { withFileTypes: true }).map(e =>
    e.isDirectory() && BUG_DIRNAME.test(e.name) && fs.existsSync(path.join(dirFull, e.name, "bug.md"))
      ? { rel: `${src.dir}/${e.name}/bug.md`, num: BUG_DIRNAME.exec(e.name)[1] }
      : e.isFile() && BUG_FILE.test(e.name) ? { rel: `${src.dir}/${e.name}`, num: BUG_FILE.exec(e.name)[1] } : null)
    .filter(Boolean).sort((a, b) => (a.rel < b.rel ? -1 : a.rel > b.rel ? 1 : 0));
  for (const e of fs.readdirSync(dirFull, { withFileTypes: true })) {
    if (e.isDirectory() && BUG_DIRNAME.test(e.name) && !fs.existsSync(path.join(dirFull, e.name, "bug.md"))) {
      skipped.push({ source: `${src.dir}/${e.name}`, reason: "no bug.md in the workflow folder" });
    }
  }
  for (const { rel, num } of entries) {
    const text = read(ctx.repoRoot, rel);
''', 1),
        ("const BUG_FILE = /^bug-(\\d+)-.*\\.md$/;\n", "const BUG_FILE = /^bug-(\\d+)-.*\\.md$/;\nconst BUG_DIRNAME = /^bug-(\\d+)$/;\n", 1),
    ],
    # --- memory tests that named the legacy record paths
    "tools/memory_pipeline/test/bugs.test.mjs": [
        ("const bugOnly = (entry = bugEntry) =>", "const bugOnly = (entry = { ...bugEntry, dir: BUG_DIR }) =>", 1),
        ('const BUG_DIR = "pipeline/bugs";\n',
         '// Layout of the temporary repos below: flat files, as before S2. The real repo uses bug-NNN/bug.md folders.\n'
         'const BUG_DIR = "pipeline/bugs";\n', 1),
        ("/** A temporary repo holding a copy of pipeline/bugs (template included), at the same relative path. */\n"
         "function bugRepo() {\n"
         '  const root = tmpDir("memtest-bugrepo-");\n'
         "  fs.mkdirSync(path.join(root, BUG_DIR), { recursive: true });\n"
         "  for (const f of fs.readdirSync(path.join(REPO_ROOT, BUG_DIR))) fs.copyFileSync(path.join(REPO_ROOT, BUG_DIR, f), path.join(root, BUG_DIR, f));\n"
         "  return root;\n"
         "}\n",
         "/** A temporary repo with the real bug records written as flat files in BUG_DIR (template added when it exists). */\n"
         "function bugRepo() {\n"
         '  const root = tmpDir("memtest-bugrepo-");\n'
         "  fs.mkdirSync(path.join(root, BUG_DIR), { recursive: true });\n"
         '  const flat = { "bug-001": "bug-001-booking-overlap.md", "bug-002": "bug-002-job-time-range-validation.md",\n'
         '    "bug-003": "bug-003-validation-error-contract.md", "bug-004": "bug-004-non-scheduled-jobs-block-calendar.md" };\n'
         '  for (const [d, name] of Object.entries(flat)) fs.copyFileSync(path.join(REPO_ROOT, bugEntry.dir, d, "bug.md"), path.join(root, BUG_DIR, name));\n'
         '  const tpl = path.join(REPO_ROOT, "pipeline/bugs/_template.md");\n'
         "  if (fs.existsSync(tpl)) fs.copyFileSync(tpl, path.join(root, BUG_DIR, \"_template.md\"));\n"
         "  return root;\n"
         "}\n", 1),
        ("    assert.equal(bugEntry.dir, BUG_DIR);\n", '    assert.equal(bugEntry.dir, "sdlc-docs/state/workflows");\n', 1),
        ('      "pipeline/bugs/bug-001-booking-overlap.md#expected-and-actual-behavior",\n'
         '      "pipeline/bugs/bug-002-job-time-range-validation.md#1-summary",\n'
         '      "pipeline/bugs/bug-003-validation-error-contract.md#1-summary",\n'
         '      "pipeline/bugs/bug-004-non-scheduled-jobs-block-calendar.md#1-summary"]);\n',
         '      "sdlc-docs/state/workflows/bug-001/bug.md#expected-and-actual-behavior",\n'
         '      "sdlc-docs/state/workflows/bug-002/bug.md#1-summary",\n'
         '      "sdlc-docs/state/workflows/bug-003/bug.md#1-summary",\n'
         '      "sdlc-docs/state/workflows/bug-004/bug.md#1-summary"]);\n', 1),
        ('bugOnly({ ...bugEntry, defaultDate: "2026-11-13" })', 'bugOnly({ ...bugEntry, dir: BUG_DIR, defaultDate: "2026-11-13" })', 1),
    ],
    "tools/memory_pipeline/test/extract.test.mjs": [
        ('    const watched = [...files, ...listed("pipeline/decisions/adr"), ...listed("pipeline/bugs")];\n',
         '    const indexDirs = [...new Set(config.sources.filter(s => s.kind === "adr-index").map(s => path.posix.dirname(s.path)))];\n'
         '    const bugFiles = config.sources.filter(s => s.kind === "bug-dir").flatMap(s => fs.readdirSync(path.join(REPO_ROOT, s.dir), { withFileTypes: true })\n'
         '      .filter(e => e.isDirectory() && /^bug-\\d+$/.test(e.name)).map(e => path.join(REPO_ROOT, s.dir, e.name, "bug.md")));\n'
         '    const watched = [...files, ...indexDirs.flatMap(d => listed(d)), ...bugFiles];\n', 1),
        ('  const rel = "pipeline/decisions/feature-1-decisions.md";\n',
         '  const rel = config.sources.find(s => s.kind === "decision-log" && s.feature === 1).path;\n', 3),
        ('  const rule = "pipeline/rules/booking-conflicts.md";\n',
         '  const rule = config.sources.find(s => s.kind === "rule" && /booking-conflicts/.test(s.path)).path;\n', 1),
    ],
}
