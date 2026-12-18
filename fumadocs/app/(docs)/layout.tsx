import { source } from '@/lib/source';
import { mcpRoute, v3Published } from '@/lib/shared';
import { DocsLayout } from 'fumadocs-ui/layouts/notebook';
import { getLayoutTabs, type LayoutTab } from 'fumadocs-ui/layouts/shared';
import type * as PageTree from 'fumadocs-core/page-tree';
import { baseOptions } from '@/lib/layout.shared';
import { SidebarBanner } from '@/components/sidebar-banner';
import { SidebarAutoScroll } from '@/components/sidebar-auto-scroll';
import { SidebarVersionAccordion } from '@/components/sidebar-version-accordion';
import { SiteFooter } from '@/components/site-footer';
import { BotRegular } from '@/components/icons';

function transformTab(option: LayoutTab): LayoutTab {
  // The "API Reference" tab's own landing page is just plumbing (it
  // gives the reference folder a resolvable url so this tab exists
  // and stays active across every /reference/** page). Send
  // clicks straight to the published version's overview instead of
  // that landing page (V1 and V2 while V3 is hidden, see hiddenContent).
  // The versions themselves are folders in that tab's sidebar.
  if (option.url === '/reference') {
    option = {
      ...option,
      url: v3Published ? '/reference/v3' : '/reference/v1-v2/api-v1-v2-reference',
    };
  }
  // Navbar tabs render only the title, so fold the folder's icon into it.
  // The icon is dropped from the option itself to avoid a duplicate in the
  // mobile tab dropdown, which renders icon + title.
  return {
    ...option,
    icon: undefined,
    title: (
      <span className="inline-flex items-center gap-2 [&_svg]:size-4">
        {option.icon}
        {option.title}
      </span>
    ),
  };
}

/** Every page url inside a page-tree folder, at any depth. */
function getFolderUrls(folder: PageTree.Folder, urls: string[] = []): string[] {
  if (folder.index) urls.push(folder.index.url);
  for (const child of folder.children) {
    if (child.type === 'page' && !child.external) urls.push(child.url);
    if (child.type === 'folder') getFolderUrls(child, urls);
  }
  return urls;
}

const isMcpUrl = (url: string) => url.startsWith(`${mcpRoute}/`);

/**
 * Header tabs: Guides, API Reference, and MCP, as on main.
 *
 * The Plytix MCP section (guides/mcp, served at /mcp) gets its own "MCP" tab.
 * It's a nested folder inside Guides, and Fumadocs only makes tabs out of root
 * folders. A folder tab also links to the current page while its folder is
 * active, so on /mcp/** a Guides folder tab would point back at the MCP page.
 * Every tab is therefore a plain link with a fixed url, active on an explicit
 * set of urls: its folder's pages, minus the MCP pages for Guides. When the MCP
 * section is all its root folder publishes, that folder gets no tab of its own.
 */
function getTabs(tree: PageTree.Root): LayoutTab[] {
  const folderUrls = new Map<PageTree.Folder, string[]>();
  for (const node of tree.children) {
    if (node.type === 'folder' && node.root) folderUrls.set(node, getFolderUrls(node));
  }
  const mcpUrls = [...folderUrls.values()].flat().filter(isMcpUrl);
  const tabs: LayoutTab[] = [];
  for (const tab of getLayoutTabs(tree, { transform: transformTab })) {
    const urls = (tab.$folder && folderUrls.get(tab.$folder as PageTree.Folder)) || [];
    const own = urls.filter((url) => !isMcpUrl(url));
    if (tab.$folder && own.length === 0) continue;
    tabs.push(tab.$folder ? { ...tab, $folder: undefined, urls: new Set(own) } : tab);
  }
  if (mcpUrls.length > 0) {
    // Same Bot icon as the Plytix MCP folder (guides/mcp/meta.json).
    tabs.push(transformTab({ title: 'MCP', icon: <BotRegular />, url: `${mcpRoute}/overview`, urls: new Set(mcpUrls) }));
  }
  return tabs;
}

// Shared by /docs (guides) and /reference (API reference), so moving between
// them keeps the same layout instance.
export default function Layout({ children }: { children: React.ReactNode }) {
  const { nav, ...base } = baseOptions();
  const tree = source.getPageTree();

  return (
    <>
      <DocsLayout
        tree={tree}
        tabMode="navbar"
        nav={{ ...nav, mode: 'top' }}
        sidebar={{ banner: SidebarBanner, collapsible: false }}
        tabs={getTabs(tree)}
        {...base}
      >
        <SidebarAutoScroll />
        <SidebarVersionAccordion />
        {children}
      </DocsLayout>
      <SiteFooter />
    </>
  );
}
