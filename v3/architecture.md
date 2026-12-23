# APPML & AppView Architecture Specification (Draft v0.3)

## 1. Core Principles

1. **Stand on the Shoulders of Browsers:** Retain evergreen container updates, process-level crash isolation, capability-based permissions, cryptographic signing, and frictionless file-association launching.
2. **Drop Document-Era Baggage:** Eliminate global CSS cascades, mutable string-parsed DOM trees, quirks mode, stylesheet caching layers, and mandatory JS runtime parsing/GC spikes.
3. **Deterministic Rendering Across OSes:** Merge the markup spec (`APPML`) with a single shared rendering pipeline inside **AppView** so an `.apx` renders identically on macOS, Windows, and Linux—without bundling Chromium per app.
4. **Universal Binaries via Separation:** The **AppView** host is installed once per OS; application packages (`.apx`) and reusable modules (`.apm`) are universal, platform-agnostic archives.
5. **AI-First Dual-Layer Format:** Humans and AI agents author in a compact, sigil-based DSL (`*.appml`) optimized for token efficiency and 1-line diffs. The `aplc` compiler validates all references and emits canonical JSON and binary AST inside `.apx` / `.apm` packages.

---

## 2. System Topology

```text
┌─────────────────────────────────────────────────────────────────────────┐
│  Authoring Surface (AI agents & developers)                             │
│  ├─ todo.appml         (compact DSL: @theme, @ui, $tokens, @bindings)   │
│  └─ src/logic.rs       (compiled to Wasm Component)                     │
└────────────────────────────────────┬────────────────────────────────────┘
                                     │ aplc (validate, check tokens, emit)
┌────────────────────────────────────▼────────────────────────────────────┐
│  Deliverable App: todo.apx  (universal, signed, ~200 KB – 2 MB)         │
│  ├─ manifest.json      (ID, schema version, entitlements, .apm deps)   │
│  ├─ ui.bin             (compiled binary AST from @ui)                   │
│  ├─ theme.bin          (compiled binary token table from @theme)        │
│  ├─ logic.wasm         (Wasm Component: state, rules, async I/O)        │
│  └─ assets/            (icons, images, optional subsetted fonts)        │
└────────────────────────────────────┬────────────────────────────────────┘
                                     │ Typed WIT Contract (binary IPC)
┌────────────────────────────────────▼────────────────────────────────────┐
│  Shared AppView Container (installed once per OS, evergreen)            │
│  ├─ Sandbox & Entitlements Guard (process & memory isolation)           │
│  ├─ Deterministic Layout Engine (Stack/Row/Grid + Text Shaper)          │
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
| **`.apx`** | Deliverable App Package | End users (double-click to run) | `manifest.json`, `ui.bin`, `theme.bin`, `logic.wasm`, `assets/` |
| **`.apm`** | Reusable Module / Library | Developers & AI agents (imported by `.apx`) | `manifest.json`, `component.bin`, `theme-fragment.bin`, `module.wasm` |

Both formats are signed, immutable archives registered with OS-level MIME/UTI metadata (`org.appview.package` for `.apx`, `org.appview.module` for `.apm`).

---

## 4. `manifest.json` & Capability Entitlements

No `.apx` package has ambient OS authority. Every sensitive capability must be declared upfront and approved by the AppView sandbox policy:

```json
{
  "schema": "appview/0.3",
  "id": "com.example.todo",
  "version": "1.0.0",
  "name": "Simple ToDo",
  "entry_ui": "ui.bin",
  "entry_theme": "theme.bin",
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

## 5. The `aplc` Guardrail Compiler

Because general-purpose LLMs have not been trained on the APPML DSL, the authoring experience relies on a fast, deterministic compiler (`aplc`):

1. **Syntax & Delimiter Verification:** Rejects unclosed blocks, invalid sigils, or unknown node types immediately.
2. **Positional Mode Enforcement:** Verifies that every `color` row in `@theme` supplies exact hex values matching `@modes`.
3. **Token Reference Resolution:** Verifies that every `$token` referenced in `@ui` exists in `@theme` (or an imported `.apm` namespace) and resolves it to an integer ID in `theme.bin`.
4. **Canonical Interchange Output:** Can emit `theme.json` and `ui.json` alongside binary artifacts for external tools, diffing, and CI audits.

---

## 6. Logic Boundary: WebAssembly Component Model (WIT)

All application state, validation, and background I/O live inside `logic.wasm`, compiled from languages targeting the **Wasm Component Model** with **WASI 0.3** async support.

```wit
package appview:ui@0.3.0;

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
  import appview:storage/kv@0.3.0;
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
2. **Escape Hatches for High-Frequency Canvas/2D/3D:** Should v0.3+ expose a narrow, sandboxed GPU command buffer surface (e.g., WebGPU-aligned) for games, CAD, and charts?
3. **Distribution & Trust Model:** Should AppView enforce signature verification via a decentralized keyring, OS developer certificates, or a hybrid prompt for unsigned local `.apx` files?
