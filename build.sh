#!/bin/sh
# Builds dist/Waypoint.app with its own Python. Run on an Apple Silicon Mac.
set -e
cd "$(dirname "$0")"
URL="https://github.com/astral-sh/python-build-standalone/releases/download/20261211/cpython-3.12.16%2B20261211-aarch64-apple-darwin-install_only_stripped.tar.gz"
APP=dist/Waypoint.app/Contents
rm -rf dist && mkdir -p "$APP/MacOS" "$APP/Resources" build
[ -f build/python.tar.gz ] || curl -fL "$URL" -o build/python.tar.gz
tar xzf build/python.tar.gz -C "$APP/Resources"
"$APP/Resources/python/bin/python3" -m pip install -r src/requirements.txt
cp src/* "$APP/Resources/"
cp packaging/Info.plist "$APP/"
cp packaging/launcher.sh "$APP/MacOS/Waypoint"
chmod +x "$APP/MacOS/Waypoint"
ditto -c -k --keepParent dist/Waypoint.app dist/Waypoint-mac-arm64.zip
echo "Built dist/Waypoint.app"
