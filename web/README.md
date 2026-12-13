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

## 打包网页与源码

在仓库或网页源码包的根目录执行（Node.js 及 Python 3.10+）：

```sh
npm --prefix web ci
npm --prefix web run build
python3 scripts/package_web.py
```

- `web/dist/` 包含 6 个运行文件和原样复制的 `LICENSE`、`THIRD_PARTY_NOTICES.md`。只会复制指定的图标和清单，不会自动收录 `public/` 里的其他文件。
- 根目录 `dist/` 下生成 `Knowledge-Studio-Web-Production.zip`（部署用）和 `Knowledge-Studio-Web-Source.zip`（可重建的网页源码、示例、文档与测试）。发布网页时只部署前者的内容，不要部署整个仓库。
- 脚本按清单和模块顺序表选取文件，逐项比对压缩包中的路径和字节。新增构建输入时请同步更新清单。此检查不能判断源码是否含敏感内容，也不代替第三方授权审查。

CI 的 `web-build` 和 `web-source` 来自当前提交；不会改写 `releases/` 里的历史版本。

## 数据与测试

浏览器项目数据使用 IndexedDB。可移植格式参见 [知识包格式](../docs/knowledge-package-format.md)，示例位于 `examples/sample.kspkg`。使用测试数据并定期导出备份。

从仓库根目录执行 [浏览器测试](../docs/verification.md)；可选服务端见 [server](../server/README.md)。网页构建和 Android 资源同步步骤见 [Android 指南](../android/README.md)。

历史基线与原始源码压缩包保留在 [releases](../releases/)，并非当前可编辑源码目录。更多模块信息见 [架构说明](../docs/architecture.md)。
