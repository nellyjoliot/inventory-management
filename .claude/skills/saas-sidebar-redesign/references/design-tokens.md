# Design tokens

Define these once on `:root` (global stylesheet or the root component's unscoped `<style>`) and use them everywhere. Values below are defaults; if the project already has a palette, map the tokens onto its colors instead of introducing new ones.

## Why tokens

A polished look is mostly the absence of accidental variation. Tokens make the right choice the easy choice and let a later tweak (a different radius, a darker border) happen in one line.

## Spacing (4px base)

```css
:root {
  --space-1: 4px;
  --space-2: 8px;
  --space-3: 12px;
  --space-4: 16px;
  --space-5: 24px;
  --space-6: 32px;
}
```

Usage guide: 8px between an icon and its label, 12 to 16px inside compact controls, 16 to 24px inside cards, 24px between cards, 32px page padding on desktop.

## Color (neutral first)

Use the project's colors. For a slate palette:

```css
:root {
  --color-text: #0f172a;
  --color-text-muted: #64748b;
  --color-border: #e2e8f0;
  --color-bg: #f8fafc;        /* app background behind cards */
  --color-surface: #ffffff;   /* cards, sidebar */
  --color-accent: #2563eb;    /* active nav marker, primary buttons */
  --color-accent-soft: #eff6ff;
  --color-success: #16a34a;
  --color-warning: #d97706;
  --color-danger: #dc2626;
}
```

One accent color only. Status colors are for status, not decoration. Keep contrast of text on background at least 4.5:1.

## Shape and elevation

```css
:root {
  --radius-sm: 6px;   /* inputs, buttons, nav items */
  --radius-md: 10px;  /* cards, modals */
  --shadow-sm: 0 1px 2px rgba(15, 23, 42, 0.05);
  --shadow-md: 0 4px 12px rgba(15, 23, 42, 0.08);
}
```

Prefer a 1px border plus `--shadow-sm` on cards over heavy shadows. Reserve `--shadow-md` for popovers and modals.

## Typography

```css
:root {
  --font-sans: -apple-system, "Segoe UI", Roboto, sans-serif;
  --text-xs: 12px;   /* group labels, badges */
  --text-sm: 14px;   /* body, nav items, table cells */
  --text-md: 16px;
  --text-lg: 20px;   /* section titles */
  --text-xl: 24px;   /* page titles */
}
```

Use weights 400, 500 and 600 only. Group labels in the sidebar: `--text-xs`, uppercase, letter-spacing 0.06em, muted color.

## Layout sizes

```css
:root {
  --sidebar-width: 248px;
  --content-max: 1280px;
  --nav-item-height: 36px;
}
```

A sidebar between 232 and 260px fits typical label lengths without crowding. Longer translated labels (for example Japanese or German) need room, so check them before shrinking the width.
