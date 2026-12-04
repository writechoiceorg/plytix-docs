// npm run api:test
//
// Exercises the pipeline against copies of the real upstream spec with
// self-contained test overlays, so the tests don't depend on our content.
// Each scenario mutates the upstream copy the way a real Plytix drop might.

import { test, before } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtemp, mkdir, writeFile, readFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import YAML from 'yaml';
import { runBuild } from '../lib/pipeline.mjs';
import { SITE_ROOT, readJson, readYaml } from '../lib/util.mjs';
import { trimResponses } from '../lib/responses.mjs';
import { checkContent } from '../lib/validate.mjs';
import { loadUpstream } from '../lib/supplements.mjs';
import { pathTag } from '../lib/normalize.mjs';

const NESTED =
  '/api/v3/product-families/{product_family_id}/-/link/product-family-attributes/product_attribute_definition_id/{attribute_identifier}';
const NESTED_PARAMS = ['product_family_id', 'attribute_identifier'];

const OVERLAY = {
  overlay: '1.0.0',
  info: { title: 'test', version: '1.0.0' },
  actions: [
    {
      target: "$.paths['/api/v3/products'].get",
      update: { summary: 'Search products', description: 'Test description.' },
    },
    {
      target: "$.paths['/api/v3/products'].get.parameters[?(@.name=='_fields' && @.in=='query')]",
      update: { description: 'Test _fields description.' },
    },
    {
      target: "$.paths['/api/v3/product-categories/{identifier}'].delete",
      update: { description: 'Deletes a category.' },
    },
    {
      target: '$.components.schemas.ProductCreateDto.properties.sku',
      update: { description: 'Test SKU description.' },
    },
  ],
};

const FIXES = {
  overlay: '1.0.0',
  info: { title: 'fixes', version: '1.0.0' },
  actions: [],
};

const META = {
  overlay: '1.0.0',
  info: { title: 'meta', version: '1.0.0' },
  actions: [
    {
      target: '$',
      update: {
        security: [{ bearerAuth: [] }],
        components: { securitySchemes: { bearerAuth: { type: 'http', scheme: 'bearer' } } },
      },
    },
  ],
};

let upstream;
let visibility;

before(async () => {
  upstream = await readJson(path.join(SITE_ROOT, 'upstream/openapi-v3.json'));
  visibility = await readYaml(path.join(SITE_ROOT, 'upstream/visibility.yaml'));
  // Every public operation with undeclared path params needs a fix, or lint fails.
  for (const [p, item] of Object.entries(upstream.paths)) {
    for (const [method, op] of Object.entries(item)) {
      if (visibility.operations[`${method.toUpperCase()} ${p}`] !== 'public') continue;
      const declared = new Set((op.parameters ?? []).filter((x) => x.in === 'path').map((x) => x.name));
      const missing = [...p.matchAll(/\{([^}]+)\}/g)].map((m) => m[1]).filter((n) => !declared.has(n));
      if (!missing.length) continue;
      FIXES.actions.push({
        target: `$.paths['${p}'].${method}`,
        'x-plytix-question': 'OAS-1',
        update: { parameters: missing.map((name) => ({ name, in: 'path', required: true, schema: { type: 'string' } })) },
      });
    }
  }
});

// A fresh workspace: upstream copy, visibility, overlays, outputs.
async function workspace(mutate = () => {}, { overlay = OVERLAY, fixes = FIXES } = {}) {
  const dir = await mkdtemp(path.join(tmpdir(), 'api-pipeline-'));
  const spec = structuredClone(upstream);
  const vis = structuredClone(visibility);
  mutate(spec, vis);
  await mkdir(path.join(dir, 'overlays/ops'), { recursive: true });
  await writeFile(path.join(dir, 'upstream.json'), JSON.stringify(spec));
  await writeFile(path.join(dir, 'visibility.yaml'), YAML.stringify(vis));
  await writeFile(path.join(dir, 'overlays/00-fixes.yaml'), YAML.stringify(fixes));
  await writeFile(path.join(dir, 'overlays/20-meta.yaml'), YAML.stringify(META));
  await writeFile(path.join(dir, 'overlays/ops/test.yaml'), YAML.stringify(overlay));
  return dir;
}

