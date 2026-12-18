import type { LoaderPlugin } from 'fumadocs-core/source';
import type * as PageTree from 'fumadocs-core/page-tree';
import { mcpRoute } from './shared';

type Node = PageTree.Node;

/** Whether a folder holds only Plytix MCP pages (served under /mcp). */
function isMcpFolder(node: Node): node is PageTree.Folder {
  if (node.type !== 'folder') return false;
  const urls = [
    ...(node.index ? [node.index.url] : []),
    ...node.children.filter((child) => child.type === 'page').map((page) => page.url),
  ];
  return urls.length > 0 && urls.every((url) => url.startsWith(`${mcpRoute}/`));
}

/**
 * Gives the Plytix MCP its own section, with its own header tab and sidebar.
 *
 * The MCP content lives in content/docs/guides/mcp (served at /mcp, see
 * `sections` in lib/shared.ts), so Fumadocs nests it in the Guides folder. This
 * moves that folder out of Guides, with the separator right above it ("AI
 * assistants"), to the top level of the page tree as a root folder after the
 * other sections. The Guides sidebar then lists only the API guides, and the
 * MCP pages show only the MCP sidebar. guides/meta.json still lists `mcp`, so
 * without this plugin the section falls back into Guides.
 */
export function mcpSectionPlugin(): LoaderPlugin {
  return {
    name: 'plytix:mcp-section',
    transformPageTree: {
      root(root) {
        const moved: PageTree.Folder[] = [];
        for (const section of root.children) {
          if (section.type !== 'folder') continue;
          const index = section.children.findIndex(isMcpFolder);
          if (index === -1) continue;
          const folder = section.children[index] as PageTree.Folder;
          const start = index > 0 && section.children[index - 1].type === 'separator' ? index - 1 : index;
          section.children.splice(start, index - start + 1);
          moved.push({ ...folder, root: true });
        }
        // A section left with no pages (Guides, when only MCP is published) is dropped.
        const hasPages = (node: Node): boolean =>
          node.type === 'page' || (node.type === 'folder' && (!!node.index || node.children.some(hasPages)));
        root.children = root.children.filter((node) => node.type !== 'folder' || hasPages(node));
        root.children.push(...moved);
        return root;
      },
    },
  };
}
