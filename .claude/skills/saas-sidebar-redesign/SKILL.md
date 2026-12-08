---
name: saas-sidebar-redesign
description: Redesign a Vue 3 application's UI into a modern SaaS-style interface with a fixed vertical navigation sidebar on the left in place of a top nav bar, consistent spacing, and a polished professional look. Use this skill whenever the user wants to modernize, restyle, polish or "make it look like a real SaaS product" for a Vue 3 app, or asks to move navigation from a top bar or tabs to a left sidebar, add a dashboard shell or app layout, or fix inconsistent spacing across views, even if they never say "sidebar" or name this skill.
---

# SaaS Sidebar Redesign (Vue 3)

Turn a Vue 3 app with a top navigation bar into a SaaS-style shell: a fixed left sidebar for navigation, a clean content area, and one consistent spacing and styling system applied across every view. The goal is that the app looks designed by one person, not assembled by many.

## Why this order matters

The sidebar is the visible change, but the "polished" feeling comes from consistency: the same spacing, radius, border and type scale everywhere. So define the tokens first, build the shell second, and sweep the views last. Skipping the first step leaves each view looking slightly different, which is exactly what makes an app feel unfinished.

## Workflow

### 1. Discover before changing anything

Read, do not assume:
- The root component (usually `App.vue`): how the top nav is built, what else lives in the header (profile menu, language switcher, notifications, search), and what sits between header and `<router-view>` (a filter bar, banners).
- The router (`main.js` or `router/`): the real list of routes, since the sidebar must link to every one of them. Do not drop a destination that existed in the top nav.
- The project's own rules: `CLAUDE.md`, a design system section, a lint config. Existing colors, "no emojis", i18n requirements and similar constraints win over the defaults in this skill.
- Where global styles live and how views style themselves (scoped CSS, a global stylesheet, Tailwind, a component library). Use the project's own mechanism. Do not introduce a CSS framework unless the project already uses one.
- Any rule about who edits `.vue` files (for example "delegate Vue work to a specialist agent"). Follow it.

Summarize what you found in two or three lines before editing, so the user can correct a wrong assumption cheaply.

### 2. Define design tokens

Put tokens in one place as CSS custom properties on `:root`, derived from the colors the app already uses. Keep the existing palette unless the user asked for a new one; reskinning the colors is a separate decision from re-laying out the app. See `references/design-tokens.md` for the full scale and the reasoning behind each value.

The essentials: a 4px spacing scale (4, 8, 12, 16, 24, 32), two or three radii, one border color, a short shadow scale, a type scale, and fixed layout sizes (`--sidebar-width: 248px`, collapsed width if relevant, `--content-max: 1280px`).

### 3. Build the shell

Replace the top bar with a two-column layout: sidebar on the left, a scrollable content column on the right. See `references/sidebar-patterns.md` for the template and CSS skeleton. Key behaviors:

- **Fixed sidebar, scrolling content.** The sidebar stays put (`position: fixed` or a full-height grid column) while only the main column scrolls. Navigation should never scroll away.
- **Brand at the top, utilities at the bottom.** Logo and product name first, then grouped nav, then the profile menu and language switcher pinned in a footer. Relocating header items into the sidebar footer is how the top bar disappears without losing features.
- **Grouped sections with labels.** Group related routes under small uppercase labels (for example Operations, Finance, Analysis) so that seven or more items stay scannable. Choose groups from the app's actual domain.
- **Inline SVG icons, one per item.** Use a consistent stroke-style set (24px viewBox, 1.5 to 2 stroke, `currentColor`) so icons inherit text color and active state. Never use emoji as icons, they render differently per OS and look unprofessional. Do not add an icon library dependency for this.
- **Clear active state.** Use `router-link-active` or `router-link-exact-active` styling: tinted background, stronger text color, and an accent marker. Make the root route exact-match only, otherwise it is always active.
- **Keep content behind the sidebar offset.** Add the sidebar width as left offset (or use grid) so nothing sits underneath it.
- **Keep what was between header and content.** A global filter bar or page banner moves into the content column, above the routed view, and keeps working.
- **Keep i18n working.** Reuse the existing translation keys for labels. If you add a new label (a group heading), add it to every locale file. Some projects hard-code a label; keep it as is rather than silently changing the text.
- **Accessibility basics.** Wrap links in `<nav aria-label="Main">`, keep visible focus rings, and keep the sidebar usable by keyboard.

Do not add collapse toggles, mobile drawers or other behaviors unless the user asked for them. They are real features with state and edge cases, and an unrequested one is more to review. A narrow-screen fallback that merely stacks the sidebar above the content, or hides nothing, is fine.

### 4. Sweep the views for consistency

Walk every routed view and shared component and replace one-off values with tokens: page padding, gaps between cards, card padding, card radius and border, heading sizes, table cell padding, button and badge styling. Specifically look for:
- Mixed spacing (14px here, 20px there) that should snap to the scale.
- Cards with differing radius, border or shadow.
- Pages that set their own max-width or outer padding. The shell owns outer padding now, so remove the duplicates.
- A page header (title plus optional actions) that differs between views. Give them one shared pattern.
- Tables and forms: consistent row height, header style, input height and focus state.

Make behavior-neutral changes only. Do not alter data loading, computed properties, routes or API calls during a visual redesign. If you see a bug, mention it to the user instead of fixing it in the same change.

### 5. Verify in a real browser

Start the dev server if it is not running, open the app, and check every route, not only the home page. Use browser automation if the project provides it (the project's `CLAUDE.md` may name a required tool). Check at a wide desktop width and a narrow one. Look at the console for new errors and confirm each sidebar link navigates and highlights correctly. Take screenshots of at least two representative pages for the user.

Report what changed, what you intentionally left alone, and anything unverified. Do not claim the redesign is finished if you only looked at one page.

## What good looks like

- Navigation only on the left; no leftover top-bar styles or empty header gap.
- Every previous route is reachable from the sidebar, in sensible groups.
- Spacing visibly follows one scale; cards and tables look like one family.
- Colors still match the app's existing palette and status colors.
- No new dependencies, no behavior changes, no console errors.
