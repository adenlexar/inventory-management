---
name: saas-sidebar-redesign
description: Redesign a Vue 3 app's UI into a modern SaaS-style layout - a collapsible dark vertical sidebar on the left (with inline SVG icons, an icons-only rail on tablets and a drawer on phones) replacing the top navigation bar, a light content area, a consistent spacing/type scale driven by CSS design tokens, and a polished, professional finish - without changing app behavior. Use this whenever the user wants to modernize, restyle, refresh or "make professional" a Vue 3 / vue-router frontend, move navigation from a top bar or tabs into a side nav/sidebar/left menu, make an app look like a SaaS dashboard or admin panel, or fix inconsistent spacing and padding across Vue pages, even if they don't say "sidebar" or "redesign".
---

# SaaS sidebar redesign for Vue 3

Turn a Vue 3 + vue-router app with a top nav into a dashboard-style app shell: dark collapsible sidebar on the left, light content area on the right, one spacing and type scale everywhere. This is a **visual** change. Every route, link, filter, menu, modal and translation that worked before must still work afterwards, so treat the app's logic as read-only and change only markup structure and styles.

## Workflow

### 1. Survey before touching anything

Read enough to answer these, because each one changes the plan:

- **Project rules.** Read `CLAUDE.md` / `README` / design docs. Projects often state design rules (palette, "no emojis", fonts) or delegation rules (for example "all `.vue` edits go through a specific agent"). Those rules beat this skill's defaults: map a documented palette into the tokens rather than replacing it, and follow any delegation rule.
- **App shell.** Usually `src/App.vue`, sometimes a `layouts/` component. Note everything in the header besides links: brand/logo, language switcher, profile/user menu, notifications, search, global filter bars. All of it needs a new home.
- **Routes vs. nav links.** Compare the router config (`src/router/*` or `main.js`) with the links in the nav. Keep the existing nav's items, order and label source (i18n keys like `t('nav.x')` stay i18n keys, and a hard-coded label stays as it is). Don't add routes the nav didn't link to, but mention any you find in the final report.
- **Where styles live.** Find the global stylesheet (often an unscoped `<style>` in `App.vue`, or `main.css` / `style.css`). Then grep the views' **scoped** styles for redeclared shared classes (`.card`, `.page-header`, `table`, `th`, `td`, stat cards, buttons). Views that redefine these are the usual reason spacing is inconsistent. Fixing only the global file leaves them out of step.
- **Component style.** Match what the project uses (`<script setup>` vs `setup()` returning an object vs Options API) in any component you add.

### 2. Add design tokens

Add the token block from `references/tokens.css` to the global stylesheet's `:root`. It defines spacing (4px base), radii, shadows, type scale, sidebar widths and colors. If the project documents its own palette, put those values into the token names rather than introducing new hues. Status colors (success/warning/danger/info) must keep their meaning.

Then convert the global styles to use tokens: `padding: 1.5rem` becomes `var(--space-6)`, and so on. Tokens are what make the spacing consistent, because once pages pull from one scale, gaps stop drifting.

### 3. Build the sidebar component

Map each nav item to the closest icon in `references/icons.md` by meaning (for example Finance or Billing to `finance`, Analytics or Forecast to `forecast`), and use `generic` when nothing fits.

