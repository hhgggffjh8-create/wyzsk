# Architecture / 项目架构

Knowledge Studio currently contains three independently buildable components. The web source is the editable implementation; the Android app bundles a generated web runtime rather than maintaining a second independent editor.

| Location | Responsibility |
| --- | --- |
| `web/packages/ui/` | HTML shell and visual layer fragments |
| `web/packages/core/` | State transactions, events, lifecycle, scheduling and platform utilities |
| `web/packages/editor/` | Viewport and authoring workspaces |
| `web/packages/knowledge/` | Knowledge relationships and portable package encoding |
| `web/packages/resources/` | Resource management and media handling |
| `web/packages/runtime/` | Interaction, navigation, simulations and runtime capabilities |
| `web/packages/storage/` | Checkpoints and recovery mechanisms |
| `web/packages/diagnostics/` | Diagnostics and regression-related modules |
| `android/app/` | Android host, local assets and device integration |
| `server/` | Optional authenticated version storage and synchronization |

## Web build

`web/apps/web/vite.config.ts` assembles the ordered fragments in `web/packages/order.json`, transpiles TypeScript, emits the HTML runtime and generates an offline service worker. The order matters: these legacy and newer modules share runtime globals. Prefer small changes that preserve the existing transaction and lifecycle contracts.

## Storage and portability

The browser uses IndexedDB for project persistence. The optional Python server stores private versioned knowledge packages in SQLite. Portable packages use the schema described in [knowledge-package-format.md](knowledge-package-format.md). Local project persistence, backup/checkpoint data and server versions are different mechanisms; they should not be treated as interchangeable.

## Android

The Kotlin Android host bundles the web build in `android/app/src/main/assets/`. When updating the shared runtime, rebuild the web app and copy its output into Android assets before rebuilding the APK. The checked-in assets are the original candidate. CI downloads the fresh web build, synchronizes the six runtime files, builds the APK and verifies their SHA-256 hashes inside the APK.

## Contributing

Start with the [verification checklist](verification.md), identify the relevant module, and submit a focused change with reproducible evidence. Test desktop authoring and narrow-screen interactions independently. This architecture overview describes the existing candidate, not a guarantee that all modules are production-ready.
