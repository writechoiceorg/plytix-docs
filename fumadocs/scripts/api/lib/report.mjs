// Renders the build result as Markdown: reports/api-drift.md, the console, and
// the GitHub job summary.

const truncate = (v, n = 300) => {
  const s = typeof v === 'string' ? v : JSON.stringify(v);
  return s.length > n ? `${s.slice(0, n)}…` : s;
};

const HOW_TO_FIX = {
  ZERO_MATCH:
    'The endpoint, parameter or schema an overlay edits is gone, renamed, or no longer public. Find its new name in the upstream spec and update the target (move the content with it), or delete the action if the thing really went away.',
  MULTI_MATCH: 'A single-node target now matches several nodes. Make the target more specific.',
  REDUNDANT_FIX:
    'Upstream now declares something a fix in 00-fixes.yaml adds. Plytix fixed it: delete the fix and mark its question answered in overlays/QUESTIONS.md.',
  TYPE_CHANGED:
    'The type of an edited node changed upstream. Check our description and examples still hold, then run `npm run api:accept`.',
  UPSTREAM_CHANGED:
    'Upstream changed a field we override. Maybe Plytix fixed what we patched: compare the new upstream value with ours, keep or drop our override, then run `npm run api:accept`.',
  SUPPLEMENT_INVALID:
    'A supplement in upstream/supplements/ could not be merged. Fix the file or its entry in manifest.yaml (file name, pathPrefix).',
  SUPPLEMENT_CONFLICT:
    'The baseline spec now has an operation a supplement also defines. Compare the two; set the operation to `supplement` (ours wins) or `baseline` in upstream/supplements/manifest.yaml, or remove it from the supplement if the baseline caught up.',
  COMPONENT_CONFLICT:
    'A supplement defines a component with the same name as the baseline but a different shape. Set it to `baseline` or `rename:<NewName>` in upstream/supplements/manifest.yaml after checking which shape the supplement operations need.',
  SUPPLEMENT_BASELINE_CHANGED:
    'The baseline changed an operation a supplement replaces. Check whether the baseline now has what the supplement adds (then drop the supplement) and run `npm run api:accept` to keep the override.',
};

const list = (items) => (items.length ? items.map((i) => `\`${i}\``).join(', ') : 'none');

function renderSupplements(result) {
  const held = result.filter?.excluded?.review ?? [];
  if (!result.supplements?.length && !held.length) return [];
  const lines = ['## Supplements', ''];
  for (const s of result.supplements ?? []) {
    lines.push(
      `### ${s.name} (\`upstream/supplements/${s.file}\`${s.sha256 ? `, sha256 ${s.sha256.slice(0, 12)}` : ''})`,
      '',
      ...(s.why ? [s.why, ''] : []),
      `- Operations added: ${list(s.added)}`,
      `- Operations replacing the baseline's: ${list(s.overridden)}`,
      `- Baseline operations kept over the supplement's: ${list(s.kept)}`,
      `- Same contract as the baseline (remove from the supplement): ${list(s.redundant)}`,
      `- Components added: ${s.componentsAdded.length}; identical to the baseline's: ${s.componentsDeduped.length}; differing only in wording (baseline's kept): ${list(s.componentsDocsOnly)}; renamed: ${list(s.componentsRenamed)}`,
      '',
    );
  }
  if (held.length) {
    lines.push(`### Held for review (${held.length})`, '', 'Marked `review` in visibility.yaml: not published until Plytix decides.', '', ...held.map((k) => `- \`${k}\``), '');
  }
  return lines;
}

export function renderReport(result, { source }) {
  const { drift, filter, coverage } = result;
  const blocking = [...result.errors, ...(drift?.errors ?? [])];
  const lines = [
    '# V3 spec build report',
    '',
    `Source: \`${source}\` · Result: **${result.ok ? 'PASS' : 'FAIL'}**${blocking.length ? ` (${blocking.length} blocking)` : ''}`,
    '',
  ];

  if (filter) {
    const excluded = Object.entries(filter.excluded).map(([k, v]) => `${v.length} ${k}`).join(', ');
    lines.push(
      `Visibility: ${filter.kept.length} public operations published; excluded ${excluded || 'none'}; ${filter.unclassified.length} unclassified. Pruned ${filter.pruned.length} unreachable components.`,
      '',
    );
  }
  if (coverage) {
    const t = coverage.totals;
    lines.push(
      `Coverage: ${t.edited}/${t.operations} operations edited, ${t.description}/${t.operations} described, ${t.cleanOperationId}/${t.operations} clean operationIds, ${t.paramsDescribed}/${t.paramsTotal} params described, ${t.responsesWithExamples}/${t.responsesTotal} responses with examples. Details: \`reports/api-coverage.md\`.`,
      '',
    );
  }

  lines.push(...renderSupplements(result));

  if (drift?.errors.length) {
    lines.push('## Drift (blocking)', '');
    const byCode = Object.groupBy(drift.errors, (e) => e.code);
    for (const [code, items] of Object.entries(byCode)) {
      lines.push(`### ${code} (${items.length})`, '', HOW_TO_FIX[code], '');
      for (const e of items) {
        if (code === 'UPSTREAM_CHANGED') {
          lines.push(`- \`${e.id}\` at \`${e.node}\` field \`${e.field}\``, `  - was: ${truncate(e.was)}`, `  - now: ${truncate(e.now)}`);
        } else {
          lines.push(`- \`${e.id}\`${e.node ? ` at \`${e.node}\`` : ''}: ${e.detail}`);
        }
      }
      lines.push('');
    }
  }
  if (result.errors.length) {
    lines.push('## Other blocking errors', '', ...result.errors.map((e) => `- ${e}`), '');
  }
  if (drift?.reviewed.length) {
    lines.push('## Accepted upstream changes (this run)', '');
    for (const e of drift.reviewed) lines.push(`- ${e.code} \`${e.id}\`${e.field ? ` field \`${e.field}\`` : ''}`);
    lines.push('');
  }
  if (result.warnings.length) {
    lines.push(`## Warnings (${result.warnings.length})`, '', ...result.warnings.slice(0, 50).map((w) => `- ${w}`));
    if (result.warnings.length > 50) lines.push(`- …and ${result.warnings.length - 50} more`);
    lines.push('');
  }
  if (result.notices.length) {
    lines.push(`## Notices (${result.notices.length})`, '', ...result.notices.slice(0, 100).map((n) => `- ${n}`));
    if (result.notices.length > 100) lines.push(`- …and ${result.notices.length - 100} more`);
    lines.push('');
  }
  return lines.join('\n');
}
