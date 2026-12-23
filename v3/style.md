# APPML Styling & Theme Specification (`style.md`, Draft v0.3)

## 1. Why No Stylesheets or Preset Bags?

CSS stylesheets were built for **network caching and reuse across disconnected web pages**. Even JSON `presets` dictionaries risk reinventing CSS-in-JSON once stateful interactions and overrides creep in.

Instead, APPML uses a **pure-token, columnar `@theme` block** paired with **node-local modifiers and `@env` scopes**:
- **Tokens stay pure data** (`color`, `space`, `radius`, `type`).
- **Behavior and composition stay in the UI tree** (`ui.appml`) and reusable `.apm` components.
- **Canonical JSON (`theme.json`) and binary (`theme.bin`)** are generated deterministically by `aplc`.

---

## 2. Authoring DSL (`@theme` block)

```text
@theme org.appview.default v0.3
@modes light dark hc

color surface.canvas   #F7F8FA  #0F1318  #000000
color surface.elevated #FFFFFF  #171C24  #0A0A0A
color text.primary     #111827  #F3F4F6  #FFFFFF
color text.muted       #4B5563  #9CA3AF  #E5E7EB
color accent           #0F766E  #2DD4BF  #5EEAD4
color border.hairline  #E5E7EB  #262E3A  #FFFFFF

space xs=4 sm=8 md=12 lg=16 xl=24
radius sm=6 md=10 pill=999
type body 14/20 w400
type title 18/24 w600
type mono 13/18 w400 mono
```

Why this works for AI authoring:
- **Zero repeating key noise:** Each `color` row is positional against `@modes`.
- **1-line surgical edits:** Changing a palette value or adding a spacing step touches exactly one line.
- **Compile-time safety:** `aplc` rejects any `color` row whose column count does not match `@modes`, and any `$token` reference in `@ui` that does not exist in `@theme`.

---

## 3. Canonical Compiled JSON (`theme.json`)

For interoperability with external tools, design systems, and automated audits, `aplc` compiles the `@theme` block 1:1 into canonical JSON:

```json
{
  "modes": ["light", "dark", "hc"],
  "tokens": {
    "color": {
      "surface.canvas":   { "light": "#F7F8FA", "dark": "#0F1318", "hc": "#000000" },
      "surface.elevated": { "light": "#FFFFFF", "dark": "#171C24", "hc": "#0A0A0A" },
      "text.primary":     { "light": "#111827", "dark": "#F3F4F6", "hc": "#FFFFFF" },
      "text.muted":       { "light": "#4B5563", "dark": "#9CA3AF", "hc": "#E5E7EB" },
      "accent":           { "light": "#0F766E", "dark": "#2DD4BF", "hc": "#5EEAD4" },
      "border.hairline":  { "light": "#E5E7EB", "dark": "#262E3A", "hc": "#FFFFFF" }
    },
    "space": { "xs": 4, "sm": 8, "md": 12, "lg": 16, "xl": 24 },
    "radius": { "sm": 6, "md": 10, "pill": 999 },
    "type": {
      "body":  { "size": 14, "line_height": 20, "weight": 400 },
      "title": { "size": 18, "line_height": 24, "weight": 600 },
      "mono":  { "size": 13, "line_height": 18, "weight": 400, "family": "mono" }
    }
  }
}
```

---

## 4. Precedence & Accessibility Rules

- **Explicit local precedence:** Local node modifiers override matching `@env` defaults; there is no global cascade or selector specificity.
- **Build-time resolution:** Packaging compiles token references (`$...`) into integer IDs and flat modifier tables inside `theme.bin` and `ui.bin`, eliminating runtime string lookups.
- **Host accessibility hooks:** AppView can switch active modes (`light`, `dark`, `hc`) or scale `type` tokens globally for OS accessibility without rewriting markup.
- **Module namespacing:** Tokens contributed by `.apm` libraries stay scoped to their module alias (for example, `$ui-icons:accent`) to prevent collisions.
