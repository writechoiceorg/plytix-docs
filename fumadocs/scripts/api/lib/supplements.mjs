// Step 0: merge Plytix's supplement specs into the baseline spec.
//
// Plytix sometimes sends extra OpenAPI exports for routes or services the
// baseline PIM export doesn't carry yet (December 2026: Product Bulk, Bulk Jobs,
// Accounts). upstream/supplements/manifest.yaml lists them, and each is merged
// into upstream/openapi-v3.json before anything else runs, so visibility,
// overlays, drift and the crosscheck all see one spec.
//
// Deleting a supplement once the baseline ships its routes changes nothing else:
// visibility.yaml and the overlays are keyed by path and method, nav tags come
// from PATH_TAGS in normalize.mjs, and the merge never renames a component
// unless the manifest says so.
//
// Blocking (always):
//   SUPPLEMENT_INVALID    unreadable file, not OpenAPI 3.1, or a path prefix that
//                         contradicts the supplement's relative `servers` URL
//   SUPPLEMENT_CONFLICT   the baseline already has one of the supplement's
//                         operations and the manifest doesn't say which wins
//   COMPONENT_CONFLICT    a component with the same name but a different shape,
//                         and the manifest doesn't say how to resolve it
// Blocking until reviewed with `npm run api:accept`:
//   SUPPLEMENT_BASELINE_CHANGED  the baseline changed an operation a supplement overrides
// Warning:
//   SUPPLEMENT_REDUNDANT  the baseline now ships the same contract: remove it from the supplement

import { existsSync } from 'node:fs';
import { readFile } from 'node:fs/promises';
import path from 'node:path';
import { HTTP_METHODS, clone, deepEqual, operations, readJson, readYaml, sha256 } from './util.mjs';

// Keys that document a contract without changing it. Ignored when deciding
// whether two components or operations are "the same" apart from wording.
const DOC_KEYS = new Set(['description', 'summary', 'title', 'example', 'examples', 'operationId', 'tags']);
// Children of these keys are names chosen by the API (a property called
// "description" is part of the contract), so they are never stripped.
const NAME_MAPS = new Set(['properties', 'patternProperties', '$defs', 'definitions', 'mapping']);

const stripDocs = (node, isNameMap = false) => {
  if (Array.isArray(node)) return node.map((n) => stripDocs(n));
  if (node === null || typeof node !== 'object') return node;
  const out = {};
  for (const [k, v] of Object.entries(node)) {
    if (!isNameMap && (DOC_KEYS.has(k) || k.startsWith('x-'))) continue;
    out[k] = stripDocs(v, !isNameMap && NAME_MAPS.has(k));
  }
  return out;
};

// Key-order-independent JSON, so hashes don't move when a file is re-serialized.
const stableStringify = (node) => {
  if (Array.isArray(node)) return `[${node.map(stableStringify).join(',')}]`;
  if (node === null || typeof node !== 'object') return JSON.stringify(node);
  return `{${Object.keys(node)
    .sort()
    .map((k) => `${JSON.stringify(k)}:${stableStringify(node[k])}`)
    .join(',')}}`;
};

const refTarget = (doc, ref) => {
  if (typeof ref !== 'string' || !ref.startsWith('#/')) return undefined;
  let node = doc;
  for (const seg of ref.slice(2).split('/')) {
    node = node?.[seg.replace(/~1/g, '/').replace(/~0/g, '~')];
  }
  return node;
};

// Inlines every local $ref (a ref already being expanded on the current branch
// becomes a cycle marker), so an operation can be compared across documents
// whose components have different names or layouts.
const inlineRefs = (node, doc, stack = []) => {
  if (Array.isArray(node)) return node.map((n) => inlineRefs(n, doc, stack));
  if (node === null || typeof node !== 'object') return node;
  if (typeof node.$ref === 'string' && node.$ref.startsWith('#/')) {
    if (stack.includes(node.$ref)) return { $cycle: node.$ref.split('/').pop() };
    const target = refTarget(doc, node.$ref);
    const { $ref, ...siblings } = node;
    const expanded = inlineRefs(target ?? { $missing: $ref }, doc, [...stack, $ref]);
    return Object.keys(siblings).length ? { ...expanded, ...inlineRefs(siblings, doc, stack) } : expanded;
  }
  return Object.fromEntries(Object.entries(node).map(([k, v]) => [k, inlineRefs(v, doc, stack)]));
};