Create `src/components/AppSidebar.vue` (or follow the project's naming), adapting `references/AppSidebar.vue`. It must provide:

- The brand at the top, then nav items. Each item is a `router-link` with an inline SVG icon and a label. Take icons from `references/icons.md`, and don't add an icon library or any other dependency.
- Active state from `router-link` (`exact-active-class` for `/`, `active-class` for the rest), so nested routes still highlight their parent and `aria-current="page"` is set automatically.
- **Three modes by screen width.** Each width gets the most navigation it can afford without crowding the content:

  | Width | Sidebar | Toggle button |
  |---|---|---|
  | Desktop, 1280px and up | Full width with labels | Collapses it to an icon-only rail. The choice is remembered in `localStorage`. |
  | Tablet, 768-1279px | Always an icon-only rail | Expands it temporarily, floating **over** the content with a dimmed overlay, so the page doesn't reflow. Overlay click, Escape and navigation close it. |
  | Phone, below 768px | Hidden off-canvas drawer | None. A menu button in the top bar opens it, and the same three actions close it. |

  The reference handles all three with `matchMedia`. Its breakpoints must match the shell's CSS media queries.
- In rail mode, labels are visually hidden but stay available to screen readers, and each link gets a `title` tooltip. The toggle has `aria-expanded` and `aria-label`.
- A visible `:focus-visible` ring. Keyboard users rely on it, and a dark background swallows the browser default.
- Sidebar UI strings ("Collapse", the nav's `aria-label`) go through the app's i18n if it has one, with keys in every locale.

### 4. Restructure the shell

Build the shell from `references/shell.md`, which has the markup and grid CSS. Three details there are easy to get wrong:
- **Use `minmax(0, 1fr)`, not `1fr`, for the content track.** A plain `1fr` track grows to fit wide tables and charts, so the page scrolls sideways.
- **Pin the content column with `grid-column: 2`**, or `1` below 768px. The sidebar goes `position: fixed` when it floats on tablet or is a drawer on phone, which takes it out of the grid. An auto-placed content column would then slide under it.
- **Drive the rail column from the sidebar's `update:rail` event alone.** The sidebar already reports rail mode for tablets, so the shell needs no tablet media query.

The right column holds a slim, sticky **top bar** and then `<main>`.

You may add new shell state: the nav item list, sidebar and drawer state. That is layout plumbing. "Don't change logic" protects the app's data, API calls and behavior, not the shell's own wiring.

Move header utilities (language switcher, profile menu, notifications) into the right end of the top bar. On its left goes the menu button (the `menu` icon), shown below 768px only, which opens the drawer. Don't put the page title in the top bar if the views already render their own headings, or every page shows it twice. Check the top bar at 390px: language and profile widgets often carry text labels that overflow there. Hide those labels below about 600px and keep the icons or avatars. A global filter bar goes directly under the top bar, inside the content column. Re-wire every event and prop exactly as before: if the old header had `@show-tasks="..."`, the moved component keeps it. Modals stay mounted where they were.

Give `<main>` the page padding (`var(--space-8)` on desktop, `var(--space-4)` on mobile) and a sensible max width for reading comfort (about 1440px).

### 5. Normalize the pages

Go through each view:

- Make page headers, cards, tables, stat grids and buttons use the shared tokens and the shared global classes.
- Delete scoped redeclarations that only duplicate or fight the global ones. Keep scoped rules that are genuinely page-specific, such as a chart's geometry.
- Use one vertical rhythm: `--space-6` between sections and `--space-4` inside cards.
- Watch for fixed multi-column grids (for example `grid-template-columns: 1fr 1fr` or a fixed px width). They make phones scroll sideways. Collapse them to one column below 1024px, and let wide tables scroll inside their `.table-container` rather than widening the page. Fixed-geometry charts (for example 12 bars in a flex row) need the same treatment: wrap them in a container with `overflow-x: auto`.
- Leave `<script>` blocks, data flow, `v-if`/`v-for` logic, keys, and i18n calls untouched. If a template change seems to need a logic change, it's out of scope: note it in the report instead.

Polish that reads as "professional": a slightly tinted app background with white cards, 1px borders plus a soft shadow (not heavy shadows), tabular numbers for figures (`font-variant-numeric: tabular-nums`), sticky table headers where tables scroll, and hover states that change color rather than size. Keep motion subtle (about 150ms) and respect `prefers-reduced-motion`.

### 6. Verify

- Run the project's build (for example `npm run build`) and fix every error and new warning.
- With the dev server running, visit **every route** in a browser (Playwright MCP if available) at three widths: about 1440px, 1024px and 390px. Check that:
  - the sidebar highlights the right item;
  - **desktop:** collapse works, and the setting survives a page reload;
  - **tablet:** the rail shows, the toggle floats the full sidebar over the content without moving it, and overlay click, Escape and navigation close it;
  - **phone:** the drawer opens from the menu button and closes the same three ways;
  - the header utilities still open their menus and modals;
  - there is no sideways scrolling: `document.documentElement.scrollWidth <= innerWidth` on every route at 390px;
  - there are no new console errors.
- Navigate by clicking sidebar links, or wait for page content to render before taking screenshots. A dev server can paint a blank page for a second or two after a hard URL change.
- After toggling the sidebar, check class names (`rail`, `floating`, `mobile-open`) rather than measured widths. CSS transitions may not have finished in a headless browser.
- If the rendered styles don't match the file on disk, the dev server is probably serving a cached style module, which happens when a component at the same path existed before. Touch or re-save the file and reload.
- Take the final screenshots after the last CSS change, so they show what you're handing over.
- Take one desktop screenshot per page, plus one each of the tablet rail, the tablet expanded state, and the phone drawer, so the user can judge the result.

### 7. Report

Tell the user:
- what changed structurally (the new component and the shell layout),
- which views you normalized,
- any scoped overrides you kept and why,
- routes that exist but aren't in the nav,
- anything you noticed but deliberately left alone.

Point them to the screenshots.

## Boundaries

- No new runtime dependencies, including UI kits, icon packs and CSS frameworks. Plain CSS with tokens is enough, and it keeps the diff reviewable.
- Don't rename routes, change URLs, or alter API calls, stores or composables.
- Don't translate or reword labels. Text changes are product decisions, not styling.
- Make edits with an exact-match edit tool, not scripts that assume `\n` line endings. Windows checkouts often use CRLF, and a regex replace written for `\n` can silently match nothing.
