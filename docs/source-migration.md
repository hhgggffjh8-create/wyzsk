# Source migration and release checklist

The current ZIP files are preserved as published artifacts. Do not expand them into the public source tree automatically.

1. Run `python scripts/verify_artifacts.py` from the repository root.
2. Run `python scripts/audit_archives.py` for a non-executing archive inventory. This limited scan is not a security audit and cannot establish the absence of secrets.
3. In an isolated local directory, manually review the archive paths, source, dependency manifests, credentials, private assets, signing keys, generated files and licenses before extracting or executing anything. Rotate exposed credentials if found, including in Git history.
4. Select the canonical web, Android and server sources and remove duplicate/generated material. Preserve original ZIP downloads.
5. Import only reviewed files in a separate pull request; document the exact build commands from the actual source. Do not assert that a build passed without running it.
6. Confirm project ownership, third-party license obligations and commercial goals before adding the project's LICENSE.
7. Test editor startup, knowledge package creation, editing, import/export, recovery and mobile layout using non-sensitive fixtures before publishing a runnable web demo or stable release.

## Proposed layout

- `web/`: reviewed web source
- `android/`: reviewed Android source
- `server/`: reviewed server source
- `releases/`: existing distribution archives
- `docs/`: documentation and project landing page

These source directories are planned, not yet imported.

## Project landing page

The static page at `docs/index.html` can be served by GitHub Pages after a repository administrator enables **Settings → Pages → Deploy from a branch → main → /docs**. Do not claim a public Pages URL until deployment succeeds. The page links to candidate downloads; it does not execute the unreviewed editor.