// What an operation accepts and returns, minus its wording.
export const contractHash = (op, doc) => sha256(stableStringify(stripDocs(inlineRefs(op, doc))));

// The first JSON path where two nodes differ, for error messages.
const firstDifference = (a, b, at = '') => {
  if (deepEqual(a, b)) return null;
  if (a && b && typeof a === 'object' && typeof b === 'object' && Array.isArray(a) === Array.isArray(b)) {
    for (const k of new Set([...Object.keys(a), ...Object.keys(b)])) {
      const d = firstDifference(a[k], b[k], `${at}/${k}`);
      if (d) return d;
    }
  }
  return at || '/';
};

// Rewrites `#/components/<type>/<old>` refs (and discriminator mappings) in place.
const rewriteRefs = (node, renames) => {
  if (Array.isArray(node)) return node.forEach((n) => rewriteRefs(n, renames));
  if (node === null || typeof node !== 'object') return;
  for (const [k, v] of Object.entries(node)) {
    if (typeof v === 'string' && (k === '$ref' || renames.mappingParents.has(node)) && renames.refs.has(v)) {
      node[k] = renames.refs.get(v);
    } else if (k === 'mapping' && v && typeof v === 'object') {
      renames.mappingParents.add(v);
      rewriteRefs(v, renames);
    } else {
      rewriteRefs(v, renames);
    }
  }
};

const isRelativeUrl = (url) => typeof url === 'string' && url.startsWith('/');

/**
 * Loads the baseline spec and merges every supplement listed in the manifest.
 *
 * @returns {{ spec, errors, reviewed, warnings, notices, lockEntries, summary }}
 *   errors/reviewed use the drift record shape ({ code, id, detail }), so the
 *   build reports them with the overlay drift.
 */
