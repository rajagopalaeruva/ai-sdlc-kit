// Prints {"ids": [...], "skipped": n, "unresolved": [...]} for the repo given as argument (stage S2 checks).
// ids: record ids the extractor produces from the repo's own sources. unresolved: source paths (extractor sources,
// extracted candidates, replay seed and replay store) that do not point at an existing file or folder.
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";

const repo = path.resolve(process.argv[2]);
const src = path.join(repo, "ai-sdlc", "tools", "memory_pipeline", "src");
const cfg = await import(pathToFileURL(path.join(src, "config.mjs")).href);
const { extractAll } = await import(pathToFileURL(path.join(src, "extract.mjs")).href);
const config = JSON.parse(fs.readFileSync(cfg.EXTRACT_SOURCES_FILE, "utf8").replace(/^\uFEFF/, ""));
const result = extractAll(config, { repoRoot: cfg.REPO_ROOT });
const unresolved = new Set();
const check = p => {
  const rel = String(p).split("#")[0];
  if (rel && !fs.existsSync(path.join(cfg.REPO_ROOT, rel))) unresolved.add(String(p));
};
for (const s of config.sources) check(s.path ?? s.dir);
for (const c of result.candidates) check(c.source_path);
for (const file of [cfg.SEED_FILE, cfg.DEFAULT_STORE_FILE]) {
  if (!fs.existsSync(file)) { unresolved.add(`missing file ${path.relative(cfg.REPO_ROOT, file)}`); continue; }
  for (const m of fs.readFileSync(file, "utf8").matchAll(/"source_path":\s*"([^"]+)"/g)) check(m[1]);
}
console.log(JSON.stringify({ ids: result.candidates.map(c => c.id).sort(), skipped: result.skipped.length, unresolved: [...unresolved].sort() }));

