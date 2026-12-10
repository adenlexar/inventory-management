<!--
  Reference implementation: adapt it, don't paste it blindly.
  - Written as `export default { setup() }` so it drops into Options-API projects as-is.
    For a <script setup> project, move the setup body to the top level and use defineProps/defineEmits.
  - Fill `items` from the existing nav: same order, same label source (i18n keys stay i18n).
  - Icons are arrays of SVG path `d` strings from icons.md (24x24 viewBox, stroke-based).
  - The few UI strings here ("Main navigation", "Collapse", ...) are English placeholders:
    if the app uses i18n, add keys for them in every locale instead.

  Three responsive modes (keep the numbers in sync with the shell's CSS media queries):
    desktop (>= 1280px): full sidebar; the user can collapse it to an icon rail, and the choice is remembered.
    tablet  (768-1279px): always an icon rail; the toggle temporarily expands it OVER the content
                          (the content column doesn't move), closed by overlay click, Escape or navigation.
    mobile  (< 768px):    hidden off-canvas drawer, opened by the shell's top-bar menu button (`mobileOpen`).

  Emits `update:rail` (true when the sidebar's grid column should be rail width) so the shell can size its grid.
-->
<template>
  <div v-if="overlayVisible" class="sidebar-overlay" @click="closeTemporary" />
  <aside
    id="app-sidebar"
    :class="['sidebar', `mode-${mode}`, { rail: isRail, floating: mode === 'tablet' && tabletOpen, 'mobile-open': mode === 'mobile' && mobileOpen }]"
    aria-label="Main navigation"
  >
    <div class="sidebar-brand">
      <span class="brand-mark" aria-hidden="true">{{ brandInitial }}</span>
      <span class="brand-text">
        <strong>{{ brand }}</strong>
        <small v-if="tagline">{{ tagline }}</small>
      </span>
    </div>

    <nav class="sidebar-nav">
      <router-link
        v-for="item in items"
        :key="item.to"
        :to="item.to"
        :title="isRail ? item.label : null"
        class="nav-item"
        :active-class="item.exact ? '' : 'active'"
        exact-active-class="active"
      >
        <svg class="nav-icon" viewBox="0 0 24 24" aria-hidden="true">
          <path v-for="d in item.icon" :key="d" :d="d" />
        </svg>
        <span class="nav-label">{{ item.label }}</span>
      </router-link>
    </nav>

    <button
      v-if="mode !== 'mobile'"
      type="button"
      class="collapse-toggle"
      :aria-expanded="String(!isRail)"
      aria-controls="app-sidebar"
      :aria-label="isRail ? 'Expand sidebar' : 'Collapse sidebar'"
      @click="toggle"
    >
      <svg class="nav-icon" viewBox="0 0 24 24" aria-hidden="true">
        <path :d="isRail ? 'M9 6l6 6-6 6' : 'M15 6l-6 6 6 6'" />
      </svg>
      <span class="nav-label">Collapse</span>
    </button>
  </aside>
</template>

<script>
import { ref, computed, watch, onMounted, onBeforeUnmount } from 'vue'
import { useRoute } from 'vue-router'

const DESKTOP_MIN = 1280
const MOBILE_MAX = 767
const STORAGE_KEY = 'sidebar-collapsed'

export default {
  name: 'AppSidebar',
  props: {
    brand: { type: String, required: true },
    tagline: { type: String, default: '' },
    // [{ to: '/', label: 'Overview', icon: ['M3 ...'], exact: true }]
    items: { type: Array, required: true },
    mobileOpen: { type: Boolean, default: false }
  },
  emits: ['close-mobile', 'update:rail'],
  setup(props, { emit }) {
    const mqDesktop = window.matchMedia(`(min-width: ${DESKTOP_MIN}px)`)
    const mqMobile = window.matchMedia(`(max-width: ${MOBILE_MAX}px)`)
    const readMode = () => (mqMobile.matches ? 'mobile' : mqDesktop.matches ? 'desktop' : 'tablet')

    const mode = ref(readMode())
    const collapsed = ref(localStorage.getItem(STORAGE_KEY) === '1') // desktop preference only
    const tabletOpen = ref(false) // tablet: temporarily expanded over the content

    const isRail = computed(() =>
      mode.value === 'desktop' ? collapsed.value : mode.value === 'tablet' ? !tabletOpen.value : false
    )
    // The grid column is rail-width on tablet even while the sidebar floats open, so content never jumps
    const columnIsRail = computed(() => mode.value === 'tablet' || (mode.value === 'desktop' && collapsed.value))
    const overlayVisible = computed(() =>
      (mode.value === 'tablet' && tabletOpen.value) || (mode.value === 'mobile' && props.mobileOpen)
    )

    const toggle = () => {
      if (mode.value === 'desktop') collapsed.value = !collapsed.value
      else tabletOpen.value = !tabletOpen.value
    }
    const closeTemporary = () => {
      tabletOpen.value = false
      emit('close-mobile')
    }

    watch(collapsed, (v) => localStorage.setItem(STORAGE_KEY, v ? '1' : '0'))
    // Emitting during setup is intended: the shell needs the right column width on first paint
    watch(columnIsRail, (v) => emit('update:rail', v), { immediate: true })

    const route = useRoute()
    watch(() => route.fullPath, closeTemporary)

    const onViewportChange = () => {
      mode.value = readMode()
      closeTemporary()
    }
    const onKey = (e) => { if (e.key === 'Escape' && overlayVisible.value) closeTemporary() }
    onMounted(() => {
      mqDesktop.addEventListener('change', onViewportChange)
      mqMobile.addEventListener('change', onViewportChange)
      document.addEventListener('keydown', onKey)
    })
    onBeforeUnmount(() => {
      mqDesktop.removeEventListener('change', onViewportChange)
      mqMobile.removeEventListener('change', onViewportChange)
      document.removeEventListener('keydown', onKey)
    })

    const brandInitial = computed(() => props.brand.charAt(0).toUpperCase())

    return { mode, isRail, tabletOpen, overlayVisible, toggle, closeTemporary, brandInitial }
  }
}
</script>

<style scoped>
.sidebar {
  position: sticky;
  top: 0;
  height: 100vh;
  display: flex;
  flex-direction: column;
  width: var(--sidebar-width);
  background: var(--sidebar-bg);
  border-right: 1px solid var(--sidebar-border);
  padding: var(--space-4) var(--space-3);
  transition: width var(--transition-fast), transform var(--transition-fast);
  overflow-y: auto;
  overflow-x: hidden;
}
.sidebar.rail { width: var(--sidebar-width-collapsed); }

/* Tablet, expanded: float over the content instead of widening the grid column */
.sidebar.floating {
  position: fixed;
  inset: 0 auto 0 0;
  z-index: 50;
  box-shadow: 8px 0 24px rgba(15, 23, 42, 0.25);
}

/* Mobile: off-canvas drawer */
.sidebar.mode-mobile {
  position: fixed;
  inset: 0 auto 0 0;
  z-index: 50;
  transform: translateX(-100%);
}
.sidebar.mode-mobile.mobile-open { transform: none; }

.sidebar-overlay {
  position: fixed;
  inset: 0;
  z-index: 40;
  background: rgba(15, 23, 42, 0.5);
}

.sidebar-brand {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: var(--space-2) var(--space-2) var(--space-6);
  color: #fff;
  min-height: 48px;
}
.brand-mark {
  flex: none;
  display: grid;
  place-items: center;
  width: 32px;
  height: 32px;
  border-radius: var(--radius-md);
  background: var(--color-primary);
  font-weight: 700;
}
.brand-text { display: flex; flex-direction: column; line-height: var(--leading-tight); white-space: nowrap; }
.brand-text strong { font-size: var(--text-base); }
.brand-text small { font-size: var(--text-xs); color: var(--sidebar-text); }

.sidebar-nav { display: flex; flex-direction: column; gap: var(--space-1); flex: 1; }

.nav-item,
.collapse-toggle {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: var(--space-2) var(--space-3);
  min-height: 40px;
  border-radius: var(--radius-md);
  color: var(--sidebar-text);
  text-decoration: none;
  font-size: var(--text-sm);
  font-weight: 500;
  white-space: nowrap;
  transition: background var(--transition-fast), color var(--transition-fast);
}
.nav-item:hover,
.collapse-toggle:hover { background: var(--sidebar-item-hover-bg); color: var(--sidebar-text-hover); }
.nav-item.active { background: var(--sidebar-item-active-bg); color: var(--sidebar-item-active-text); }
.nav-item:focus-visible,
.collapse-toggle:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }

.collapse-toggle {
  margin-top: var(--space-4);
  background: none;
  border: 0;
  cursor: pointer;
  font: inherit;
  font-size: var(--text-sm);
}

.nav-icon {
  flex: none;
  width: 20px;
  height: 20px;
  fill: none;
  stroke: currentColor;
  stroke-width: 1.75;
  stroke-linecap: round;
  stroke-linejoin: round;
}

/* Rail: hide labels visually but keep them for screen readers */
.sidebar.rail .nav-label,
.sidebar.rail .brand-text {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip: rect(0 0 0 0);
  white-space: nowrap;
}
.sidebar.rail .nav-item,
.sidebar.rail .collapse-toggle,
.sidebar.rail .sidebar-brand { justify-content: center; }
</style>
