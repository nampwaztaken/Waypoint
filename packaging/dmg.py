# Layout for dmgbuild
format = "UDZO"
files = [defines["app"]]  # set by build.sh
symlinks = {"Applications": "/Applications"}
background = "packaging/background.png"
window_rect = ((200, 200), (640, 400))
icon_size = 112
icon_locations = {"Waypoint.app": (160, 200), "Applications": (480, 200)}
