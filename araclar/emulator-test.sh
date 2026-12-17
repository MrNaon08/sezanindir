#!/bin/bash
# Sanal Android telefonda son APK'yı kurup açar, sonucu raporlar.
set -x
adb wait-for-device
adb shell 'while [ "$(getprop sys.boot_completed)" != "1" ]; do sleep 2; done'
sleep 20
adb install -r sezan-akademi.apk 2>&1 | tail -1 > kurulum.txt
adb logcat -c
adb shell am start -W -n com.sezanakademi.app/com.google.androidbrowserhelper.trusted.LauncherActivity > baslat.txt 2>&1
sleep 4
adb shell dumpsys activity activities | grep -E "topResumed" | head -2 > ust1.txt
sleep 30
adb shell dumpsys activity activities | grep -E "topResumed" | head -2 > ust2.txt
adb logcat -d -v brief > tum.txt
APID=$(grep -m1 -oE "Start proc [0-9]+:com.sezanakademi.app" tum.txt | grep -oE "[0-9]+")
grep -E "\( *$APID\)|ActivityTaskManager: (START|Displayed)|^./cr_|AndroidRuntime|FATAL" tum.txt | grep -vE "GraphicsEnvironment|nativeloader|ProfileInstaller|ziparchive|ApplicationLoaders|AppCompatDelegate" | cut -c1-220 | head -70 > log.txt
adb exec-out screencap -p > ekran.png
{
  echo "KURULUM: $(cat kurulum.txt)"
  echo "4sn: $(cat ust1.txt | tr -s ' ')"
  echo "34sn: $(cat ust2.txt | tr -s ' ')"
  cat log.txt
} > rapor.txt
exit 0
