"""Exact-text edits that stage S1 makes to existing ServiceForge files (ADR-012). Data only.
Each entry: relative path -> list of (old, new, expected_count). Texts use "\\n"; the S1 script converts
them to the file's own line ending. A mismatch aborts the script before anything is written.
"""
RES = "from . import resolver\n"
EDITS = {
    "scripts/pipeline_tools/common.py": [
        ("from pathlib import Path\n", "from pathlib import Path\n\n" + RES, 1),
        ('    index = root / "pipeline" / "decisions" / "adr" / "_index.md"\n',
         "    index = root / resolver.product_index_rel(root)\n", 1),
        ('    d = root / "pipeline" / "decisions" / "adr"\n    return sorted(d.glob("ADR-*.md")) if d.is_dir() else []\n',
         '    found = {p for rel in resolver.adr_dirs(root) if (root / rel).is_dir() for p in (root / rel).glob("ADR-*.md")}\n'
         "    return sorted(found)\n", 1),
    ],
    "scripts/pipeline_tools/adr_guard.py": [
        ("from .common import adr_info, repo_root\n", "from . import resolver\nfrom .common import adr_info, repo_root\n", 1),
        ("    for m in re.finditer(r'pipeline/decisions/adr/(ADR-\\d+[^\"/\\s\\\\]*\\.md)', text, re.I):\n",
         "    hits = [(rel, m) for rel in resolver.adr_dirs(root)\n"
         "            for m in re.finditer(re.escape(rel) + r'/(ADR-\\d+[^\"/\\s\\\\]*\\.md)', text, re.I)]\n"
         "    for rel, m in hits:\n", 1),
        ('        path = root / "pipeline" / "decisions" / "adr" / name\n', "        path = root / rel / name\n", 1),
    ],
    "scripts/pipeline_tools/gates.py": [
        ("from .common import", RES + "from .common import", 1),
        ('    specs = sorted((root / "pipeline" / "features").glob(f"feature-{feature}-*.md"))\n',
         "    specs = resolver.spec_files(root, feature)\n", 1),
        ('f"no spec file pipeline/features/feature-{feature}-*.md"', 'f"no spec file {resolver.spec_display(root, feature)}"', 1),
        ('                                "in pipeline/decisions/adr/_index.md")\n',
         '                                f"in {resolver.product_index_rel(root)}")\n', 1),
        ('        plan = root / "pipeline" / "plans" / f"feature-{feature}-plan.md"\n',
         "        plan = resolver.plan_path(root, feature)\n", 1),
        ('f"no work plan pipeline/plans/feature-{feature}-plan.md"', 'f"no work plan {resolver.plan_display(root, feature)}"', 1),
    ],
    "scripts/pipeline_tools/plan.py": [
        ("from .common import", RES + "from .common import", 1),
        ('    specs = sorted((root / "pipeline" / "features").glob(f"feature-{feature}-*.md"))\n',
         "    specs = resolver.spec_files(root, feature)\n", 1),
        ('    plan_path = root / "pipeline" / "plans" / f"feature-{feature}-plan.md"\n',
         "    plan_path = resolver.plan_path(root, feature)\n", 1),
        ('f"no plan pipeline/plans/feature-{feature}-plan.md"', 'f"no plan {resolver.plan_display(root, feature)}"', 1),
    ],
    "scripts/pipeline_tools/status.py": [
        ("from .common import", RES + "from .common import", 1),
        ('    specs = sorted((root / "pipeline" / "features").glob(f"feature-{feature}-*.md"))\n',
         "    specs = resolver.spec_files(root, feature)\n", 1),
        ('f"No spec file pipeline/features/feature-{feature}-*.md."', 'f"No spec file {resolver.spec_display(root, feature)}."', 1),
        ('    plan = root / "pipeline" / "plans" / f"feature-{feature}-plan.md"\n',
         "    plan = resolver.plan_path(root, feature)\n", 1),
        ('"Write pipeline/plans/feature-N-plan.md from the template, then run python scripts/pipeline.py plan.",',
         'f"Write {resolver.plan_pattern(root)} from the template, then run python scripts/pipeline.py plan.",', 1),
    ],
    "scripts/pipeline_tools/traceability.py": [
        ("from .common import", RES + "from .common import", 1),
        ('    specs = sorted((root / "pipeline" / "features").glob(f"feature-{feature}-*.md"))\n',
         "    specs = resolver.spec_files(root, feature)\n", 1),
        ('f"no spec file pipeline/features/feature-{feature}-*.md"', 'f"no spec file {resolver.spec_display(root, feature)}"', 1),
    ],
    "scripts/pipeline_tools/guard_shell.py": [
        ("from dataclasses import dataclass\n", "from dataclasses import dataclass\n\n" + RES, 1),
        ('PROTECTED = [re.compile(p, re.I) for p in (\n'
         '    r"(^|/)\\.kiro/hooks(/|$)", r"(^|/)\\.github/hooks(/|$)", r"(^|/)\\.githooks(/|$)", r"(^|/)scripts/pipeline_tools/guard[^/]*$",\n'
         '    r"^(AGENTS|CLAUDE)\\.md$", r"(^|/)\\.kiro/steering(/|$)")]\n',
         "# The list comes from the resolver config (ADR-012 stage protocol, step 6); the built-in default is the same list.\n"
         "PROTECTED = [re.compile(p, re.I) for p in resolver.protected_patterns()]\n", 1),
    ],
    "scripts/pipeline.py": [
        ("  python scripts/pipeline.py guard-adr     (hook helper, reads JSON on stdin)\n",
         "  python scripts/pipeline.py guard-adr     (hook helper, reads JSON on stdin)\n"
         "  python scripts/pipeline.py paths --check [--force] [--json]\n", 1),
        ("guard_selftest, guard_shell, plan, push, run_summary, status, traceability  # noqa: E402",
         "guard_selftest, guard_shell, paths_check, plan, push, resolver, run_summary, status, traceability  # noqa: E402", 1),
        ('    add("guard-selftest", "Check that the ADR-008 guard runs and its hook files are enabled", feature=False)\n',
         '    add("guard-selftest", "Check that the ADR-008 guard runs and its hook files are enabled", feature=False)\n'
         '    pc = add("paths", "Check old-root paths and product names (ADR-012 D4)", feature=False)\n'
         '    pc.add_argument("--check", action="store_true", required=True)\n'
         '    pc.add_argument("--force", action="store_true", help="run the old-root check even when the layout is legacy")\n', 1),
        ('    if a.command == "guard-selftest":\n',
         '    if a.command == "paths":\n'
         "        r = paths_check.check_paths(force=a.force)\n"
         "        emit(r, paths_check.format_text(r), a.json)\n"
         '        return 0 if r["passed"] else 1\n'
         '    if a.command == "guard-selftest":\n', 1),
        ('repo_root() / "pipeline" / "runs" / "summaries")', "resolver.summaries_dir(repo_root()))", 1),
    ],
    "tools/memory_pipeline/src/config.mjs": [
        ('import path from "node:path";\n', 'import fs from "node:fs";\nimport path from "node:path";\n', 1),
        ('export const PIPELINE_DIR = path.resolve(here, "..");\n',
         'export const PIPELINE_DIR = path.resolve(here, "..");\n'
         "// Project data and the memory folder come from the resolver config (ADR-012, Memory pointers).\n"
         "// Defaults equal the pre-S1 values, so a missing config file changes nothing.\n"
         "function readJson(file) {\n"
         "  try { return JSON.parse(fs.readFileSync(file, \"utf8\").replace(/^\\uFEFF/, \"\")); } catch { return {}; }\n"
         "}\n"
         "const PATHS = [\"pipeline/config/paths.json\", \"ai-sdlc/config/paths.json\"]\n"
         "  .map((p) => path.resolve(REPO_ROOT, p)).filter((p) => fs.existsSync(p)).map(readJson)[0] ?? {};\n"
         "const LAYOUT = process.env.PIPELINE_LAYOUT ?? PATHS.layout ?? \"legacy\";\n"
         "const MEMORY_REL = PATHS.layouts?.[LAYOUT]?.memory_dir ?? (LAYOUT === \"v2\" ? \"sdlc-docs/memory\" : \"pipeline/memory\");\n"
         "const PROJECT_FILES = [\"pipeline/config/memory-project.json\", \"sdlc-docs/memory/config/memory-project.json\"]\n"
         "  .map((p) => path.resolve(REPO_ROOT, p));\n"
         "const PROJECT = readJson(process.env.MEMORY_PROJECT_FILE ?? PROJECT_FILES.find((p) => fs.existsSync(p)) ?? \"\");\n", 1),
        ('export const MEMORY_DIR = path.resolve(REPO_ROOT, "pipeline", "memory");\n',
         "export const MEMORY_DIR = path.resolve(REPO_ROOT, MEMORY_REL);\n", 1),
        ('export const SEED_FILE = path.resolve(PIPELINE_DIR, "data", "replay-seed.json");\n',
         'export const SEED_FILE = path.resolve(REPO_ROOT, PROJECT.seedFile ?? "tools/memory_pipeline/data/replay-seed.json");\n', 1),
        ('?? path.resolve(PIPELINE_DIR, "data", "extract-sources.json");\n',
         '?? path.resolve(REPO_ROOT, PROJECT.sourcesFile ?? "tools/memory_pipeline/data/extract-sources.json");\n', 1),
        ('export const REPLAY_AS_OF = "2026-11-12";\n', 'export const REPLAY_AS_OF = PROJECT.replay?.asOf ?? "2026-11-12";\n', 1),
        ('export const REPLAY_NAMESPACE = "serviceforge:main:dev";\n',
         'export const REPLAY_NAMESPACE = PROJECT.replay?.namespace ?? "serviceforge:main:dev";\n', 1),
        ('export const REPLAY_FEATURES = [1, "all"];\n', 'export const REPLAY_FEATURES = PROJECT.replay?.features ?? [1, "all"];\n', 1),
    ],
}
