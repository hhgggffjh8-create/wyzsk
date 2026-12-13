# Verification and release readiness / 测试与发布验收

Knowledge Studio is an early-stage RC136 / VS36 project. This document explains how to reproduce the checks rather than assuming a candidate release is stable.

## Build and test

From the repository root:

```sh
python3 scripts/verify_artifacts.py
python3 server/tests/server.py
cd web
npm ci
npm run build
cd ..
python3 -m pip install playwright==1.51.0
python3 -m playwright install chromium
python3 tests/browser_smoke.py
```

The browser suite also checks the sample package codec and uses actual UI buttons to cancel and create a knowledge package, then polls the committed IndexedDB record using read-only transactions and confirms that the same package ID, title, initial board ID and count survive reload. Avoid async predicates with Playwright 1.51 `wait_for_function`: a Promise is truthy even if it later resolves to false. Do not call the application's restore routine to poll storage: it also changes revision and recovery state. The suite also checks that a newly created package has been saved before the editor opens in normal conditions. In a separate final scenario, the test closes its own database handle and verifies a warning appears while the unsaved package remains open for backup. These are scoped regression tests, not a complete editor test suite.

The browser smoke workflow pins Ubuntu 24.04 for compatibility with the tested Playwright version. Screenshots are produced from real browser sessions and attached to workflow runs when available. These are desktop and mobile viewport checks, not Android hardware tests.

Android debug build (JDK 17, Android SDK 35; run from the repository root):

```sh
npm --prefix web ci
npm --prefix web run build
python3 scripts/sync_android_assets.py
cd android
./gradlew :app:assembleDebug
```

From the repository root, verify APK asset parity with `python3 scripts/sync_android_assets.py --apk android/app/build/outputs/apk/debug/app-debug.apk`.

## Manual release gates

- [ ] Create a knowledge package, add media and boards, edit and preview.
- [ ] Export, import, reload and recover a package without losing data.
- [ ] Verify desktop and mobile layouts, keyboard and touch interaction.
- [ ] Install the Android debug build on a test device; verify navigation, storage, permissions and rotation.
- [ ] Review dependency notices, bundled assets and any historical archive credentials.
- [ ] Verify published download checksums and record the tested commit.

See [actual GitHub Actions results](https://github.com/hhgggffjh8-create/wyzsk/actions). A passing build does not imply full functional coverage or a security audit.

## Developer use

Start with a minimal knowledge package using non-sensitive data. Report reproducible issues with the commit, environment, steps and expected behavior. See [CONTRIBUTING.md](../CONTRIBUTING.md).
