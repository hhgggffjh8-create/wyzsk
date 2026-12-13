# Knowledge Studio · 网页知识馆

**A cross-platform knowledge authoring and learning workspace.**  
面向交互式知识内容的创作、管理与学习工具。

Knowledge Studio explores a way to turn individual knowledge points into reusable, interactive learning experiences. The intended workflow is desktop-first for authoring and mobile-first for learning and exploration.

## Project overview / 项目概览

- Knowledge Package Editor: organize knowledge packages, boards and learning resources in a visual workspace.
- The editor candidate includes media containers, interactive hotspots, a canvas and an editing timeline.
- Web, Android and server packages are available in this repository for evaluation.
- Development goal: make interactive technical and educational content easier to create, share and reuse.

The project is an early-stage development snapshot. Features may be incomplete; installation, compatibility and security have not been independently verified.

## Try the project / 快速体验

Download the [standalone HTML editor candidate](releases/Knowledge-Package-Editor-V1.0-VS36-candidate.html) from GitHub (use the download/raw option) and open it in a modern browser. This is a candidate build, not a verified stable release. Use sample data first and keep backups.

## Downloads / 下载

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

## Project site and checks / 项目页面与检查

- [Project landing page source](docs/index.html) — static introduction, not a live editor.
- [Source migration and release checklist](docs/source-migration.md) — review and migration plan.
- Run `python scripts/verify_artifacts.py` to check published checksums, archive integrity and basic HTML structure; run `python scripts/audit_archives.py` to inventory source archives without executing or extracting them. These checks do not replace functional tests or a security audit.

## Development / 开发

Source is currently distributed as ZIP archives. Extract the relevant archive locally, review its included configuration and dependencies, and follow any included build instructions. Exact build commands will be documented after verification. Do not deploy a server package to a public network before reviewing authentication, configuration and secrets.

## Roadmap / 路线图

- [ ] Move reviewed source archives into a readable, version-controlled source tree.
- [ ] Document reproducible web, Android and server builds.
- [ ] Improve editor usability, accessibility and mobile learning workflows.
- [ ] Add automated tests for editing, import/export and data recovery.
- [ ] Review third-party dependencies, assets and licensing.
- [ ] Document the knowledge package format and reusable interactive components.

## Contributing / 参与贡献

See [CONTRIBUTING.md](CONTRIBUTING.md) for suggested issue and contribution workflows. For security concerns see [SECURITY.md](SECURITY.md).

## License / 许可证

A project-wide open-source license has not yet been selected and verified. Public access to this repository does not itself grant permission to redistribute or modify its contents. Third-party components may have separate terms. The maintainer intends to review source ownership and dependencies before publishing a license.

Maintainer: [@hhgggffjh8-create](https://github.com/hhgggffjh8-create).
