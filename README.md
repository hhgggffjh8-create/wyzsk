# Knowledge Studio · 网页知识馆

[![Browser checks](https://github.com/hhgggffjh8-create/wyzsk/actions/workflows/browser-smoke.yml/badge.svg)](https://github.com/hhgggffjh8-create/wyzsk/actions/workflows/browser-smoke.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Source checks](https://github.com/hhgggffjh8-create/wyzsk/actions/workflows/source-ci.yml/badge.svg)](https://github.com/hhgggffjh8-create/wyzsk/actions/workflows/source-ci.yml)

**An interactive knowledge authoring and learning workspace.**  
面向交互式知识内容的创作、管理与学习工具：桌面优先创作，移动端优先学习体验。

Knowledge Studio explores reusable, interactive knowledge packages for technical education and self-directed learning. A knowledge package combines content, media, visual boards and interactive elements rather than limiting learning to static text.

[发展方向与近期计划 / Roadmap](docs/roadmap.md)

## Explore / 项目功能

- Visual knowledge-package editor: boards, media containers, editing timeline and interactive hotspots.
- Browser-local project storage, portable knowledge packages and import/export.
- Web and Android implementations, with an optional Python/SQLite version service.
- Extensible runtime and diagnostics modules for learning interactions, simulations and editing.

This is an early-stage project based on RC136 / VS36. It is not a production-certified service. Use non-sensitive sample data and maintain backups.

## Source / 源码结构

See the [architecture guide](docs/architecture.md) for module responsibilities and how the web, Android and server components fit together.

| Directory | Contents |
| --- | --- |
| [web/](web/) | Vite, TypeScript and JavaScript; editor, runtime, storage, resources and diagnostics |
| [android/](android/) | Kotlin Android application, Gradle project and bundled web runtime |
| [server/](server/) | Python standard-library version service and integration test |
| [docs/](docs/) | Project information and development guidance |
| [releases/](releases/) | Original candidate build and historical source archives |

## Build locally / 本地运行

### Web

Use Node.js 22.12+ or 24 and npm.

```sh
cd web
npm ci
npm run dev
```

Production build: `npm run build`. Preview: `npm run preview`. The output is `web/dist/`. See the [web developer guide](web/README.md).

### Android

Use JDK 17 or 21 and Android SDK Platform 35. From the repository root, rebuild the web runtime before packaging Android:

```sh
npm --prefix web ci
npm --prefix web run build
python3 scripts/sync_android_assets.py
cd android
./gradlew :app:assembleDebug
```

CI also compares all six bundled web files with the fresh web build after packaging. See the [Android developer guide](android/README.md). On Windows use `gradlew.bat :app:assembleDebug`. Use test devices and debug builds; production signing keys must remain private.

### Server (optional)

Use Python 3.10+. Create a private `server/.env` based on [server/.env.example](server/.env.example), replace the placeholder with a random unique token, and load those environment variables before running `python3 server.py` from the server directory. Default binding is loopback only. See [server documentation](server/README.md) for the API and deployment caveats.

```sh
python3 server/tests/server.py
```

## Try and download / 体验与下载

| Artifact | Purpose |
| --- | --- |
| [HTML editor candidate](releases/Knowledge-Package-Editor-V1.0-VS36-candidate.html) | Standalone browser editor |
| [Web source](releases/Knowledge-Studio-Web-Source.zip) | Web development source archive |
| [Web production](releases/Knowledge-Studio-Web-Production.zip) | Packaged web build |
| [Android source](releases/Knowledge-Studio-Android-Source.zip) | Android development source archive |
| [Android APK](releases/Knowledge-Studio-Android.apk) | Android candidate package |
| [Server](releases/Knowledge-Studio-Server.zip) | Server package |
| [Full source](releases/Knowledge-Studio-Full-Source.zip) | Combined source archive |
| [SHA-256 checksums](releases/SHA256SUMS.txt) | Published artifact digests |

To verify a downloaded file on Windows, run `Get-FileHash -Algorithm SHA256 .\filename` in PowerShell; on Linux use `sha256sum filename`. Compare with the published checksum. A matching checksum establishes file integrity relative to this list, not safety or provenance.

The [standalone editor HTML](releases/Knowledge-Package-Editor-V1.0-VS36-candidate.html) can be downloaded and opened locally. The [project landing page](docs/index.html) is prepared for GitHub Pages. An administrator can enable Pages with GitHub Actions as the source and run the Publish project site workflow. A hosted service is not assumed to be running.

## Verification / 测试

See the [reproducible testing and release checklist](docs/verification.md).

GitHub Actions runs source build checks, server integration tests, artifact verification and desktop/mobile viewport browser smoke checks. See the [Actions tab](https://github.com/hhgggffjh8-create/wyzsk/actions) for actual results. Static checks and test passes do not establish security, complete browser compatibility or Android device performance.

Run `python3 scripts/verify_artifacts.py` from the repository root to check original release hashes. `python3 scripts/audit_archives.py` provides a limited archive inventory.

## Roadmap / 路线图

- [x] Publish the editable web, Android and server source trees.
- [x] Add build instructions, contribution guidance and automated checks.
- [ ] Expand browser regression tests for editing, import/export, recovery and mobile layout.
- [ ] Verify Android installation and real-device behavior.
- [ ] Review bundled assets and third-party license provenance in depth.
- [ ] Improve accessibility and document the knowledge-package format.
- [ ] Publish a verified stable release and build a contributor community.

## Package format / 知识包格式

See the [schema 1 format guide](docs/knowledge-package-format.md) and [sample package](web/examples/sample.kspkg). Browser tests exercise the existing codec on that sample; these tests are distinct from complete UI import/export testing.

## Contribute / 参与贡献

Feedback and patches are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md). Use the issue tracker for real reproducible bugs and feature requests.

## License / 许可证

Project-owned code and documentation are released under the [MIT License](LICENSE). Third-party materials retain their respective licenses; see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Historical archives and binaries are preserved for reproducibility and are not represented as independently cleared for redistribution.

Maintainer: [@hhgggffjh8-create](https://github.com/hhgggffjh8-create).