const build = (dir, extra = {}) =>
  runBuild({
    source: path.join(dir, 'upstream.json'),
    // Never the real upstream/supplements/: tests add their own with addSupplements().
    supplementsDir: path.join(dir, 'supplements'),
    visibility: path.join(dir, 'visibility.yaml'),
    overlaysDir: path.join(dir, 'overlays'),
    lockFile: path.join(dir, 'baseline.lock.json'),
    out: path.join(dir, 'openapi.json'),
    redirectsFile: path.join(dir, 'redirects.json'),
    reportDir: path.join(dir, 'reports'),
    tmpDir: path.join(dir, 'tmp'),
    generate: false,
    lint: false,
    // The fixture overlays describe only a few operations.
    contentChecks: false,
    ...extra,
  });

// Re-run a workspace against a mutated upstream, keeping its baseline lock.
async function rebuildWith(dir, mutate, extra) {
  const spec = structuredClone(upstream);
  const vis = structuredClone(visibility);
  mutate(spec, vis);
  await writeFile(path.join(dir, 'upstream.json'), JSON.stringify(spec));
  await writeFile(path.join(dir, 'visibility.yaml'), YAML.stringify(vis));
  return build(dir, extra);
}

const codes = (result) => result.drift.errors.map((e) => e.code).sort();

test('clean build applies edits, writes the artifact and baselines every edit', async () => {
  const dir = await workspace();
  const result = await build(dir, { lint: true });
  assert.equal(result.ok, true, result.report);
  const out = await readJson(path.join(dir, 'openapi.json'));
  assert.equal(out.paths['/api/v3/products'].get.description, 'Test description.');
  assert.ok(!out.paths['/api/v3/channels'], 'internal operations are filtered out');
  assert.deepEqual(out.paths['/api/v3/products'].get.tags, ['products'], 'tags are normalized');
  const lock = await readJson(path.join(dir, 'baseline.lock.json'));
  assert.ok(lock.actions["ops/test.yaml::$.paths['/api/v3/products'].get"]);
});

