#!/bin/bash
# Sanal Android telefonda APK'yı kurup açar, sonucu raporlar.
set -x
adb wait-for-device
adb shell 'while [ "$(getprop sys.boot_completed)" != "1" ]; do sleep 2; done'
adb shell pm list packages | grep -iE "chrome|webview|browser" > paketler.txt
adb install -r sezan-akademi.apk 2>&1 | tail -2 > kurulum.txt
adb logcat -c
adb shell am start -W -n com.sezanakademi.app/com.google.androidbrowserhelper.trusted.LauncherActivity > baslat.txt 2>&1
sleep 30
adb shell dumpsys activity activities | grep -E "ResumedActivity|topResumed" | head -5 > ust.txt
adb logcat -d > tum.txt
grep -vE "WindowManagerShell|GraphicsEnvironment|nativeloader|SdkSandbox|SafetyLabel" tum.txt | grep -E "AndroidRuntime|FATAL|TWA|Twa|androidbrowserhelper|sezanakademi|ActivityTaskManager|cr_|CustomTabs|Verif|DigitalAsset|Toast|Exception" | cut -c1-260 | tail -150 > log.txt
adb exec-out screencap -p > ekran.png
{
  echo "== Paketler"; cat paketler.txt
  echo "== Kurulum"; cat kurulum.txt
  echo "== Başlat"; cat baslat.txt
  echo "== Üstteki ekran"; cat ust.txt
  echo "== Log"; cat log.txt
} > rapor.txt
exit 0
