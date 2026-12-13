#!/usr/bin/env bash
set -eu
apk=${1:?supply the APK path}
out=${2:-device-results}
mkdir -p "$out"
adb get-state
adb shell getprop ro.product.model > "$out/model.txt"
adb shell getprop ro.build.version.release > "$out/android.txt"
adb install -r "$apk"
adb shell am start -W -n studio.knowledge/.MainActivity > "$out/startup.txt"
rotation=$(adb shell settings get system user_rotation | tr -d '\r')
auto=$(adb shell settings get system accelerometer_rotation | tr -d '\r')
restore() { adb shell settings put system accelerometer_rotation "$auto"; adb shell settings put system user_rotation "$rotation"; }
trap restore EXIT
adb shell settings put system accelerometer_rotation 0
for r in 0 1; do
    adb shell settings put system user_rotation "$r"
    sleep 3
    adb shell pidof studio.knowledge
    adb exec-out screencap -p > "$out/rotation-$r.png"
    adb shell uiautomator dump /sdcard/window.xml >/dev/null
    adb pull /sdcard/window.xml "$out/rotation-$r.xml"
done
adb shell dumpsys meminfo studio.knowledge > "$out/memory.txt"
adb shell dumpsys gfxinfo studio.knowledge > "$out/frames.txt"
adb shell dumpsys sensorservice > "$out/sensors.txt"
