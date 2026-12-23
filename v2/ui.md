# APPML UI Specification (`ui.md`, Draft v0.2)

## 1. Purpose

`ui.appml` defines the **retained semantic UI tree** for an `.apx` application (or reusable components inside an `.apm` module). Unlike HTML—which mixes document flow, inline scripts, and global selectors—`ui.appml` separates:

- **Structure & semantics** (`ui.appml`)
- **Theme tokens & presets** (`theme.json`, specified in `style.md`)
- **State & mutations** (`logic.wasm` via WIT)

---

## 2. Core Primitives

All primitives are typed, serializable, and compiled into a binary AST during `.apx` packaging so AppView never parses raw XML/text at launch.

| Primitive | Role | Key Attributes / Bindings |
| :--- | :--- | :--- |
| `<appml>` | Root document envelope | `version`, `theme`, `modules` |
| `<env>` | Scoped environment boundary | `density`, `accent`, `color-scheme`, `disabled` |
| `<window>` | Top-level app window | `title`, `min-width`, `min-height`, `resizable` |
| `<view>` | Structural container | `layout` (`stack` \| `row` \| `grid`), `gap`, `padding`, `preset`, `role` |
| `<list>` | Virtualized collection | `items`, `key`, `role` |
| `<template>` | Item binding scope | `as` |
| `<input>` | Text entry control | `id`, `role`, `label`, `value`, `on-input`, `on-submit` |
| `<button>` | Action trigger | `label`, `preset`, `on-click`, `role` |
| `<checkbox>` | Boolean toggle | `checked`, `label`, `on-change`, `role` |
| `<text>` | Semantic text run | `type` (typography token), `color`, `strike`, `opacity` |

---

## 3. Mandatory Accessibility & Semantics

Interactive controls cannot omit semantic identification:

- Controls that accept focus or mutate state (`<button>`, `<input>`, `<checkbox>`) require an explicit `label` (or bound label expression).
- Collection containers (`<list>`) require a stable `key` expression so AppView can diff and virtualize rows without rebuilding the subtree.
- AppView projects the retained tree directly into the host OS accessibility tree (VoiceOver, UI Automation, AT-SPI).

---

## 4. Bindings & Actions

- **Read bindings (`{...}`):** Bindings read from immutable view-state snapshots projected by `logic.wasm` or scoped `<template>` variables. Arbitrary inline scripts are forbidden in `ui.appml`.
- **Action dispatch (`action.*`):** User gestures emit named actions with typed payloads over the WIT `state-bridge` interface; `logic.wasm` returns state `patch` records.

---

## 5. Reference Example (`Simple ToDo`)

```xml
<appml version="0.2" theme="theme.json">
  <env density="comfortable" accent="token:color.accent">
    <window title="Simple ToDo" min-width="380" min-height="480">
      <view layout="stack" gap="token:space.md" padding="token:space.lg" bg="token:color.surface.canvas" role="main">
        <view layout="row" gap="token:space.sm" align="center">
          <input
            id="draft"
            role="textbox"
            label="New task"
            value="{state.draft}"
            on-input="action.set-draft"
            on-submit="action.add-task"
          />
          <button preset="button.primary" label="Add task" on-click="action.add-task">
            Add
          </button>
        </view>

        <list role="list" items="{state.tasks}" key="id">
          <template as="task">
            <view preset="card" layout="row" align="center" gap="token:space.sm" role="listitem">
              <checkbox
                checked="{task.done}"
                label="Toggle {task.title}"
                on-change="action.toggle-task(task.id)"
              />
              <text
                type="token:type.body"
                color="{task.done ? 'token:color.text.muted' : 'token:color.text.primary'}"
                strike="{task.done}"
              >
                {task.title}
              </text>
            </view>
          </template>
        </list>
      </view>
    </window>
  </env>
</appml>
```

---

## 6. `.apm` Component Usage

Reusable UI components packaged inside `.apm` modules are imported via `manifest.json` aliases and invoked as namespaced semantic nodes (for example, `<icons-minimal:glyph name="check" />`), keeping module props explicit and avoiding CSS class collisions.
