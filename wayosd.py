#!/usr/bin/env python3
#
# wayosd - a transient on-screen display for volume / brightness that
# also announces the new level through speech-dispatcher, so the change
# is heard (via Orca's speech stack) as well as seen.
#
# Usage (one process per keypress, designed for MiracleWM
# custom_actions keybinds):
#
#   wayosd volume 45
#   wayosd brightness 70
#   wayosd volume 0 --no-speech
#
# The overlay is a GTK4 layer-shell surface (OVERLAY layer, no keyboard
# focus) that shows "<Kind> <value>%" plus a level bar for ~1.5 s and
# then exits. The spoken text is "Volume 45 percent" etc., sent to
# speech-dispatcher through the python speechd module when available,
# falling back to the spd-say command.
#
# Layer-shell note (learned from the Access OS GTK shell prototype):
# libgtk-4 must not be linked before libgtk4-layer-shell, or layer
# surface initialisation fails. Launch with
#   LD_PRELOAD=/usr/lib64/libgtk4-layer-shell.so.0 wayosd ...
# (this script also tries to preload the library itself via ctypes
# before importing Gtk, which covers most cases). If the layer-shell
# bindings are unavailable the OSD falls back to a plain window.
#
# MIT license - see LICENSE.

import argparse
import ctypes
import os
import subprocess
import sys

# Try to get libgtk4-layer-shell linked before GTK (see header note).
for _cand in ("/usr/lib64/libgtk4-layer-shell.so.0",
              "/usr/lib/libgtk4-layer-shell.so.0"):
    if os.path.exists(_cand):
        try:
            ctypes.CDLL(_cand, mode=ctypes.RTLD_GLOBAL)
        except OSError:
            pass
        break

import gi  # noqa: E402

gi.require_version("Gtk", "4.0")
from gi.repository import GLib, Gtk  # noqa: E402

LayerShell = None
try:
    gi.require_version("Gtk4LayerShell", "1.0")
    from gi.repository import Gtk4LayerShell as LayerShell  # noqa: E402
except Exception:
    LayerShell = None

KIND_LABEL = {"volume": "Volume", "brightness": "Brightness"}


def speak(text):
    """Announce text via speech-dispatcher. Returns the path used."""
    try:
        import speechd
        client = speechd.SSIPClient("wayosd")
        try:
            client.speak(text)
        finally:
            client.close()
        return "speechd"
    except Exception:
        pass
    try:
        subprocess.Popen(["spd-say", text],
                         stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL)
        return "spd-say"
    except Exception as e:
        print("wayosd: speech failed: %r" % e, file=sys.stderr)
        return None


CSS = b"""
window { background-color: rgba(20, 20, 20, 0.82); border-radius: 14px; }
label { color: white; font-size: 22px; font-weight: bold; }
levelbar trough { min-height: 10px; border-radius: 5px; }
levelbar block.filled { background-color: #3584e4; border-radius: 5px; }
"""


def build_window(text, value):
    win = Gtk.Window()
    win.set_title("wayosd")
    win.set_decorated(False)
    win.set_resizable(False)

    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
    box.set_margin_top(18)
    box.set_margin_bottom(18)
    box.set_margin_start(26)
    box.set_margin_end(26)

    label = Gtk.Label(label=text)
    label.set_accessible_name(text) if hasattr(label, "set_accessible_name") else None
    box.append(label)

    bar = Gtk.LevelBar()
    bar.set_min_value(0)
    bar.set_max_value(100)
    bar.set_value(value)
    bar.set_size_request(240, 10)
    box.append(bar)

    win.set_child(box)

    provider = Gtk.CssProvider()
    provider.load_from_data(CSS)
    Gtk.StyleContext.add_provider_for_display(
        win.get_display(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

    if LayerShell is not None:
        LayerShell.init_for_window(win)
        LayerShell.set_namespace(win, "wayosd")
        LayerShell.set_layer(win, LayerShell.Layer.OVERLAY)
        LayerShell.set_anchor(win, LayerShell.Edge.BOTTOM, True)
        LayerShell.set_margin(win, LayerShell.Edge.BOTTOM, 140)
        LayerShell.set_keyboard_mode(win, LayerShell.KeyboardMode.NONE)
        LayerShell.set_exclusive_zone(win, -1)
    return win


def main():
    ap = argparse.ArgumentParser(prog="wayosd")
    ap.add_argument("kind", choices=sorted(KIND_LABEL))
    ap.add_argument("value", type=int, help="level, 0-100")
    ap.add_argument("--duration", type=int, default=1500,
                    help="milliseconds to show the overlay (default 1500)")
    ap.add_argument("--no-speech", action="store_true",
                    help="do not announce via speech-dispatcher")
    args = ap.parse_args()

    value = max(0, min(100, args.value))
    label = KIND_LABEL[args.kind]
    text = "%s %d%%" % (label, value)
    spoken = "%s %d percent" % (label, value)

    if not args.no_speech and not os.environ.get("WAYOSD_NO_SPEECH"):
        used = speak(spoken)
        print("wayosd: speech via %s: %r" % (used, spoken), flush=True)
    print("wayosd: showing %r (layer-shell=%s)" %
          (text, LayerShell is not None), flush=True)

    win = build_window(text, value)
    loop = GLib.MainLoop()

    def hide_and_quit():
        win.set_visible(False)
        loop.quit()
        return False

    win.set_visible(True)
    GLib.timeout_add(args.duration, hide_and_quit)
    loop.run()
    return 0


if __name__ == "__main__":
    sys.exit(main())
