Name:           wayosd
Version:        0.1.0
Release:        1%{?dist}
Summary:        Transient volume/brightness OSD that announces via speech

License:        MIT
URL:            https://github.com/Boo15mario/wayosd
Source0:        %{name}-%{version}.tar.gz

BuildArch:      noarch
Requires:       python3
Requires:       python3-gobject
Requires:       gtk4
Requires:       gtk4-layer-shell
Requires:       speech-dispatcher-utils

%description
Wayosd is a transient volume and brightness on-screen display for
Wayland that also announces the new level through
speech-dispatcher, so a volume or brightness keypress on the
Access OS WM edition (MiracleWM) gives feedback a screen-reader
user can actually perceive: a brief visual overlay plus a spoken
announcement through the same speech stack Orca uses.

One process per keypress, designed for MiracleWM custom_actions
keybinds: "wayosd volume 45" shows a layer-shell overlay on the
OVERLAY layer (never taking keyboard focus) for about 1.5 seconds,
speaks "Volume 45 percent" via the speechd module or spd-say, and
exits. It only displays and announces; pair it with whatever
actually changes the level, e.g. wpctl.

This package is built for Access OS, a Fedora Remix. It is not
provided or supported by the Fedora Project.

%prep
%autosetup -n %{name}-%{version}

%build
# Nothing to build - a single pure-Python program, installed as-is.

%install
install -d %{buildroot}%{_bindir}
install -p -m 0755 wayosd.py %{buildroot}%{_bindir}/wayosd

%files
%license LICENSE
%doc README.md
%{_bindir}/wayosd

%changelog
* Fri Dec 18 2026 Alek Don Balaberda <alek@boo15mario.com> - 0.1.0-1
- Initial package of Wayosd 0.1.0 for the Access OS COPR: the
  VM-tested transient volume/brightness OSD with speech-dispatcher
  announcements, installed as /usr/bin/wayosd.
