// Step 2: mechanical normalization of the raw FastAPI export.
//
// Every operation is tagged ["v3", "<resource>"] (since the 2026-10-19 spec,
// ["v3", "api-v3", "<resource>"]). fumadocs-openapi groups pages by the FIRST
// tag, so the export as-is would file every endpoint under one "v3" group.
// Drop the version markers and flatten the resource name
// ("product-categories" -> "productcategories") so it matches the folder names
// under content/docs/reference/v3/.
//
// Some routes are grouped by path instead (PATH_TAGS): the bulk routes are
// tagged with the resource they act on ("products") or with two tags
// ("bulk-jobs", "jobs"), and GET /-/auth-context carries only "v3". Grouping
// them by path also keeps the nav stable when a route moves between the
// baseline spec and a supplement (supplements.mjs), whatever each export tags it.
// Since the 2026-12-03 spec the link routes (`/<entity>/{id}/-/link/...`) carry
// only "v3" too; each goes with the resource its path starts from, and the family
// attribute links keep their own group.
//
// TAG_ALIASES keeps a group's folder and URLs when Plytix renames its tag: the
// 2026-12-03 spec moved /product-attributes to /product-attribute-definitions
// (tag "product-attribute-definitions"), and the pages stay under
// /reference/v3/product-attributes/.
//
// Runs before the overlays so they always see the final tag names, and so this
// step can never overwrite a value an overlay set.

import { operations } from './util.mjs';

export const normalizeTag = (tag) => tag.replace(/-/g, '');

const VERSION_TAGS = new Set(['v3', 'api-v3']);

export const TAG_ALIASES = {
  productattributedefinitions: 'productattributes',
};

// First match wins. Tags must also be listed in overlays/20-meta.yaml (nav order)
// and in TAG_ICONS / TAG_LABELS in scripts/generate-docs.mjs.
export const PATH_TAGS = [
  [/^\/api\/v3\/-\/(bulk|\{action\})\//, 'bulk'],
  [/^\/api\/v3\/(-\/auth-context|users|memberships)(\/|$)/, 'accounts'],
  [/^\/api\/v3\/[^/]+\/\{[^}]+\}\/-\/link\/product-family-attributes\//, 'familyattributes'],
  [/^\/api\/v3\/products\/\{[^}]+\}\/-\/link\//, 'products'],
  [/^\/api\/v3\/product-categories\/\{[^}]+\}\/-\/link\//, 'productcategories'],
  [/^\/api\/v3\/product-attribute-groups\/\{[^}]+\}\/-\/link\//, 'productattributegroups'],
  [/^\/api\/v3\/product-attribute-definitions\/\{[^}]+\}\/-\/link\//, 'productattributes'],
  [/^\/api\/v3\/product-relationship-types\/\{[^}]+\}\/-\/link\//, 'productrelationshiptypes'],
];

export const pathTag = (routePath) => PATH_TAGS.find(([re]) => re.test(routePath))?.[1];

export function normalizeSpec(spec) {
  const tagsInOrder = [];
  for (const { path: routePath, op } of operations(spec)) {
    const byPath = pathTag(routePath);
    const resourceTags = byPath
      ? [byPath]
      : (op.tags ?? []).filter((t) => !VERSION_TAGS.has(t)).map(normalizeTag).map((t) => TAG_ALIASES[t] ?? t);
    if (resourceTags.length === 0) continue;
    op.tags = resourceTags;
    if (!tagsInOrder.includes(resourceTags[0])) tagsInOrder.push(resourceTags[0]);
  }
  return { tagsInOrder };
}
