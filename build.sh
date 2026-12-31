#!/bin/sh
# Usage: sh build.sh [arm64|x86_64]   (run on a Mac; defaults to this Mac's chip)
set -e
cd "$(dirname "$0")"
ARCH="${1:-$(uname -m)}"
case "$ARCH" in arm64) PYARCH=aarch64 ;; x86_64) PYARCH=x86_64 ;; *) echo "Use arm64 or x86_64"; exit 1 ;; esac
URL="https://github.com/astral-sh/python-build-standalone/releases/download/20261211/cpython-3.12.16%2B20261211-$PYARCH-apple-darwin-install_only_stripped.tar.gz"
OUT="dist/$ARCH"; APP="$OUT/Waypoint.app/Contents"; TAR="build/python-$ARCH.tar.gz"
rm -rf "$OUT" "build/tools-$ARCH" && mkdir -p "$APP/MacOS" "$APP/Resources" build
[ -f "$TAR" ] || curl -fL "$URL" -o "$TAR"
tar xzf "$TAR" -C "$APP/Resources"
PY="$APP/Resources/python/bin/python3"
"$PY" -m pip install -r src/requirements.txt
cp src/* "$APP/Resources/"
cp packaging/Info.plist "$APP/"
cp packaging/launcher.sh "$APP/MacOS/Waypoint"
chmod +x "$APP/MacOS/Waypoint"
"$PY" -m pip install -q --target "build/tools-$ARCH" dmgbuild
PYTHONPATH="build/tools-$ARCH" "$PY" -B -m dmgbuild -s packaging/dmg.py -D app="$OUT/Waypoint.app" Waypoint "dist/Waypoint-$ARCH.dmg"
echo "Built dist/Waypoint-$ARCH.dmg"
