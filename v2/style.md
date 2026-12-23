# APPML Styling & Theme Specification (`style.md`, Draft v0.2)

## 1. Why No Stylesheets?

CSS stylesheets were designed primarily for **network caching and reuse across disconnected documents**. Because `.apx` packages ship as self-contained, versioned archives with `.apm` libraries, APPML rejects global CSS cascades, selector specificity rules, and `<style>` blocks.

Instead, APPML adopts a **SwiftUI-inspired modifier & `<env>` model** paired with **XAML-style typed semantic tokens & finite presets** (`theme.json`).

---

## 2. Three-Layer Styling Model

1. **Semantic Tokens (`theme.json`):** Named design values resolved across modes (`light`, `dark`, `high-contrast`) and scales (`space`, `radius`, `type`).
2. **Finite Component Presets (`theme.json`):** Named, non-cascading bundles of modifiers (for example, `card`, `button.primary`)—never arbitrary selector trees.
3. **Node Modifiers & `<env>` Scopes (`ui.appml`):** Direct, ordered attributes on primitives plus `<env>` wrappers that propagate inherited values (such as `density`, `accent`, or `disabled`) down a subtree.

---

## 3. Theme Schema (`theme.json`)

```json
{
  "schema": "appview.theme/0.2",
  "id": "org.appview.default-theme",
  "modes": ["light", "dark", "high-contrast"],
  "tokens": {
    "color": {
      "surface.canvas":   { "light": "#F7F8FA", "dark": "#0F1318", "high-contrast": "#000000" },
      "surface.elevated": { "light": "#FFFFFF", "dark": "#171C24", "high-contrast": "#0A0A0A" },
      "text.primary":     { "light": "#111827", "dark": "#F3F4F6", "high-contrast": "#FFFFFF" },
      "text.muted":       { "light": "#4B5563", "dark": "#9CA3AF", "high-contrast": "#E5E7EB" },
      "accent":           { "light": "#0F766E", "dark": "#2DD4BF", "high-contrast": "#5EEAD4" },
      "border.hairline":  { "light": "#E5E7EB", "dark": "#262E3A", "high-contrast": "#FFFFFF" }
    },
    "space": {
      "xs": 4,
      "sm": 8,
      "md": 12,
      "lg": 16,
      "xl": 24
    },
    "radius": {
      "sm": 6,
      "md": 10,
      "pill": 999
    },
    "type": {
      "body":  { "size": 14, "weight": 400, "line_height": 20 },
      "title": { "size": 18, "weight": 600, "line_height": 24 },
      "mono":  { "size": 13, "weight": 400, "line_height": 18, "family": "mono" }
    }
  },
  "presets": {
    "card": {
      "bg": "token:color.surface.elevated",
      "border_color": "token:color.border.hairline",
      "radius": "token:radius.md",
      "padding": "token:space.lg"
    },
    "button.primary": {
      "bg": "token:color.accent",
      "fg": "token:color.surface.elevated",
      "radius": "token:radius.sm",
      "padding_x": "token:space.md",
      "padding_y": "token:space.sm"
    }
  }
}
```

---

## 4. Precedence & Compilation Rules

- **Explicit order, no cascade:** Local node modifiers override matching fields from a `preset`; `preset` fields override `<env>` defaults only for the properties the preset explicitly sets.
- **Build-time resolution:** Packaging compiles `theme.json` and `ui.appml` token references (`token:...`) into integer IDs and flat modifier tables, eliminating runtime string lookups.
- **Host accessibility hooks:** AppView can switch active modes (`light`, `dark`, `high-contrast`) or scale typography tokens for OS accessibility without rewriting markup.
- **Module namespacing:** Presets contributed by `.apm` libraries stay scoped to their module alias (for example, `preset="ui-kit:callout"`) to prevent collisions.
