# App shell: grid and top bar

How `App.vue` (or the layout component) hosts `AppSidebar.vue`. Adapt the class names and component style to the project.

## Markup

```vue
<div :class="['app-shell', { 'sidebar-rail': sidebarRail }]">
  <AppSidebar
    :brand="t('nav.companyName')"
    :items="navItems"
    :mobile-open="mobileNavOpen"
    @update:rail="sidebarRail = $event"
    @close-mobile="mobileNavOpen = false"
  />
  <div class="app-content">
    <header class="topbar">
      <button
        type="button"
        class="topbar-menu"
        aria-controls="app-sidebar"
        :aria-expanded="String(mobileNavOpen)"
        aria-label="Open menu"
        @click="mobileNavOpen = true"
      >
        <svg viewBox="0 0 24 24" aria-hidden="true"><path v-for="d in icons.menu" :key="d" :d="d" /></svg>
      </button>
      <div class="topbar-spacer" />
      <!-- moved header utilities, with every prop and event kept, e.g. -->
      <LanguageSwitcher />
      <ProfileMenu @show-tasks="showTasks = true" />
    </header>
    <!-- a global filter bar, if the app has one, goes here -->
    <main class="main-content"><router-view /></main>
  </div>
  <!-- modals stay where they were -->
</div>
```

`sidebarRail` and `mobileNavOpen` are new `ref(false)`s, and `navItems` is the old nav's links plus icons. That is shell plumbing, which the skill allows.

If the views already render their own page heading (most do), don't repeat the page title in the top bar, or every page will show it twice. Leave the left side for the menu button, or show a breadcrumb only if the app already has one.

## CSS

```css
.app-shell {
  display: grid;
  /* minmax(0, 1fr): a plain 1fr track grows to fit wide tables and charts instead of letting them scroll */
  grid-template-columns: var(--sidebar-width) minmax(0, 1fr);
  min-height: 100vh;
  background: var(--color-bg);
}
/* The sidebar emits rail=true on tablet and when collapsed on desktop, so no media query is needed for the rail */
.app-shell.sidebar-rail { grid-template-columns: var(--sidebar-width-collapsed) minmax(0, 1fr); }

/* Pin the content column: the sidebar becomes position:fixed (tablet expanded, phone drawer) and leaves
   the grid flow, and an auto-placed content column would then slide into column 1 under it */
.app-content { grid-column: 2; min-width: 0; display: flex; flex-direction: column; }

.topbar {
  position: sticky;
  top: 0;
  z-index: 30; /* below the sidebar overlay (40) and the sidebar itself (50) */
  display: flex;
  align-items: center;
  gap: var(--space-3);
  height: var(--topbar-height);
  padding: 0 var(--space-8);
  background: var(--color-surface);
  border-bottom: 1px solid var(--color-border);
}
.topbar-spacer { flex: 1; }
.topbar-menu { display: none; }

.main-content {
  width: 100%;
  max-width: var(--content-max-width);
  margin: 0 auto;
  padding: var(--space-8);
}

/* Keep 767 in sync with MOBILE_MAX in AppSidebar.vue */
@media (max-width: 767px) {
  .app-shell,
  .app-shell.sidebar-rail { grid-template-columns: minmax(0, 1fr); }
  .app-content { grid-column: 1; }
  .topbar { padding: 0 var(--space-4); }
  .topbar-menu { display: inline-grid; place-items: center; /* plus button reset and a 40px hit area */ }
  .main-content { padding: var(--space-4); }
}
```
