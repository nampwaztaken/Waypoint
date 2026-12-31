# Waypoint

A Mac app for setting a test location on your own iPhone, for app development and testing.

## Features
Click-to-set location, place search, saved spots, GPX route playback, and restoring the real location.

## Requirements
- Apple Silicon or Intel Mac (each needs its own build), or Linux (experimental, runs in the browser, needs `usbmuxd`)
- iPhone connected by USB, trusted, with Developer Mode on
- Internet connection for the map, search and device preparation

## Build
```sh
sh build.sh          # this Mac's chip
sh build.sh x86_64   # Intel (on Apple Silicon this needs Rosetta)
```
Each build creates `dist/Waypoint-<chip>.dmg`. It is not signed or notarised, so macOS asks you to allow it under System Settings → Privacy & Security.

## Linux
```sh
sh run-linux.sh
```

## Run from source
```sh
python3 -m venv venv && venv/bin/pip install -r src/requirements.txt
venv/bin/python src/waypoint.py
```

## Use
Connect the iPhone, press **Prepare iPhone**, pick a spot and press **Set location**. Press **Restore real location** when you finish.

## Responsible use
Use it only on devices you own or are allowed to test. Faking your location can break the terms of games and other apps and get accounts banned.

## Credits and licence
GPL-3.0-or-later. Built on [pymobiledevice3](https://github.com/doronz88/pymobiledevice3), [pywebview](https://pywebview.flowrl.com) and [Leaflet](https://leafletjs.com). Map tiles © Esri; search by OpenStreetMap Nominatim. Each service has its own usage terms. Waypoint is not affiliated with Apple.

<img width="400" height="280" alt="e7e350bb8ef2de1a64711fd5a93aaee3519bb873" src="https://github.com/user-attachments/assets/4fef1635-6c5b-4c64-8be9-295e60372553" />
