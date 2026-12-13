# Knowledge Studio Web

交互式知识包的网页编辑器与学习运行时。源码基于 RC136 / VS36。

## 本地开发

本目录需要 Node.js 22.12+ 或 24：

```sh
npm ci
npm run dev
npm run build
npm run preview
```

`dist/` 为生产构建输出。请使用 HTTP localhost 或 HTTPS 提供应用；部分浏览器功能依赖安全上下文。部署时保留生成文件的相对路径。

`packages/order.json` 定义构建顺序，`apps/web/vite.config.ts` 负责组合源码并生成离线资源。编辑源码时避免直接修改生成后的 HTML。

## 数据与测试

浏览器项目数据使用 IndexedDB。可移植格式参见 [知识包格式](../docs/knowledge-package-format.md)，示例位于 `examples/sample.kspkg`。使用测试数据并定期导出备份。

从仓库根目录执行 [浏览器测试](../docs/verification.md)；可选服务端见 [server](../server/README.md)。网页构建和 Android 资源同步步骤见 [Android 指南](../android/README.md)。

历史基线与原始源码压缩包保留在 [releases](../releases/)，并非当前可编辑源码目录。更多模块信息见 [架构说明](../docs/architecture.md)。
