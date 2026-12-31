#!/bin/sh
RES="$(cd "$(dirname "$0")/../Resources" && pwd)"
DATA="$HOME/Library/Application Support/Waypoint"
mkdir -p "$DATA"
curl -s -o /dev/null http://127.0.0.1:8765/ && { osascript -e 'display dialog "Waypoint is already open." buttons {"OK"}'; exit 0; }
exec "$RES/python/bin/python3" -B "$RES/waypoint.py" >"$DATA/log.txt" 2>&1
