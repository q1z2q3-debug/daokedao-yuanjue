#!/usr/bin/env bash
# 本地出包：aapt2 → javac → d8 → zipalign → apksigner（release 统一证书），不经 gradle。
# 用法：在 dist/apk-lengyan/ 内执行  SDK_ROOT=/home/user/apkbuild/sdk ./build.sh
set -euo pipefail
cd "$(dirname "$0")"

SDK_ROOT=${SDK_ROOT:-/home/user/apkbuild/sdk}
JAVA_HOME=${JAVA_HOME:-/home/user/apkbuild/jdk17}
JAR="$SDK_ROOT/platforms/android-35/android.jar"
BT="$SDK_ROOT/build-tools/35.0.0"
KS=${APK_KS:-/home/user/keys/runze-release.keystore}
KSP=${APK_PASS:-runze2026}
ALIAS=runze

read -r CODE NAME PKG OUT < <(python3 - <<'PY'
import json
c = json.load(open('apk-config.json', encoding='utf-8'))
print(c['version_code'], c['version_name'], c['package'], c.get('out', 'apk'))
PY
)
OUTFILE="../../dist/${OUT}-v${NAME}.apk"

rm -rf build && mkdir -p build/res build/gen build/classes build/dex

"$BT/aapt2" compile --dir app/src/main/res -o build/res/resources.zip
"$BT/aapt2" link -o build/unsigned.apk \
  -I "$JAR" --manifest app/src/main/AndroidManifest.xml -A app/src/main/assets \
  --java build/gen --min-sdk-version 21 --target-sdk-version 35 \
  --version-code "$CODE" --version-name "$NAME" build/res/resources.zip

"$JAVA_HOME/bin/javac" -source 11 -target 11 -encoding UTF-8 -classpath "$JAR" \
  -d build/classes $(find app/src/main/java build/gen -name '*.java')

"$BT/d8" --lib "$JAR" --min-api 21 --release --output build/dex $(find build/classes -name '*.class')

python3 - <<'PY'
import os, zipfile
src = 'build/dex/classes.dex'
with zipfile.ZipFile('build/unsigned.apk', 'a', zipfile.ZIP_DEFLATED) as z:
    z.write(src, 'classes.dex')
PY

"$BT/zipalign" -p -f 4 build/unsigned.apk build/aligned.apk

"$BT/apksigner" sign --ks "$KS" --ks-pass "pass:$KSP" --key-pass "pass:$KSP" --ks-key-alias "$ALIAS" \
  --v1-signing-enabled true --v2-signing-enabled true --v3-signing-enabled true \
  --out "$OUTFILE" build/aligned.apk

"$BT/apksigner" verify --print-certs "$OUTFILE" | head -4
ls -l "$OUTFILE"
sha256sum "$OUTFILE"
