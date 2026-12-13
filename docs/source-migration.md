# Source migration notes

The current repository imports the editable Web, Android and Server source archives into `web/`, `android/` and `server/`. Existing archives are retained unchanged for reference. The full archive also contains historical baseline files, QA results and generated builds; these are not required in the editable source tree.

The migration excluded original environment example values and screened for selected sensitive filename and token patterns. This is not a comprehensive source or license audit. Review embedded media, original authorship, third-party dependencies and Git history before relying on the project for production. Rotate any credentials found in previously published archives.

Build and test instructions are in the root README. GitHub Actions records actual build and test results. To serve the static project landing page, an administrator may enable Settings → Pages → Deploy from a branch → main → /docs. A live editor should only be published after functional checks.
