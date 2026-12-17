#!/bin/bash
# Rebuild HarshDigitalMono.apk from src/ (toolchain symlinked from ../watchface-build/tools)
set -e
cd "$(dirname "$0")"
BT=tools/bt/android-15
export PATH="$PWD/tools/jre/bin:$PATH"
python3 gen_assets.py 2>/dev/null || ~/workspace/venv/bin/python gen_assets.py
tools/jre/bin/java -jar tools/wff-validator.jar 1 src/res/raw/watchface.xml
mkdir -p build
$BT/aapt2 compile --dir src/res -o build/compiled.zip
$BT/aapt2 link -I tools/plat/android-35/android.jar --manifest src/AndroidManifest.xml -o build/unsigned.apk build/compiled.zip
$BT/zipalign -f -p 4 build/unsigned.apk build/aligned.apk
[ -f build/debug.keystore ] || keytool -genkeypair -keystore build/debug.keystore -storepass android -keypass android -alias androiddebugkey -keyalg RSA -keysize 2048 -validity 10000 -dname "CN=Android Debug,O=Android,C=US"
$BT/apksigner sign --ks build/debug.keystore --ks-pass pass:android --key-pass pass:android --out HarshDigitalMono.apk build/aligned.apk
$BT/apksigner verify HarshDigitalMono.apk && echo "Built HarshDigitalMono.apk"
