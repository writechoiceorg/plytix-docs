// npm run api:intake -- <path-to-new-spec.json> [--channel <how it arrived>]
// npm run api:intake -- <path-to-supplement.json> --supplement <name> [--channel <...>]
//
// Brings a new Plytix V3 spec into the repo: copies it to the fixed path
// upstream/openapi-v3.json (so each drop is a readable git diff), records where
// it came from in upstream/SOURCE.json, and prints what changed and which new
// operations visibility.yaml doesn't classify yet. Then run `npm run api:build`.
//
// With --supplement, the file is a supplement spec instead (see
// lib/supplements.mjs): it's copied to upstream/supplements/<name>.json and its
// provenance goes in upstream/supplements/SOURCE.json under <name>. A new
// supplement also needs an entry in upstream/supplements/manifest.yaml; the
// script prints one to start from.
//
// Either way, the report is computed on the merged spec (baseline plus every
// supplement), which is what the build sees.

import { readFile, writeFile, mkdir } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import path from 'node:path';
import { SITE_ROOT, operations, readJson, readYaml, sha256, writeJson } from './lib/util.mjs';
import { loadUpstream } from './lib/supplements.mjs';

const args = process.argv.slice(2);
const flag = (name) => {
  const at = args.indexOf(name);
  return at === -1 ? undefined : args.splice(at, 2)[1];
};
const channel = flag('--channel') ?? 'manual';
const supplement = flag('--supplement');
const input = args[0];
if (!input) {
  console.error(
    'Usage: npm run api:intake -- <path-to-new-spec.json> [--supplement <name>] [--channel <email|url|...>]',
  );
  process.exit(1);
}

const BASELINE = path.join(SITE_ROOT, 'upstream/openapi-v3.json');
const SUPPLEMENTS = path.join(SITE_ROOT, 'upstream/supplements');
const VISIBILITY = path.join(SITE_ROOT, 'upstream/visibility.yaml');
const MANIFEST = path.join(SUPPLEMENTS, 'manifest.yaml');

const text = await readFile(path.resolve(input), 'utf-8');
const next = JSON.parse(text);
if (!/^3\.1\./.test(next.openapi ?? '')) {
  console.error(`Expected an OpenAPI 3.1 document, got openapi: ${next.openapi}`);
  process.exit(1);
}

const keys = (spec) => new Set([...operations(spec)].map((o) => o.key));
const merged = async () =>
  (await loadUpstream({ source: BASELINE, supplementsDir: SUPPLEMENTS })).spec;

const before = keys(existsSync(BASELINE) ? await merged() : { paths: {} });
const record = {
  receivedDate: new Date().toISOString().slice(0, 10),
  originalFilename: path.basename(input),
  sha256: sha256(text),
  channel,
  operations: keys(next).size,
  paths: Object.keys(next.paths ?? {}).length,
};

let target;
if (supplement) {
  if (!/^[a-z0-9-]+$/.test(supplement)) {
    console.error('A supplement name is lowercase letters, digits and hyphens, for example product-bulks.');
    process.exit(1);
  }
  await mkdir(SUPPLEMENTS, { recursive: true });
  target = path.join(SUPPLEMENTS, `${supplement}.json`);
  await writeFile(target, text);
  const sourceFile = path.join(SUPPLEMENTS, 'SOURCE.json');
  const sources = existsSync(sourceFile) ? await readJson(sourceFile) : {};
  sources[supplement] = record;
  await writeJson(sourceFile, Object.fromEntries(Object.keys(sources).sort().map((k) => [k, sources[k]])));

  const manifest = existsSync(MANIFEST) ? (await readYaml(MANIFEST)) ?? {} : {};
  if (!manifest.supplements?.[supplement]) {
    const server = next.servers?.[0]?.url;
    const prefix = typeof server === 'string' && server.startsWith('/') ? server.replace(/\/$/, '') : '';
    console.log(
      `\n${supplement} isn't in upstream/supplements/manifest.yaml yet, so the build ignores it. Add under "supplements:":\n` +
        `  ${supplement}:\n    file: ${supplement}.json\n    why: <what it adds and who sent it>\n    pathPrefix: "${prefix}"\n`,
    );
  }
} else {
  target = BASELINE;
  await writeFile(target, text);
  await writeJson(path.join(SITE_ROOT, 'upstream/SOURCE.json'), record);
}

const result = await loadUpstream({ source: BASELINE, supplementsDir: SUPPLEMENTS });
const after = keys(result.spec);
const added = [...after].filter((k) => !before.has(k));
const removed = [...before].filter((k) => !after.has(k));
const visibility = (await readYaml(VISIBILITY))?.operations ?? {};
const unclassified = [...after].filter((k) => !(k in visibility));

console.log(`Copied ${path.basename(input)} to ${path.relative(SITE_ROOT, target).split(path.sep).join('/')} (${record.operations} operations).`);
console.log(`Merged spec: ${after.size} operations.`);
console.log(`Added operations (${added.length}):${added.map((k) => `\n  + ${k}`).join('')}`);
console.log(`Removed operations (${removed.length}):${removed.map((k) => `\n  - ${k}`).join('')}`);
for (const e of result.errors) console.log(`\n${e.code}: ${e.id}: ${e.detail}`);
for (const w of result.warnings) console.log(`\n${w}`);
if (unclassified.length) {
  console.log(
    `\nNot in visibility.yaml yet; the build fails until each is classified. Add under "operations:" in upstream/visibility.yaml:\n` +
      unclassified.map((k) => `  "${k}": pending`).join('\n'),
  );
}
console.log('\nNext: npm run api:build, then review reports/api-drift.md.');
