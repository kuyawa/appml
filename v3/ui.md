# APPML UI Specification (`ui.md`, Draft v0.3)

## 1. Purpose

The `@ui` section of an `.appml` file defines the **retained semantic UI tree** for an `.apx` application (or reusable components inside an `.apm` module). It replaces verbose XML/HTML closing-tag trees with a **compact, block-delimited DSL** designed for AI authoring, surgical diffs, and zero-overhead binary compilation.

---

## 2. Sigil Grammar

Every reference in APPML uses an explicit prefix sigil so both `aplc` and AI agents can distinguish roles at a glance without parsing ambiguity:

| Sigil | Meaning | Example |
| :--- | :--- | :--- |
| `@` | Directive or state/scope binding | `@ui`, `@env`, `@state.tasks`, `@t.done` |
| `$` | Theme token reference | `$surface.canvas`, `$md`, `$accent` |
| `#` | Stable node identifier | `#draft` |
| `on-*` | Named action dispatch (WIT) | `on-click=add-task`, `on-change=toggle-task(@t.id)` |

---

## 3. Core Primitives

All primitives are typed, serializable, and compiled into `ui.bin` during `.apx` packaging:

| Primitive | Role | Key Modifiers / Bindings |
| :--- | :--- | :--- |
| `win` | Top-level app window | `"Title"`, `min=WxH`, `resizable` |
| `col` | Vertical stack container | `gap`, `pad`, `bg`, `border`, `r`, `role` |
| `row` | Horizontal stack container | `gap`, `pad`, `align`, `bg`, `border`, `r`, `role` |
| `grid` | Two-dimensional grid container | `cols`, `gap`, `pad`, `role` |
| `list` | Virtualized collection | `items=@...`, `key=...`, `as=...`, `role` |
| `input` | Text entry control | `#id`, `role`, `label`, `val`, `on-input`, `on-submit` |
| `btn` | Action trigger | `label`, `text`, `tone`, `on-click` |
| `chk` | Boolean toggle | `checked`, `label`, `on-change` |
| `txt` | Semantic text run | `type`, `color`, `strike`, `opacity`, `{ ... }` |

---

## 4. Mandatory Accessibility & Semantics

Interactive controls cannot omit semantic identification:

- Controls that accept focus or mutate state (`btn`, `input`, `chk`) require an explicit `label` (or bound label expression).
- Collection containers (`list`) require a stable `key` field so AppView can diff and virtualize rows without rebuilding the subtree.
- AppView projects the retained tree directly into the host OS accessibility tree (VoiceOver, UI Automation, AT-SPI).

---

## 5. Reference Example (`todo.appml`)

```text
@ui v0.3
@env density=comfortable accent=$accent

win "Simple ToDo" min=380x480 {
  col gap=$md pad=$lg bg=$surface.canvas role=main {
    row gap=$sm align=center {
      input #draft role=textbox label="New task" val=@state.draft on-input=set-draft on-submit=add-task
      btn label="Add task" text="Add" tone=accent on-click=add-task
    }
    list role=list items=@state.tasks key=id as=t {
      row pad=$lg bg=$surface.elevated border=$border.hairline r=$md gap=$sm role=listitem {
        chk checked=@t.done label="Toggle {t.title}" on-change=toggle-task(@t.id)
        txt type=$body color=@t.done?$text.muted:$text.primary strike=@t.done { @t.title }
      }
    }
  }
}
```

---

## 6. `.apm` Component Usage

Reusable UI components packaged inside `.apm` modules are imported via `manifest.json` aliases and invoked as namespaced primitives (for example, `ui-icons:glyph name=check`), keeping module props explicit and avoiding name collisions.