export async function loadUpstream({ source, supplementsDir, lock = null, accept = false }) {
  const spec = await readJson(source);
  const result = { spec, errors: [], reviewed: [], warnings: [], notices: [], lockEntries: {}, summary: [] };
  const manifestFile = supplementsDir && path.join(supplementsDir, 'manifest.yaml');
  if (!manifestFile || !existsSync(manifestFile)) return result;

  const manifest = (await readYaml(manifestFile)) ?? {};
  const sources = existsSync(path.join(supplementsDir, 'SOURCE.json'))
    ? await readJson(path.join(supplementsDir, 'SOURCE.json'))
    : {};
  const previousLock = lock?.supplements ?? {};
  spec.paths ??= {};
  spec.components ??= {};

  for (const [name, entry] of Object.entries(manifest.supplements ?? {})) {
    const fail = (code, detail, id = name) => result.errors.push({ code, id, detail });
    const file = path.join(supplementsDir, entry?.file ?? `${name}.json`);
    let doc;
    try {
      doc = JSON.parse(await readFile(file, 'utf-8'));
    } catch (e) {
      fail('SUPPLEMENT_INVALID', `cannot read ${path.basename(file)}: ${e.message}`);
      continue;
    }
    if (!/^3\.1\./.test(doc.openapi ?? '')) {
      fail('SUPPLEMENT_INVALID', `expected OpenAPI 3.1, got openapi: ${doc.openapi}`);
      continue;
    }
    const prefix = entry?.pathPrefix ?? '';
    const serverUrl = doc.servers?.[0]?.url;
    if (isRelativeUrl(serverUrl) && serverUrl.replace(/\/$/, '') !== prefix) {
      fail('SUPPLEMENT_INVALID', `servers[0].url is "${serverUrl}" but the manifest's pathPrefix is "${prefix}"`);
      continue;
    }
    if (serverUrl && !isRelativeUrl(serverUrl)) {
      result.notices.push(`supplement ${name}: its server ${serverUrl} is dropped; the root servers from 20-meta.yaml apply`);
    }

    const summary = {
      name,
      file: path.basename(file),
      sha256: sources[name]?.sha256 ?? null,
      why: entry?.why ?? '',
      added: [],
      overridden: [],
      kept: [],
      redundant: [],
      componentsAdded: [],
      componentsDeduped: [],
      componentsDocsOnly: [],
      componentsRenamed: [],
    };
    result.summary.push(summary);
    doc = clone(doc);
    doc.components ??= {};

    // 1. Renames the manifest asks for (only ever needed for a real type conflict).
    const renames = { refs: new Map(), mappingParents: new Set() };
    for (const [key, policy] of Object.entries(entry?.components ?? {})) {
      const m = /^rename:(.+)$/.exec(policy ?? '');
      if (!m) continue;
      const [type, ...rest] = key.split('/');
      const old = rest.join('/');
      if (!doc.components[type]?.[old]) {
        result.notices.push(`supplement ${name}: manifest renames ${key}, which the supplement doesn't define`);
        continue;
      }
      renames.refs.set(`#/components/${type}/${old}`, `#/components/${type}/${m[1]}`);
      doc.components[type][m[1]] = doc.components[type][old];
      delete doc.components[type][old];
      summary.componentsRenamed.push(`${key} -> ${type}/${m[1]}`);
    }
    if (renames.refs.size) rewriteRefs(doc, renames);

    // 2. Components. securitySchemes are dropped: the root bearerAuth applies.
    for (const [type, entries] of Object.entries(doc.components)) {
      if (type === 'securitySchemes') continue;
      spec.components[type] ??= {};
      for (const [cname, value] of Object.entries(entries ?? {})) {
        const key = `${type}/${cname}`;
        const existing = spec.components[type][cname];
        if (existing === undefined) {
          spec.components[type][cname] = clone(value);
          summary.componentsAdded.push(key);
        } else if (deepEqual(existing, value)) {
          summary.componentsDeduped.push(key);
        } else if (deepEqual(stripDocs(existing), stripDocs(value))) {
          summary.componentsDocsOnly.push(key);
        } else if (entry?.components?.[key] === 'baseline') {
          result.notices.push(`supplement ${name}: ${key} differs from the baseline's; the manifest keeps the baseline's`);
        } else {
          fail(
            'COMPONENT_CONFLICT',
            `${key} differs from the baseline's at ${firstDifference(stripDocs(existing), stripDocs(value))}`,
            `${name}::${key}`,
          );
        }
      }
    }

    // 3. Operations.
    const policies = entry?.operations ?? {};
    const used = new Set();
    for (const [rawPath, item] of Object.entries(doc.paths ?? {})) {
      const routePath = `${prefix}${rawPath}`;
      const target = (spec.paths[routePath] ??= {});
      for (const [k, v] of Object.entries(item ?? {})) {
        if (!HTTP_METHODS.includes(k) && !(k in target)) target[k] = clone(v); // path-level keys
      }
      for (const method of HTTP_METHODS) {
        const op = item?.[method];
        if (!op) continue;
        const key = `${method.toUpperCase()} ${routePath}`;
        const incoming = clone(op);
        delete incoming.security;
        const baselineOp = target[method];
        if (!baselineOp) {
          target[method] = incoming;
          summary.added.push(key);
          continue;
        }
        used.add(key);
        const baselineHash = contractHash(baselineOp, spec);
        if (baselineHash === contractHash(incoming, doc)) {
          summary.redundant.push(key);
          result.warnings.push(
            `SUPPLEMENT_REDUNDANT: ${name} ${key}: the baseline now ships the same contract; remove it from the supplement`,
          );
        }
        const policy = policies[key];
        if (policy === 'supplement') {
          const lockId = `${name}::${key}`;
          const before = previousLock[lockId];
          if (before && before !== baselineHash) {
            const item = {
              code: 'SUPPLEMENT_BASELINE_CHANGED',
              id: lockId,
              detail: 'the baseline changed this operation since it was last reviewed; the supplement still replaces it',
            };
            if (accept) result.reviewed.push(item);
            else result.errors.push(item);
          }
          result.lockEntries[lockId] = before && !accept ? before : baselineHash;
          target[method] = incoming;
          summary.overridden.push(key);
        } else if (policy === 'baseline') {
          summary.kept.push(key);
        } else {
          fail(
            'SUPPLEMENT_CONFLICT',
            `the baseline already has ${key}; set operations["${key}"] to supplement or baseline in upstream/supplements/manifest.yaml`,
            `${name}::${key}`,
          );
        }
      }
    }
    for (const key of Object.keys(policies)) {
      if (!used.has(key)) result.notices.push(`supplement ${name}: manifest policy for ${key} is unused (the baseline doesn't have it)`);
    }
  }
  return result;
}

// Every operation key the merged spec has, for intake reports.
export const operationKeys = (spec) => new Set([...operations(spec)].map((o) => o.key));
