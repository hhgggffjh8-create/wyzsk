# Knowledge Studio Android

Android 宿主使用 Kotlin、Gradle 与 WebView，本地网页运行资源随 APK 一起打包。

## 从当前源码构建

需要 JDK 17 或 21、Android SDK Platform 35、Node.js 22.12+ 或 24、Python 3。

在仓库根目录执行：

```sh
npm --prefix web ci
npm --prefix web run build
python3 scripts/sync_android_assets.py
cd android
./gradlew :app:assembleDebug
```

Windows 使用 `gradlew.bat`，Python 命令可使用 `py -3`。使用 Android Studio 时打开本目录。默认输出为 `app/build/outputs/apk/debug/app-debug.apk`。

回到仓库根目录可验证 APK 中网页资源的 SHA-256 与本次网页构建完全一致：

```sh
python3 scripts/sync_android_assets.py --apk android/app/build/outputs/apk/debug/app-debug.apk
```

CI 会自动执行同步和 APK 校验。仓库中已有的 assets 是历史候选资源；不要在修改网页源码后跳过同步步骤。

## 真机测试

备份原有应用数据后，在授权测试设备上使用 ADB 安装调试 APK。签名不同的同包名应用可能无法直接覆盖安装，不要为了测试擅自删除原有数据。调试签名不用于正式分发。

参见 [验收指南](../docs/verification.md)、[架构说明](../docs/architecture.md) 和 [知识包格式](../docs/knowledge-package-format.md)。构建通过不代表真机上的文件权限、分享、相机、媒体和横竖屏功能均已验证。
