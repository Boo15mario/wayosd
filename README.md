# wayosd

A transient volume and brightness on-screen display for Wayland that announces changes through speech (speech-dispatcher / Orca-friendly), built with GTK4 and gtk4-layer-shell.

## Why

On a MiracleWM / Access OS WM-edition session, pressing the volume or brightness keys needs feedback a screen-reader user can actually perceive: a brief visual OSD plus a spoken announcement of the new level. Neither existing piece does this — wayvol is a full mixer window you open on purpose, and waytray's status modules live inside its tray window. wayosd is the small, dedicated transient overlay that fills that gap.

## Usage

One process per keypress — it shows the overlay, speaks, and exits:

```sh
wayosd volume 45
wayosd brightness 70
wayosd volume 0 --no-speech     # silent
wayosd volume 45 --duration 2000  # show for 2 s instead of 1.5 s
```

- Visual: a layer-shell surface on the OVERLAY layer, anchored to the bottom of the screen, showing e.g. `Volume 45%` with a level bar. It never takes keyboard focus and hides itself after `--duration` ms (default 1500).
- Spoken: `Volume 45 percent` is sent to speech-dispatcher, via the Python `speechd` module when importable, otherwise via `spd-say`. Set `WAYOSD_NO_SPEECH=1` or pass `--no-speech` to suppress.

## Keybinding example (MiracleWM)

wayosd only displays and announces; pair it with whatever actually changes the level. With `wpctl`:

```yaml
custom_actions:
  - key: XF86AudioRaiseVolume
    action: custom
    command: >-
      sh -c 'wpctl set-volume @DEFAULT_AUDIO_SINK@ 5%+;
             wayosd volume $(wpctl get-volume @DEFAULT_AUDIO_SINK@ | awk "{printf \"%d\", \$2*100}")'
```

## Layer-shell note

libgtk-4 must not be linked before libgtk4-layer-shell, or layer-surface initialisation fails. Launch with the preload set:

```sh
LD_PRELOAD=/usr/lib64/libgtk4-layer-shell.so.0 wayosd volume 45
```

wayosd also tries to preload the library itself (via ctypes) before importing Gtk, which covers most cases; if the Gtk4LayerShell bindings are missing entirely it falls back to a plain (non-layer) window so the feedback still appears.

## Status

First working version, tested in a VM against miracle-wm 0.11.0 (Fedora 45 MiracleWM spin): the overlay rendered on screen (screendump-verified) and the announcement was handed to speech-dispatcher via spd-say.

## License

MIT — see [LICENSE](LICENSE).
