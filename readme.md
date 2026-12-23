# APPML & AppView
## Beyond Document-Era Universal Apps

## Abstract

Today's cross-platform software ecosystem is trapped in a false dichotomy: ship per-platform native binaries with duplicated engineering effort, or ship a full web browser with every application to gain predictable cross-OS rendering.

Frameworks like **Electron** solve cross-platform predictability by bundling Chromium and Node.js inside every app—resulting in ~115–200 MB installers and 100–300 MB of idle RAM even for simple utilities. Newer shells like **Tauri** dramatically shrink installer sizes (~1–15 MB) by delegating to the host OS WebView, yet they still carry two fundamental compromises:

1. **Inconsistent Rendering Engines:** Windows uses WebView2 (Chromium), macOS uses WKWebView (WebKit), and Linux uses WebKitGTK—reintroducing subtle layout, font, and CSS discrepancies across operating systems.
2. **Document-Era Runtime Overhead:** Whether bundled or borrowed from the OS, a WebView is still a document engine parsing HTML, cascading global CSS, and JIT-compiling untyped JavaScript. Idle memory often remains high (~140 MB on Windows WebView2 in recent benchmarks) simply because the underlying runtime was engineered for flowing academic documents and untrusted web pages, not self-contained desktop applications.

## The Shift: Why Now?

Two forces make a clean-slate alternative viable today:

1. **WebAssembly Component Model & WASI Maturity:** With WASI 0.3 shipping native async I/O and the Component Model stabilizing around typed **WIT** contracts, we finally have a portable, sandboxed, near-native bytecode layer capable of running identical logic across operating systems without ambient authority.
2. **AI-Assisted Authoring:** Historically, new UI markup ecosystems failed due to the human cost of learning new syntax, writing cross-platform bindings, and translating designs. With AI coding agents able to author, verify, and refactor declarative specs directly from intent, the authoring barrier to an optimal, zero-bloat app standard drops sharply.

## Our Proposal

We propose **APPML** (Application Markup Language), delivered via signed **`.apx`** application packages and reusable **`.apm`** modules, executed inside a shared, system-installed **AppView** container.

Instead of abandoning the hard-won breakthroughs of the modern browser—sandboxing, capability entitlements, evergreen versioning, crash isolation, and double-click launch ergonomics—**AppView** keeps those foundations while stripping away the document DOM, global CSS cascade, legacy quirks mode, and untyped JavaScript execution.

Because **AI-first authoring** is our core design constraint, APPML introduces a **dual-layer representation**:
- A **compact, grammar-constrained authoring DSL** (`*.appml`) using prefix sigils (`$token`, `@state`, `#id`) and block delimiters for minimal token overhead and surgical 1-line diffs.
- A **strict compiler (`aplc`)** that validates every token reference and mode column before emitting **canonical JSON / binary AST** for `.apx` / `.apm` packaging.

The goal is simple: **one universal, sub-megabyte `.apx` file that runs identically on macOS, Windows, and Linux with instant startup, strict security, and minimal memory overhead.**

---

*Companion specifications:*
- `architecture.md` — System topology, `.apx` / `.apm` package duo, dual-layer DSL/AST pipeline, entitlements, and Wasm/WIT boundary.
- `ui.md` — Semantic node model, compact DSL syntax, bindings, actions, accessibility contracts, and binary AST rules.
- `style.md` — Modifiers, `<env>` inheritance, columnar `@theme` tokens, canonical JSON output, and `.apm` composition.
