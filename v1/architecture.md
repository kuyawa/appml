# APPML & AppView Architecture Specification (Draft v0.1)

## 1. Core Principles

1. **Stand on the Shoulders of Browsers:** Retain evergreen container updates, process-level crash isolation, capability-based permissions, cryptographic signing, and frictionless file-association launching.
2. **Drop Document-Era Baggage:** Eliminate global CSS cascades, mutable string-parsed DOM trees, quirks mode, and mandatory JS runtime parsing/GC spikes.
3. **Deterministic Rendering Across OSes:** Merge the markup spec (`APPML`) with a single shared rendering pipeline inside **AppView** so an `.apx` renders identically on macOS, Windows, and Linux—giving developers the same confidence HTML provides today, without bundling Chromium per app.
4. **Universal Binaries via Separation:** The **AppView** host is installed once per OS; application packages (`.apx`) and reusable modules (`.apm`) are universal, platform-agnostic archives.

---

## 2. System Topology

```text
┌─────────────────────────────────────────────────────────────────┐
│  Deliverable App: todo.apx  (universal, signed, ~200 KB – 2 MB) │
│  ├─ manifest.json      (ID, schema version, entitlements, deps) │
│  ├─ ui.appml           (compiled semantic UI + scoped styles)   │
│  ├─ logic.wasm         (Wasm Component: state, rules, async I/O)│
│  └─ assets/            (icons, images, optional subsetted fonts)│
└───────────────────────────────┬─────────────────────────────────┘
                                │ Typed WIT Contract (binary IPC)
┌───────────────────────────────▼─────────────────────────────────┐
│  Shared AppView Container (installed once per OS, evergreen)    │
│  ├─ Sandbox & Entitlements Guard (process & memory isolation)   │
│  ├─ Deterministic Layout Engine (Flex/Grid/Stack + Text Shaper) │
│  ├─ GPU Compositor (Metal / D3D12 / Vulkan)                     │
│  ├─ Wasm Component Runtime (WASI 0.3 async + resource limits)   │
│  └─ OS Bridge (file associations, accessibility tree, tray)     │
└─────────────────────────────────────────────────────────────────┘
```

---

## 3. Package Duo: `.apx` and `.apm`

To keep deliverables unambiguous and avoid colliding with macOS `.app` bundles or Chromium/game `.pak` archives, the ecosystem separates executables from libraries at the extension level:

| Extension | Role | Audience | Typical Contents |
| :--- | :--- | :--- | :--- |
| **`.apx`** | Deliverable App Package | End users (double-click to run) | `manifest.json`, `ui.appml`, `logic.wasm`, `assets/` |
| **`.apm`** | Reusable Module / Library | Developers & AI agents (imported by `.apx`) | `manifest.json`, `component.appml`, `module.wasm` |

Both formats are signed, immutable archives registered with OS-level MIME/UTI metadata (e.g., `org.appview.package` for `.apx`, `org.appview.module` for `.apm`).

---

## 4. `manifest.json` & Capability Entitlements

No `.apx` package has ambient OS authority. Every sensitive capability must be declared upfront and approved by the AppView sandbox policy (similar to browser permissions + OS entitlements):

```json
{
  "schema": "appview/0.1",
  "id": "com.example.todo",
  "version": "1.0.0",
  "name": "Simple ToDo",
  "entry_ui": "ui.appml",
  "entry_logic": "logic.wasm",
  "entitlements": {
    "storage.local": { "quota_mb": 10 },
    "fs.picker": ["read", "write"],
    "net.http": []
  },
  "modules": {
    "ui-icons": "pkg:org.appview/icons-minimal@1.2.0"
  }
}
```

* **`schema` versioning:** Enables strict backward compatibility. As AppView updates evergreen-style on the host OS, older `.apx` bundles execute against the exact layout and contract semantics declared in their `schema` field.

---

## 5. `APPML` Syntax & Scoped Layout

APPML is **app-first**, not document-first. It describes a retained semantic UI tree with explicit state bindings, scoped styles (no global cascade), and mandatory accessibility roles:

```xml
<appml version="0.1">
  <style scope="root">
    .shell { direction: column; gap: 12; padding: 16; bg: token(surface); }
    .row   { direction: row; align: center; gap: 8; }
    .done  { text-decoration: line-through; opacity: 0.6; }
  </style>

  <window title="Simple ToDo" min-width="380" min-height="480">
    <view class="shell" role="main">
      <view class="row">
        <input
          id="draft"
          role="textbox"
          label="New task"
          value="{state.draft}"
          on-input="action.set-draft"
          on-submit="action.add-task"
        />
        <button role="button" label="Add task" on-click="action.add-task">
          Add
        </button>
      </view>

      <list role="list" items="{state.tasks}" key="id">
        <template as="task">
          <view class="row" role="listitem">
            <checkbox
              checked="{task.done}"
              label="Toggle {task.title}"
              on-change="action.toggle-task(task.id)"
            />
            <text class="{task.done ? 'done' : ''}">{task.title}</text>
          </view>
        </template>
      </list>
    </view>
  </window>
</appml>
```

* **Compiled binary form:** During packaging into `.apx`, `ui.appml` compiles into a compact binary AST so AppView never runs a text XML/HTML parser at launch.
* **Mandatory semantics:** Interactive primitives (`button`, `input`, `checkbox`) enforce `label` and `role` attributes at build time so the OS accessibility tree is guaranteed to be complete.

---

## 6. Logic Boundary: WebAssembly Component Model (WIT)

All application state, validation, and background I/O live inside `logic.wasm`, compiled from Rust, Go, C/C++, or any language targeting the **Wasm Component Model** with **WASI 0.3** async support.

The host (`AppView`) and guest (`logic.wasm`) communicate strictly through a typed **WIT** contract:

```wit
package appview:ui@0.1.0;

interface state-bridge {
  record patch {
    path: string,
    value-json: string,
  }

  /// Called by AppView when a user triggers an APPML action
  dispatch: func(action: string, payload: string) -> list<patch>;
}

world app-bundle {
  import wasi:clocks/wall-clock@0.3.0;
  import appview:storage/kv@0.1.0;
  export state-bridge;
}
```

### Why This Boundary Works
* **Zero Direct DOM Thrashing:** Instead of imperatively mutating layout nodes across a JS bridge, the Wasm component returns compact state patches; AppView applies them deterministically on the GPU compositor thread.
* **Security & Isolation:** A crashed or runaway `.apx` cannot escape its Wasm linear memory or access ungranted OS resources.
* **AI-Agent Interoperability:** Because the UI tree (`APPML`) and actions (`WIT`) are strictly typed and semantic, local AI agents can inspect app state and invoke actions natively without fragile pixel-scraping or mouse automation.

---

## 7. Open Questions for Community Review

1. **Font & Metric Determinism:** How aggressively should `.apx` packages subset fallback fonts versus relying on a standardized font pack bundled inside the shared AppView container?
2. **Escape Hatches for High-Frequency Canvas/2D/3D:** Should v0.2 expose a narrow, sandboxed GPU command buffer surface (e.g., WebGPU-aligned) for games, CAD, and charts?
3. **Distribution & Trust Model:** Should AppView enforce signature verification via a decentralized keyring, OS developer certificates, or a hybrid prompt for unsigned local `.apx` files?