test('simulated rename: path, parameter and type changes fail with precise drift', async () => {
  const dir = await workspace();
  assert.equal((await build(dir)).ok, true);

  const result = await rebuildWith(dir, (spec, vis) => {
    // 1. path renamed
    const item = spec.paths['/api/v3/product-categories/{identifier}'];
    delete spec.paths['/api/v3/product-categories/{identifier}'];
    spec.paths['/api/v3/categories/{identifier}'] = item;
    for (const m of ['get', 'patch', 'delete']) {
      delete vis.operations[`${m.toUpperCase()} /api/v3/product-categories/{identifier}`];
      vis.operations[`${m.toUpperCase()} /api/v3/categories/{identifier}`] = 'public';
    }
    // 2. parameter renamed
    spec.paths['/api/v3/products'].get.parameters.find((p) => p.name === '_fields').name = 'fields';
    // 3. property type changed
    spec.components.schemas.ProductCreateDto.properties.sku.type = 'integer';
  });

  assert.equal(result.ok, false);
  assert.deepEqual(codes(result), ['TYPE_CHANGED', 'ZERO_MATCH', 'ZERO_MATCH']);
  const ids = result.drift.errors.map((e) => e.id).join('\n');
  assert.match(ids, /product-categories\/\{identifier\}'\]\.delete/);
  assert.match(ids, /_fields/);
  assert.match(ids, /ProductCreateDto\.properties\.sku/);
  const report = await readFile(path.join(dir, 'reports/api-drift.md'), 'utf-8');
  assert.match(report, /ZERO_MATCH \(2\)/);
  assert.equal(
    (await readJson(path.join(dir, 'openapi.json'))).paths['/api/v3/products'].get.parameters[0].name,
    '_fields',
    'a failed build leaves the previous artifact untouched',
  );
});

test('simulated upstream fix: redundant fixes and changed overridden fields are reported; accept clears the latter', async () => {
  // Upstream leaves one nested route's path params undeclared, and a fix adds them.
  const dropParams = (spec) => {
    const op = spec.paths[NESTED].get;
    op.parameters = (op.parameters ?? []).filter((p) => !(p.in === 'path' && NESTED_PARAMS.includes(p.name)));
  };
  const fixes = {
    ...FIXES,
    actions: [
      ...FIXES.actions,
      {
        target: `$.paths['${NESTED}'].get`,
        'x-plytix-question': 'OAS-1',
        update: { parameters: NESTED_PARAMS.map((name) => ({ name, in: 'path', required: true, schema: { type: 'string' } })) },
      },
    ],
  };
  const dir = await workspace(dropParams, { fixes });
  assert.equal((await build(dir)).ok, true);

  // Plytix then declares them (the unmodified upstream has them)...
  const fixIt = (spec) => {
    // ...and writes its own description where we override one.
    spec.paths['/api/v3/products'].get.description = 'Upstream now documents this.';
  };

  const result = await rebuildWith(dir, fixIt);
  assert.equal(result.ok, false);
  assert.ok(codes(result).includes('REDUNDANT_FIX'));
  const changed = result.drift.errors.find((e) => e.code === 'UPSTREAM_CHANGED');
  assert.equal(changed.field, 'description');
  assert.equal(changed.now, 'Upstream now documents this.');

  const accepted = await rebuildWith(dir, fixIt, { accept: true });
  assert.deepEqual(codes(accepted), ['REDUNDANT_FIX', 'REDUNDANT_FIX'], 'accept never clears a redundant fix');
  assert.ok(accepted.drift.reviewed.some((e) => e.code === 'UPSTREAM_CHANGED'));
});

test('upstream changes to fields we did not edit flow through untouched', async () => {
  const dir = await workspace();
  assert.equal((await build(dir)).ok, true);
  const result = await rebuildWith(dir, (spec) => {
    spec.components.schemas.ProductCreateDto.properties.label.description = 'New upstream label text.';
    spec.paths['/api/v3/assets'].get.description = 'New upstream asset search text.';
  });
  assert.equal(result.ok, true, result.report);
  const out = await readJson(path.join(dir, 'openapi.json'));
  assert.equal(out.components.schemas.ProductCreateDto.properties.label.description, 'New upstream label text.');
  assert.equal(out.paths['/api/v3/assets'].get.description, 'New upstream asset search text.');
});

test('an operation missing from visibility.yaml blocks the build', async () => {
  const dir = await workspace((spec) => {
    spec.paths['/api/v3/widgets'] = { get: { tags: ['v3', 'widgets'], responses: { 200: { description: 'ok' } } } };
  });
  const result = await build(dir);
  assert.equal(result.ok, false);
  assert.ok(result.errors.some((e) => e.includes('GET /api/v3/widgets')));
});

test('targets outside the allowed shapes are rejected', async () => {
  const dir = await workspace(() => {}, {
    overlay: {
      ...OVERLAY,
      actions: [{ target: "$.paths['/api/v3/products'].get.parameters[0]", update: { description: 'x' } }],
    },
  });
  const result = await build(dir);
  assert.equal(result.ok, false);
  assert.ok(result.errors.some((e) => e.includes('not an allowed shape')));
});

test('an object parameter example is replaced by a shared remove plus a per-operation update', async () => {
  const filters = "parameters[?(@.name=='filters' && @.in=='query')]";
  const dir = await workspace(() => {}, {
    overlay: {
      ...OVERLAY,
      actions: [{ target: `$.paths['/api/v3/assets'].get.${filters}`, update: { example: { extension: 'jpg' } } }],
    },
  });
  await writeFile(
    path.join(dir, 'overlays/10-shared.yaml'),
    YAML.stringify({
      overlay: '1.0.0',
      info: { title: 'shared', version: '1.0.0' },
      actions: [{ target: `$.paths.*.*.${filters}.example`, remove: true }],
    }),
  );
  const result = await build(dir);
  assert.equal(result.ok, true, result.report);
  const out = await readJson(path.join(dir, 'openapi.json'));
  const param = (p) => out.paths[p].get.parameters.find((x) => x.name === 'filters');
  assert.deepEqual(param('/api/v3/assets').example, { extension: 'jpg' }, 'nothing merged in from upstream');
  assert.equal(param('/api/v3/products').example, undefined);
});

test('on-hold operations are left out, their edits kept and their baseline preserved', async () => {
  const dir = await workspace();
  assert.equal((await build(dir)).ok, true);
  const key = "ops/test.yaml::$.paths['/api/v3/product-categories/{identifier}'].delete";
  const before = (await readJson(path.join(dir, 'baseline.lock.json'))).actions[key];

  const result = await rebuildWith(dir, (spec, vis) => {
    vis.operations['DELETE /api/v3/product-categories/{identifier}'] = 'on-hold';
  });
  assert.equal(result.ok, true, result.report);
  const out = await readJson(path.join(dir, 'openapi.json'));
  assert.ok(!out.paths['/api/v3/product-categories/{identifier}'].delete, 'held operation is not published');
  assert.ok(result.notices.some((n) => n.startsWith('on hold:') && n.includes('DELETE /api/v3/product-categories/{identifier}')));
  const after = (await readJson(path.join(dir, 'baseline.lock.json'))).actions[key];
  assert.deepEqual(after, before, 'baseline entry survives while on hold');
});

test('links to a reference page this spec will not generate fail, even if a stale MDX file exists', async () => {
  // content/docs/reference/v3/products/search-products.mdx exists on disk, but
  // the fixture spec keeps the FastAPI operationId, so that URL won't be generated.
  const dir = await workspace(() => {}, {
    overlay: {
      ...OVERLAY,
      actions: [
        {
          target: "$.paths['/api/v3/products'].post",
          update: { description: 'See [Search products](/reference/v3/products/search-products).' },
        },
      ],
    },
  });
  const result = await build(dir);
  assert.equal(result.ok, false);
  assert.ok(result.errors.some((e) => e.includes('broken internal link') && e.includes('/products/search-products')));
});

test('each operation keeps its success response and its most specific error', () => {
  const json = (media) => ({ 'application/json': media });
  const shared = { $ref: '#/components/schemas/OperationResponse' };
  const ex = (value) => json({ schema: shared, examples: { a: { value }, b: { value } } });
  const generic = (description) => ({ description, content: json({ schema: shared }) });
  const spec = {
    paths: {
      '/x': {
        post: {
          responses: {
            201: { description: 'created' },
            400: generic('bad'),
            401: { description: 'auth', content: ex({ errors: ['auth'] }) },
            404: { description: 'missing', content: ex({ errors: ['missing'] }) },
            409: { description: 'duplicate', content: ex({ errors: ['duplicate'] }) },
            422: generic('invalid'),
            500: generic('server'),
          },
        },
        get: { responses: { 200: { description: 'ok' }, 400: generic('bad'), 401: generic('auth'), 422: generic('invalid') } },
      },
    },
  };
  trimResponses(spec);
  const { post, get } = spec.paths['/x'];
  assert.deepEqual(Object.keys(post.responses), ['201', '409'], 'a specific error with an example wins over shared and generic ones');
  assert.deepEqual(Object.keys(post.responses[409].content['application/json'].examples), ['a'], 'a repeated example is dropped');
  assert.deepEqual(Object.keys(get.responses), ['200', '422'], 'without a specific example, 422 is the fallback');

  const onlyShared = { paths: { '/me': { get: { responses: { 200: { description: 'ok' }, 401: generic('auth'), 500: generic('server') } } } } };
  trimResponses(onlyShared);
  assert.deepEqual(Object.keys(onlyShared.paths['/me'].get.responses), ['200', '401'], 'a shared error is kept when it is the only kind');
});

test('content checks: missing descriptions, lost upstream descriptions, and null success bodies', () => {
  const base = {
    paths: { '/x': { get: { parameters: [{ name: 'q', in: 'query', description: 'Upstream text.' }] } } },
    components: { schemas: { S: { properties: { a: { description: 'Field text.' }, gone: { description: 'x' } } } } },
  };
  const spec = {
    paths: {
      '/x': {
        get: {
          description: ' ',
          parameters: [{ name: 'q', in: 'query' }],
          responses: { 200: { content: { 'application/json': { schema: {} } } }, 204: { description: 'done' } },
        },
      },
    },
    components: { schemas: { S: { properties: { a: {} } } } },
  };
  const { errors } = checkContent(spec, base);
  assert.ok(errors.some((e) => e.includes('GET /x: no description')));
  assert.ok(errors.some((e) => e.includes('query:q lost its upstream description')));
  assert.ok(errors.some((e) => e.includes('GET /x 200') && e.includes('renders as null')));
  assert.ok(errors.some((e) => e.includes('S.a lost its upstream description')));
  assert.ok(!errors.some((e) => e.includes('S.gone')), 'a removed field is not reported');
  assert.equal(errors.length, 4);
});

test('an error without its own example gets an illustrative one (STG-018)', () => {
  const shared = { $ref: '#/components/schemas/OperationResponse' };
  const generic = (description) => ({ description, content: { 'application/json': { schema: shared } } });
  const spec = {
    components: { schemas: { CreateDto: { type: 'object', required: ['name'], properties: { name: {} } } } },
    paths: {
      '/things': {
        get: {
          parameters: [{ name: '_page', in: 'query' }],
          responses: { 200: { description: 'ok' }, 404: generic('missing'), 422: generic('invalid') },
        },
        post: {
          requestBody: { content: { 'application/json': { schema: { $ref: '#/components/schemas/CreateDto' } } } },
          responses: { 201: { description: 'created' }, 422: generic('invalid') },
        },
      },
      '/things/{id}': {
        delete: {
          parameters: [{ name: 'id', in: 'path' }],
          responses: { 204: { description: 'gone' }, 404: generic('missing'), 422: generic('invalid') },
        },
      },
    },
  };
  const { illustrated } = trimResponses(spec);
  assert.equal(illustrated.length, 3);
  const example = (op, code) => Object.values(op.responses[code].content['application/json'].examples)[0];

  const search = spec.paths['/things'].get;
  assert.deepEqual(Object.keys(search.responses), ['200', '422'], 'a search keeps its 422');
  assert.match(example(search, '422').value.errors[0].description, /^query\._page: /);

  const create = spec.paths['/things'].post;
  assert.equal(example(create, '422').value.errors[0].description, 'name: Field required');

  const remove = spec.paths['/things/{id}'].delete;
  assert.deepEqual(Object.keys(remove.responses), ['204', '404'], 'an operation on one record keeps its 404');
  assert.equal(example(remove, '404').value.errors[0].name, 'NotFoundError');
  assert.match(example(remove, '404').summary, /illustrative/);
});

// --- Supplements (lib/supplements.mjs) -------------------------------------

const supplementDoc = (paths, schemas = {}, extra = {}) => ({
  openapi: '3.1.0',
  info: { title: 'supplement', version: '0.1.0' },
  ...extra,
  paths,
  components: { schemas },
});

const json = (ref) => ({ 'application/json': { schema: { $ref: `#/components/schemas/${ref}` } } });

// A product bulk create answering a typed 202, like product-bulks.openapi.json.
const BULK = supplementDoc(
  {
    '/api/v3/-/bulk/products': {
      post: {
        tags: ['v3', 'api-v3', 'products'],
        summary: 'Bulk-Create-Products',
        operationId: 'bulk_create_products',
        requestBody: { required: true, content: json('BulkBody') },
        responses: { 202: { description: 'Successful Response', content: json('BulkJobAcceptedResponse') } },
      },
    },
  },
  {
    BulkBody: { type: 'object', required: ['data'], properties: { data: { type: 'array', items: { type: 'object' } } } },
    BulkJobAccepted: { type: 'object', required: ['bulk_job_id'], properties: { bulk_job_id: { type: 'string' } } },
    BulkJobAcceptedResponse: {
      type: 'object',
      required: ['data'],
      properties: { data: { $ref: '#/components/schemas/BulkJobAccepted' } },
    },
  },
);

// An unprefixed service export with a relative server, like backend-accounts-v3.openapi.json.
const ACCOUNTS = supplementDoc(
  {
    '/-/auth-context': {
      get: {
        tags: ['v3'],
        summary: 'Who am I',
        operationId: 'get_auth_context',
        responses: { 200: { description: 'Successful Response', content: json('AuthContextDto') } },
      },
    },
    '/users/{identifier}/{path}': {
      get: {
        tags: ['v3', 'users'],
        operationId: 'get_users_subpath',
        responses: { 200: { description: 'Successful Response', content: { 'application/json': { schema: {} } } } },
      },
    },
  },
  { AuthContextDto: { type: 'object', properties: { scopes: { type: 'array', items: { type: 'string' } } } } },
  { servers: [{ url: '/api/v3' }] },
);

async function addSupplements(dir, supplements) {
  const sdir = path.join(dir, 'supplements');
  await mkdir(sdir, { recursive: true });
  const manifest = { supplements: {} };
  for (const [name, { doc, ...entry }] of Object.entries(supplements)) {
    await writeFile(path.join(sdir, `${name}.json`), JSON.stringify(doc));
    manifest.supplements[name] = { file: `${name}.json`, ...entry };
  }
  await writeFile(path.join(sdir, 'manifest.yaml'), YAML.stringify(manifest));
}

const classify = (entries) => (spec, vis) => Object.assign(vis.operations, entries);

// The 2026-12-03 baseline ships /api/v3/-/bulk/products itself. These fixtures
// model the earlier case, where only a supplement had it.
const withoutBaselineBulk = (entries) => (spec, vis) => {
  for (const p of Object.keys(spec.paths)) if (p.startsWith('/api/v3/-/bulk/products')) delete spec.paths[p];
  classify(entries)(spec, vis);
};

test('supplements: prefixed, tagged by path, published per visibility, /{path} routes held for review', async () => {
  const dir = await workspace(
    withoutBaselineBulk({
      'POST /api/v3/-/bulk/products': 'public',
      'GET /api/v3/-/auth-context': 'public',
      'GET /api/v3/users/{identifier}/{path}': 'review',
    }),
  );
  await addSupplements(dir, {
    'product-bulks': { doc: BULK },
    accounts: { doc: ACCOUNTS, pathPrefix: '/api/v3' },
  });
  const result = await build(dir);
  assert.equal(result.ok, true, result.report);
  const out = await readJson(path.join(dir, 'openapi.json'));
  assert.deepEqual(out.paths['/api/v3/-/bulk/products'].post.tags, ['bulk']);
  assert.deepEqual(out.paths['/api/v3/-/auth-context'].get.tags, ['accounts']);
  assert.ok(out.paths['/api/v3/-/bulk/products'].post.responses['202'], 'the typed 202 is published');
  assert.ok(out.components.schemas.BulkJobAccepted, 'supplement components are merged');
  assert.ok(!out.paths['/-/auth-context'], 'paths are prefixed');
  assert.ok(!out.paths['/api/v3/users/{identifier}/{path}'], 'review routes are not published');
  assert.notDeepEqual(out.servers, [{ url: '/api/v3' }], 'the relative server of a supplement is dropped');
  assert.match(result.report, /## Supplements/);
  // The baseline's own `review` routes (mirror link routes) are held too.
  assert.match(result.report, /Held for review \(\d+\)/);
  assert.match(result.report, /- `GET \/api\/v3\/users\/\{identifier\}\/\{path\}`/);
});

test('supplements: unclassified operations use prefixed keys; a prefix that contradicts servers fails', async () => {
  // visibility.yaml classifies the real accounts routes; this fixture starts without them.
  const dir = await workspace((spec, vis) => {
    for (const p of Object.keys(ACCOUNTS.paths)) delete vis.operations[`GET /api/v3${p}`];
  });
  await addSupplements(dir, { accounts: { doc: ACCOUNTS, pathPrefix: '/api/v3' } });
  const unclassified = await build(dir);
  assert.equal(unclassified.ok, false);
  assert.ok(unclassified.errors.some((e) => e.includes('"GET /api/v3/-/auth-context" is not in visibility.yaml')));

  await addSupplements(dir, { accounts: { doc: ACCOUNTS } });
  const wrongPrefix = await build(dir);
  assert.ok(wrongPrefix.drift.errors.some((e) => e.code === 'SUPPLEMENT_INVALID' && /pathPrefix/.test(e.detail)));
});

test('supplements: identical components dedupe, wording-only differences keep the baseline, shape differences block', async () => {
  const baselineError = upstream.components.schemas.Error;
  const docsOnly = { ...upstream.components.schemas.Pagination, description: 'Reworded.' };
  const doc = (schemas) => supplementDoc(BULK.paths, { ...BULK.components.schemas, ...schemas });
  const vis = withoutBaselineBulk({ 'POST /api/v3/-/bulk/products': 'public' });

  const dir = await workspace(vis);
  await addSupplements(dir, { 'product-bulks': { doc: doc({ Error: baselineError, Pagination: docsOnly }) } });
  const ok = await build(dir);
  assert.equal(ok.ok, true, ok.report);
  const [summary] = ok.supplements;
  assert.ok(summary.componentsDeduped.includes('schemas/Error'));
  assert.deepEqual(summary.componentsDocsOnly, ['schemas/Pagination']);

  await addSupplements(dir, { 'product-bulks': { doc: doc({ Error: { type: 'string' } }) } });
  const conflict = await build(dir);
  assert.equal(conflict.ok, false);
  assert.ok(conflict.drift.errors.some((e) => e.code === 'COMPONENT_CONFLICT' && e.id === 'product-bulks::schemas/Error'));

  await addSupplements(dir, {
    'product-bulks': { doc: doc({ Error: { type: 'string' } }), components: { 'schemas/Error': 'baseline' } },
  });
  assert.equal((await build(dir)).ok, true, 'the manifest can keep the baseline shape');
});

test('supplements: a manifest rename rewrites nested refs', async () => {
  const doc = supplementDoc(
    {
      '/api/v3/-/bulk/products': {
        post: {
          ...BULK.paths['/api/v3/-/bulk/products'].post,
          responses: {
            202: {
              description: 'Successful Response',
              content: {
                'application/json': {
                  schema: {
                    type: 'object',
                    properties: {
                      errors: { type: 'array', items: { anyOf: [{ $ref: '#/components/schemas/Error' }, { type: 'null' }] } },
                    },
                  },
                },
              },
            },
          },
        },
      },
    },
    { BulkBody: BULK.components.schemas.BulkBody, Error: { type: 'object', properties: { code: { type: 'integer' } } } },
  );
  const dir = await workspace(withoutBaselineBulk({ 'POST /api/v3/-/bulk/products': 'public' }));
  await addSupplements(dir, { 'product-bulks': { doc, components: { 'schemas/Error': 'rename:BulkError' } } });
  const result = await build(dir);
  assert.equal(result.ok, true, result.report);
  const out = await readJson(path.join(dir, 'openapi.json'));
  const schema = out.paths['/api/v3/-/bulk/products'].post.responses['202'].content['application/json'].schema;
  assert.equal(schema.properties.errors.items.anyOf[0].$ref, '#/components/schemas/BulkError');
  assert.deepEqual(out.components.schemas.BulkError.properties.code, { type: 'integer' });
});

test('supplements: an operation the baseline also has blocks until the manifest decides', async () => {
  const replacement = {
    ...upstream.paths['/api/v3/assets'].get,
    responses: { 200: { description: 'Supplement response', content: json('BulkJobAcceptedResponse') } },
  };
  const doc = supplementDoc({ '/api/v3/assets': { get: replacement } }, BULK.components.schemas);
  const dir = await workspace();

  await addSupplements(dir, { s: { doc } });
  const undeclared = await build(dir);
  assert.ok(undeclared.drift.errors.some((e) => e.code === 'SUPPLEMENT_CONFLICT' && e.id === 's::GET /api/v3/assets'));

  await addSupplements(dir, { s: { doc, operations: { 'GET /api/v3/assets': 'baseline' } } });
  const kept = await build(dir);
  assert.equal(kept.ok, true, kept.report);
  const keptOut = await readJson(path.join(dir, 'openapi.json'));
  assert.notEqual(keptOut.paths['/api/v3/assets'].get.responses['200'].description, 'Supplement response');

  await addSupplements(dir, { s: { doc, operations: { 'GET /api/v3/assets': 'supplement' } } });
  const replaced = await build(dir);
  assert.equal(replaced.ok, true, replaced.report);
  const out = await readJson(path.join(dir, 'openapi.json'));
  assert.equal(out.paths['/api/v3/assets'].get.responses['200'].description, 'Supplement response');
  assert.deepEqual(out.paths['/api/v3/assets'].get.tags, ['assets'], 'an overridden op still gets its resource tag');
  const lock = await readJson(path.join(dir, 'baseline.lock.json'));
  assert.ok(lock.supplements['s::GET /api/v3/assets'], 'the baseline contract is locked');
});

test('supplements: a baseline change under an override blocks until accepted', async () => {
  const replacement = { ...upstream.paths['/api/v3/assets'].get, description: 'Supplement text.' };
  replacement.responses = { 200: { description: 'ok', content: json('BulkJobAcceptedResponse') } };
  const doc = supplementDoc({ '/api/v3/assets': { get: replacement } }, BULK.components.schemas);
  const dir = await workspace();
  await addSupplements(dir, { s: { doc, operations: { 'GET /api/v3/assets': 'supplement' } } });
  assert.equal((await build(dir)).ok, true);

  const change = (spec) => {
    spec.paths['/api/v3/assets'].get.responses['418'] = { description: 'new upstream response' };
  };
  const changed = await rebuildWith(dir, change);
  assert.equal(changed.ok, false);
  assert.ok(changed.drift.errors.some((e) => e.code === 'SUPPLEMENT_BASELINE_CHANGED'));

  const accepted = await rebuildWith(dir, change, { accept: true });
  assert.equal(accepted.ok, true, accepted.report);
  assert.ok(accepted.drift.reviewed.some((e) => e.code === 'SUPPLEMENT_BASELINE_CHANGED'));
  assert.equal((await rebuildWith(dir, change)).ok, true, 'accepting records the new baseline');
});

test('supplements: an operation the baseline now ships unchanged is reported as redundant', async () => {
  const same = { ...structuredClone(upstream.paths['/api/v3/assets'].get), description: 'Only the wording differs.' };
  const doc = supplementDoc({ '/api/v3/assets': { get: same } }, structuredClone(upstream.components.schemas));
  const dir = await workspace();
  await addSupplements(dir, { s: { doc, operations: { 'GET /api/v3/assets': 'supplement' } } });
  const result = await build(dir);
  assert.equal(result.ok, true, result.report);
  assert.ok(result.warnings.some((w) => w.startsWith('SUPPLEMENT_REDUNDANT') && w.includes('GET /api/v3/assets')));
  assert.deepEqual(result.supplements[0].redundant, ['GET /api/v3/assets']);
});

test('supplements: without a manifest the baseline is used as is', async () => {
  const dir = await workspace();
  const { spec, errors, summary } = await loadUpstream({
    source: path.join(dir, 'upstream.json'),
    supplementsDir: path.join(dir, 'supplements'),
  });
  assert.deepEqual(spec, upstream);
  assert.deepEqual(errors, []);
  assert.deepEqual(summary, []);
});

test('path tags group bulk and accounts routes', () => {
  assert.equal(pathTag('/api/v3/-/bulk/products'), 'bulk');
  assert.equal(pathTag('/api/v3/-/bulk/-/jobs/{identifier}'), 'bulk');
  assert.equal(pathTag('/api/v3/-/{action}/-/jobs/{job_id}/cancel'), 'bulk');
  assert.equal(pathTag('/api/v3/-/auth-context'), 'accounts');
  assert.equal(pathTag('/api/v3/users'), 'accounts');
  assert.equal(pathTag('/api/v3/memberships/{identifier}'), 'accounts');
  assert.equal(pathTag('/api/v3/products'), undefined);
  assert.equal(pathTag('/api/v3/users-groups'), undefined);
});
