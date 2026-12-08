# Sidebar shell patterns

Contents: layout skeleton, nav group markup, icon rules, CSS, narrow screens, migration notes.

## Layout skeleton

Keep the root component's existing script. Replace only the template structure and styles. Data-driven nav keeps the template short and makes adding a route a one-line change.

```vue
<template>
  <div class="app-shell">
    <aside class="sidebar">
      <div class="sidebar-brand">
        <!-- existing logo / product name, translated as before -->
      </div>

      <nav class="sidebar-nav" aria-label="Main">
        <div v-for="group in navGroups" :key="group.label" class="nav-group">
          <p class="nav-group-label">{{ group.label }}</p>
          <router-link
            v-for="item in group.items"
            :key="item.to"
            :to="item.to"
            class="nav-item"
            :exact="item.to === '/'"
          >
            <svg class="nav-icon" viewBox="0 0 24 24" aria-hidden="true" v-html="item.icon" />
            <span>{{ item.label }}</span>
          </router-link>
        </div>
      </nav>

      <div class="sidebar-footer">
        <!-- relocated top-bar utilities: language switcher, profile menu -->
      </div>
    </aside>

    <div class="app-main">
      <!-- anything that sat between header and view, e.g. a filter bar -->
      <main class="main-content">
        <router-view />
      </main>
    </div>
  </div>
</template>
```

Notes:
- Vue Router 4 has no `exact` prop on `router-link`. For the home route use `router-link-exact-active` in CSS, and style `router-link-active` only for non-root items (or compare `$route.path` as the existing code may already do). Do whichever matches how the project already highlights.
- `v-html` on the icon path markup is acceptable here because the strings are static constants in the component, never user input. If the project forbids `v-html`, make a tiny icon component with one `<path>` per name instead.
- Build `navGroups` with `computed` so labels follow the active locale. Reuse the existing translation keys.

## Icons

Use a consistent outline set: 24x24 viewBox, `fill="none"`, `stroke="currentColor"`, stroke-width 1.75, round caps and joins. Examples of path data (stroke style):

- Overview / dashboard: `<rect x="3" y="3" width="7" height="9"/><rect x="14" y="3" width="7" height="5"/><rect x="14" y="12" width="7" height="9"/><rect x="3" y="16" width="7" height="5"/>`
- Inventory / boxes: `<path d="M21 8l-9-5-9 5v8l9 5 9-5z"/><path d="M3 8l9 5 9-5M12 13v8"/>`
- Orders / list: `<path d="M8 6h13M8 12h13M8 18h13"/><circle cx="4" cy="6" r="1"/><circle cx="4" cy="12" r="1"/><circle cx="4" cy="18" r="1"/>`
- Finance / coins: `<circle cx="12" cy="12" r="9"/><path d="M12 7v10M9.5 9.5h3.5a1.75 1.75 0 010 3.5h-2a1.75 1.75 0 000 3.5H15"/>`
- Forecast / trend: `<path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/>`
- Restocking / refresh: `<path d="M21 12a9 9 0 01-15.5 6.2M3 12A9 9 0 0118.5 5.8"/><path d="M18.5 2v4h-4M5.5 22v-4h4"/>`
- Reports / document: `<path d="M14 3H6a1 1 0 00-1 1v16a1 1 0 001 1h12a1 1 0 001-1V8z"/><path d="M14 3v5h5M9 13h6M9 17h6"/>`

Pick icons that match the app's real destinations, and never substitute emoji.

## CSS

```css
.app-shell { display: grid; grid-template-columns: var(--sidebar-width) 1fr; min-height: 100vh; background: var(--color-bg); }

.sidebar {
  position: sticky; top: 0; height: 100vh;
  display: flex; flex-direction: column;
  background: var(--color-surface);
  border-right: 1px solid var(--color-border);
}
.sidebar-brand { padding: var(--space-5) var(--space-4) var(--space-4); }
.sidebar-nav { flex: 1; overflow-y: auto; padding: 0 var(--space-3); }
.sidebar-footer { padding: var(--space-3) var(--space-4); border-top: 1px solid var(--color-border); display: flex; flex-direction: column; gap: var(--space-2); }

.nav-group + .nav-group { margin-top: var(--space-4); }
.nav-group-label {
  margin: 0 0 var(--space-1); padding: 0 var(--space-3);
  font-size: var(--text-xs); font-weight: 600; letter-spacing: 0.06em;
  text-transform: uppercase; color: var(--color-text-muted);
}
.nav-item {
  display: flex; align-items: center; gap: var(--space-3);
  height: var(--nav-item-height); padding: 0 var(--space-3);
  border-radius: var(--radius-sm);
  font-size: var(--text-sm); font-weight: 500;
  color: var(--color-text-muted); text-decoration: none;
}
.nav-item:hover { background: var(--color-bg); color: var(--color-text); }
.nav-item:focus-visible { outline: 2px solid var(--color-accent); outline-offset: 2px; }
.nav-item.router-link-active { background: var(--color-accent-soft); color: var(--color-accent); }
.nav-icon { width: 18px; height: 18px; fill: none; stroke: currentColor; stroke-width: 1.75; stroke-linecap: round; stroke-linejoin: round; flex-shrink: 0; }

.app-main { min-width: 0; }   /* min-width: 0 lets wide tables scroll instead of stretching the grid */
.main-content { max-width: var(--content-max); margin: 0 auto; padding: var(--space-6); }
```

Why `position: sticky` with `height: 100vh` in a grid: the sidebar stays in view while the page scrolls, and the content column needs no manual left margin.

## Narrow screens

Unless the user asked for a drawer, a minimal fallback is enough: under about 768px switch `.app-shell` to a single column and let the sidebar become a normal block above the content (`position: static; height: auto`). That keeps every link reachable with no new state. Offer the collapsible or drawer variants as a follow-up.

## Migration notes

- Delete the old `.top-nav`, `.nav-container` and `.nav-tabs` rules once nothing references them, and search for leftover references first.
- If other components assumed a header height (for sticky table headers, modal offsets or `calc(100vh - header)`), update them.
- Modals and popovers that were positioned relative to the top bar (profile menu dropdowns) need re-anchoring: from the sidebar footer, open upward or to the right.
- Check for an existing global `body` or `.app` padding that now doubles with the shell's padding.
