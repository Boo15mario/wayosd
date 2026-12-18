# wayosd

A transient volume and brightness on-screen display for Wayland that announces changes through speech (speech-dispatcher / Orca-friendly), built with GTK4 and gtk4-layer-shell.

## Why

On a MiracleWM / Access OS WM-edition session, pressing the volume or brightness keys needs feedback a screen-reader user can actually perceive: a brief visual OSD plus a spoken announcement of the new level. Neither existing piece does this — wayvol is a full mixer window you open on purpose, and waytray's status modules live inside its tray window. wayosd is the small, dedicated transient overlay that fills that gap.

## Design notes

- GTK4 layer-shell overlay: appears briefly on volume/brightness changes, then hides; never takes keyboard focus.
- Level changes are also sent to speech (speech-dispatcher) so the new value is heard, not just seen.
- Intended to be driven by the session's keybindings and by PipeWire / brightness state changes, not to be a mixer itself — mixing stays in wayvol.

## Status

Initial scaffold — no code yet.

## License

MIT — see [LICENSE](LICENSE).
