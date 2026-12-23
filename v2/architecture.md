# APPML & AppView Architecture Specification (Draft v0.2)

## 1. Core Principles

1. **Stand on the Shoulders of Browsers:** Retain evergreen container updates, process-level crash isolation, capability-based permissions, cryptographic signing, and frictionless file-association launching.
2. **Drop Document-Era Baggage:** Eliminate global CSS cascades, mutable string-parsed DOM trees, quirks mode, stylesheet caching layers, and mandatory JS runtime parsing/GC spikes.
3. **Deterministic Rendering Across OSes:** Merge the markup spec (`APPML`) with a single shared rendering pipeline inside **AppView** so an `.apx` renders identically on macOS, Windows, and Linux—giving developers the same confidence HTML provides today, without bundling Chromium per app.
4. **Universal Binaries via Separation:** The **AppView** host is installed once per OS; application packages (`.apx`) and reusable modules (`.apm`) are universal, platform-agnostic archives.
5. **Typed Modifiers Over Stylesheets:** Because apps ship as self-contained bundles rather than disconnected web pages, styling uses SwiftUI-style node modifiers, `<env>` scopes, and typed theme tokens (see `style.md`).

---

## 2. System Topology

```text
┌─────────────────────────────────────────────────────────────────────────┐
│  Deliverable App: todo.apx  (universal, signed, ~200 KB – 2 MB)         │
│  ├─ manifest.json      (ID, schema version, entitlements, .apm deps)   │
│  ├─ ui.appml           (semantic UI tree, modifiers, <env> scopes)      │
│  ├─ theme.json         (semantic tokens & finite presets -> binary)     │
│  ├─ logic.wasm         (Wasm Component: state, rules, async I/O)        │
│  └─ assets/            (icons, images, optional subsetted fonts)        │
└────────────────────────────────────┬────────────────────────────────────┘
                                     │ Typed WIT Contract (binary IPC)
┌────────────────────────────────────▼────────────────────────────────────┐
│  Shared AppView Container (installed once per OS, evergreen)            │
│  ├─ Sandbox & Entitlements Guard (process & memory isolation)           │
│  ├─ Deterministic Layout Engine (Stack/Flex/Grid + Text Shaper)         │
│  ├─ GPU Compositor (Metal / D3D12 / Vulkan)                             │
│  ├─ Wasm Component Runtime (WASI 0.3 async + resource limits)           │
│  └─ OS Bridge (file associations, accessibility tree, tray)             │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Package Duo: `.apx` and `.apm`

To keep deliverables unambiguous and avoid colliding with macOS `.app` bundles or Chromium/game `.pak` archives, the ecosystem separates executables from libraries at the extension level:

| Extension | Role | Audience | Typical Contents |
| :--- | :--- | :--- | :--- |
| **`.apx`** | Deliverable App Package | End users (double-click to run) | `manifest.json`, `ui.appml`, `theme.json`, `logic.wasm`, `assets/` |
| **`.apm`** | Reusable Module / Library | Developers & AI agents (imported by `.apx`) | `manifest.json`, `component.appml`, `theme-fragment.json`, `module.wasm` |

Both formats are signed, immutable archives registered with OS-level MIME/UTI metadata (`org.appview.package` for `.apx`, `org.appview.module` for `.apm`).

---

## 4. `manifest.json` & Capability Entitlements

No `.apx` package has ambient OS authority. Every sensitive capability must be declared upfront and approved by the AppView sandbox policy:

```json
{
  "schema": "appview/0.2",
  "id": "com.example.todo",
  "version": "1.0.0",
  "name": "Simple ToDo",
  "entry_ui": "ui.appml",
  "entry_theme": "theme.json",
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

* **`schema` versioning:** Enables strict backward compatibility. As AppView updates evergreen-style on the host OS, older `.apx` bundles execute against the exact layout, token, and WIT contract semantics declared in their `schema` field.

---

## 5. `APPML` Summary (Details in `ui.md` and `style.md`)

APPML is **app-first**, not document-first:

* **UI & Semantics (`ui.appml`):** Retained semantic nodes (`window`, `view`, `list`, `input`, `button`, `checkbox`, `text`), explicit state bindings, mandatory accessibility roles/labels, and compiled binary AST packaging.
* **Styling & Tokens (`style.md`):** SwiftUI-inspired node modifiers and `<env>` subtree inheritance paired with typed semantic tokens (`theme.json`). No global CSS cascade, no selector specificity rules, and no `<style>` blocks.

---

## 6. Logic Boundary: WebAssembly Component Model (WIT)

All application state, validation, and background I/O live inside `logic.wasm`, compiled from languages targeting the **Wasm Component Model** with **WASI 0.3** async support.

```wit
package appview:ui@0.2.0;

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
  import appview:storage/kv@0.2.0;
  export state-bridge;
}
```

### Why This Boundary Works
* **Zero Direct DOM Thrashing:** The Wasm component returns compact state patches; AppView applies them deterministically on the GPU compositor thread.
* **Security & Isolation:** A crashed or runaway `.apx` cannot escape its Wasm linear memory or access ungranted OS resources.
* **AI-Agent Interoperability:** Typed semantic nodes and WIT actions allow local AI agents to inspect state and invoke actions without fragile pixel scraping.

---

## 7. Open Questions for Community Review

1. **Font & Metric Determinism:** How aggressively should `.apx` packages subset fallback fonts versus relying on a standardized font pack bundled inside the shared AppView container?
2. **Escape Hatches for High-Frequency Canvas/2D/3D:** Should v0.2 expose a narrow, sandboxed GPU command buffer surface (e.g., WebGPU-aligned) for games, CAD, and charts?
3. **Distribution & Trust Model:** Should AppView enforce signature verification via a decentralized keyring, OS developer certificates, or a hybrid prompt for unsigned local `.apx` files?
