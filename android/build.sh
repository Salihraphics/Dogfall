#!/bin/bash
# Builds and signs DOGFALL.apk without Gradle. Needs ANDROID_HOME (platform 35, build-tools 35), JDK 17+, node.
# KEYSTORE may point at an existing key (alias dogfall, password in KEYPASS); a local one is made otherwise. Never commit it.
set -euo pipefail
cd "$(dirname "$0")"; : "${ANDROID_HOME:?}"; BT=$(ls -d "$ANDROID_HOME"/build-tools/* | sort -V | tail -1); J=$ANDROID_HOME/platforms/android-35/android.jar
K=${KEYSTORE:-$PWD/local.keystore}; export KEYPASS=${KEYPASS:-android}
rm -rf out; mkdir -p out/{cls,dex,assets}; (cd ../game && node build.mjs)
cp -r ../game/dist out/assets/www; rm -f out/assets/www/viewer.html out/assets/www/assets/f16_lod2.glb
"$BT/aapt2" compile --dir res -o out/res.zip
"$BT/aapt2" link -o out/base.apk -I "$J" --manifest AndroidManifest.xml -A out/assets out/res.zip
javac -nowarn --release 17 -cp "$J" -d out/cls $(find java -name '*.java') 2>&1 | grep -v '^Note' || true
"$BT/d8" --release --min-api 26 --lib "$J" --output out/dex $(find out/cls -name '*.class')
(cd out/dex && zip -q ../base.apk classes.dex)
"$BT/zipalign" -f -p 4 out/base.apk out/aligned.apk
[ -f "$K" ] || keytool -genkeypair -keystore "$K" -storepass "$KEYPASS" -keypass "$KEYPASS" -alias dogfall -keyalg RSA -keysize 2048 -validity 10000 -dname CN=DOGFALL
"$BT/apksigner" sign --ks "$K" --ks-pass env:KEYPASS --out out/DOGFALL.apk out/aligned.apk
"$BT/apksigner" verify --verbose out/DOGFALL.apk | head -4; ls -la out/DOGFALL.apk
