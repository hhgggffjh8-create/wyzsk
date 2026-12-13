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

## Reusing an HTML component / 查看组件用在哪些画板

在「全局知识组件目录」或「版本化全局组件库」选择一个资源，在对应的引用列表中展开知识包。画板序号按当前工程排列，实例数包括同一画板上重复放入的组件。重名知识包可用展开后的 ID 区分。

The read-only list matches a board container’s `componentResourceId` to the selected resource ID, not a title or manifest version. A copied resource has its own references. A resource listed in a package, a template or a dynamically loaded dependency does not by itself count as a placed instance. An empty list is not evidence that deleting a resource is safe.

在「版本化全局组件库」选择当前资源，再选同一组件族的 **对照版本**，点 **检查接口变化**。比较方向始终是「对照版本 → 当前版本」，与版本号大小无关。例如同一输出从 `number` 改为 `string` 时会显示原类型和目标类型。对照项带资源 ID，可区分同版本号的副本。页面沿用原始 JSON 结果，只比较名称和输入输出类型，不检查默认值或代码行为。

展开比较结果里的 **对照版本的引用**，可查看对照资源的知识包、画板及实例数，不需要离开比较页。上方「引用当前版本的工程」对应目标资源，二者按资源 ID 独立统计。画板引用某版本，不代表它用到了发生变化的端口。

若被删除或改型的是对照资源的输入或输出，且本机有画板引用它，可展开 **复查对照版本的接口连线**。例如计数器输出 `value` 改型时，只列出从该资源实例的 `value` 发出的明确连接，而非所有计数器。同一条连接即使两端都有变化，也只列一次。清单不会改动工程；不能据此判断脚本、方法、事件或未连接参数是否兼容。

## Storage and portability

The browser uses IndexedDB for project persistence. The optional Python server stores private versioned knowledge packages in SQLite. Portable packages use the schema described in [knowledge-package-format.md](knowledge-package-format.md). Local project persistence, backup/checkpoint data and server versions are different mechanisms; they should not be treated as interchangeable.

## Android

The Kotlin Android host bundles the web build in `android/app/src/main/assets/`. When updating the shared runtime, rebuild the web app and copy its output into Android assets before rebuilding the APK. The checked-in assets are the original candidate. CI downloads the fresh web build, synchronizes the six runtime files, builds the APK and verifies their SHA-256 hashes inside the APK.

## Contributing

Start with the [verification checklist](verification.md), identify the relevant module, and submit a focused change with reproducible evidence. Test desktop authoring and narrow-screen interactions independently. This architecture overview describes the existing candidate, not a guarantee that all modules are production-ready.
