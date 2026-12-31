#!/bin/sh
cd "$(dirname "$0")" || exit 1
[ -x venv/bin/python ] && venv/bin/python -c 'import pymobiledevice3' 2>/dev/null || {
  python3 -m venv venv && venv/bin/pip install -r src/requirements.txt; } || exit 1
exec venv/bin/python src/waypoint.py
