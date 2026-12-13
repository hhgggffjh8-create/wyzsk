# Knowledge Studio 双平台迁移工程

工程基于用户上传的 RC136 · VS36 candidate。原始源码、界面片段、构建及测试脚本保存在 baseline/vs36。可编辑工作模块在 packages，构建顺序由 packages/order.json 定义。共享 TypeScript 状态事务层与既有 JavaScript 引擎在网页和 Android 上执行同一份代码。

## 网页

需要 Node.js 22.12+ 或 24，使用 npm 锁文件。工程根目录执行以下命令。

```sh
npm ci
npm run dev -- --host 0.0.0.0
npm run build
npm run preview -- --host 0.0.0.0
```

将 dist 内的全部文件部署至 HTTPS 静态目录，保留相对路径。首次在线打开后，Service Worker 缓存应用文件以便离线再次启动。浏览器工程数据沿用既有 IndexedDB。可移植知识包通过编辑器内「可移植知识包与格式迁移」操作。完整网页的服务器版本功能需要同源部署 API，详见 server/README.md。

## Android

使用 JDK 17 或 21、Android SDK Platform 35、SDK Build Tools 34.0.0 和项目自带的 Gradle 8.9 Wrapper。Android Studio 打开 apps/android。独立 Android 源码包以 Android 工程目录为根，并自带与网页构建一致的本地运行资源。可用以下命令构建和安装。

```sh
cd apps/android
./gradlew :app:assembleDebug
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

Windows 使用 gradlew.bat。源码包中的本地网页资源随 APK 安装。编辑共享代码后，在 Monorepo 根目录执行 npm run build，再将 dist 内全部文件复制到 apps/android/app/src/main/assets，重新构建 APK。调试 APK 使用构建环境的调试证书；正式分发需用产品自己的发布密钥。设备上存在不同证书的同包名应用时，应先备份该应用数据。

手机顶部提供知识馆、导入、导出和阅读模式，另有最近文件、分享、旋转、设备和同步入口。文件选择使用系统文档选择器；知识包经原运行器验证、预览、确认后导入独立副本。当前手机原生传输入口单次限制 8 MiB。相机入口获取系统相机返回的预览图。最近文件 URI 使用 SQLite 保存，导入时按系统授权读取。原生网络访问经独立 HTTPS 客户端执行，WebView 仅加载宿主批准的本地资源，不注入 JavaScript 原生对象。

## 核验与回滚

原始基线可通过 python3 scripts/verify-baseline.py 重新验证。历史脚本、截图及结果位于 baseline/vs36/qa，本轮执行结果位于 tests/results。运行浏览器测试需要 Python Playwright 与 /usr/bin/chromium。先执行 npm run build，再运行 python3 tests/web.py、python3 tests/server.py、python3 tests/sync-ui.py、python3 tests/stress.py 和 python3 tests/performance.py。真机连接 ADB 后运行 tests/android-device.sh 跟 APK 路径，可记录启动、横竖屏截图、内存及帧统计。相机授权、文件授权撤销、分享、媒体播放、系统手势及真实硬件性能需在设备上验收。

恢复原始页面可执行 python3 baseline/vs36/build.py original.html。原始工程压缩包位于 baseline。还原应用版本前应先导出当前知识包和完整项目备份；应用回滚与数据库回滚需分别处理。

## 知识包与迁移

.kspkg 沿用原 u89 引擎的 knowledge-studio-package、schema 1、core-editable 格式。ZIP 内含 portable-manifest.json、package.json、resources/index.json 和独立二进制资源。清单列出每个内容文件的路径、长度及 SHA-256。导入器检查重复 ID、依赖、引用、路径、格式和容量。旧 .wkpack 和支持的旧 ZIP 仍由原解码器读取。外部引用与遗漏字段在导出预览列出。签名、可执行插件授权、独立完整 AI 模型及运行时依赖分发尚未形成新版格式。示例在 examples/sample.kspkg。

迁移工具使用和网页相同的解码、重编码及校验逻辑。运行 python3 migrations/convert.py old.wkpack new.kspkg。目标文件需为新路径，迁移前保留旧文件。

详见 docs/ACCEPTANCE.md、docs/modules.tsv、docs/build-order.tsv 和原始 BACKLOG.json。
