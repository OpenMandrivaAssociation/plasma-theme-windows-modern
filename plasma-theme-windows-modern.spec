Name:		plasma-theme-windows-modern
Version:	1.3.0
Release:	1
Summary:	Windows 11 theme for Plasma 6
License:	GPLv3 and GPLv2+
Group:		Graphical desktop/KDE
URL:		https://github.com/Jeysef/KDE-Windows-Modern
# Tag v1.3.0, commit bab4412f1b861500020a479bea97c1dc285f8d4a.
Source0:	%{name}-%{version}.tar.gz
# Plasma 6 loads a KPackage ahead of a plugin with the same id. The
# stock icons-only task manager is that KPackage and belongs to
# plasma-desktop, so the fork gets its own id. The panel layouts
# use the fork and fall back to the stock applet.
Patch0:		plasma-theme-windows-modern-icontasks-id.patch
BuildRequires:	cmake
BuildRequires:	gettext
BuildRequires:	gtk-update-icon-cache
BuildRequires:	ninja
BuildRequires:	python
BuildRequires:	cmake(ECM)
BuildRequires:	cmake(KF6Config)
BuildRequires:	cmake(KF6CoreAddons)
BuildRequires:	cmake(KF6GlobalAccel)
BuildRequires:	cmake(KF6I18n)
BuildRequires:	cmake(KF6IconThemes)
BuildRequires:	cmake(KF6ItemModels)
BuildRequires:	cmake(KF6JobWidgets)
BuildRequires:	cmake(KF6KIO)
BuildRequires:	cmake(KF6Notifications)
BuildRequires:	cmake(KF6Package)
BuildRequires:	cmake(KF6Service)
BuildRequires:	cmake(KF6WindowSystem)
BuildRequires:	cmake(KF6XmlGui)
BuildRequires:	cmake(KSysGuard)
BuildRequires:	cmake(LibNotificationManager)
BuildRequires:	cmake(Plasma)
BuildRequires:	cmake(PlasmaActivities)
BuildRequires:	cmake(PlasmaActivitiesStats)
BuildRequires:	cmake(PlasmaQuick)
BuildRequires:	cmake(Qt6Core)
BuildRequires:	cmake(Qt6DBus)
BuildRequires:	cmake(Qt6Gui)
BuildRequires:	cmake(Qt6Qml)
BuildRequires:	cmake(Qt6Quick)
BuildRequires:	cmake(Qt6QuickControls2)
BuildRequires:	cmake(Qt6Widgets)
Requires:	icon-theme-windows-modern = %{EVRD}
Requires:	plasma-desktop
Requires:	plasma-workspace
Requires:	qt-theme-kvantum
Recommends:	win10os-cursors

%description
Windows Modern is a Windows 11 look for Plasma 6. It includes the
global themes, desktop themes, Aurorae window decorations, color
schemes, a Kvantum theme, wallpapers, a centered taskbar layout,
and the start menu, search, task view, clock, and show-desktop
applets.

The icon-only task manager and the system tray are built from
source. The task manager is org.kde.windowsmodern.icontasks, so
the stock Plasma applet stays installed. The panel uses the fork
and falls back to the stock applet when the fork is absent.

The dark global theme includes its lock screen. The login greeter
is not installed. Snap layouts, snap keys, and the on-screen
display are KWin scripts and stay off until they are enabled.

Applying a global theme switches the widget style to Kvantum.
Choose Windows-modern in Kvantum Manager. The cursor theme is
Win10OS-cursors.

The wallpapers are photographs by Mahmoud Ramadan and Ace Visuals
Co, used under the Pexels License. See ATTRIBUTION.md.

%package -n icon-theme-windows-modern
Summary:	Windows 11 icon theme
License:	GPLv3
Group:		Graphical desktop/KDE
BuildArch:	noarch
Requires:	hicolor-icon-theme
Requires:	kf6-breeze-icons

%description -n icon-theme-windows-modern
Windows 11 icon theme selected by the Windows Modern global themes.
It is built from the Eleven, Fluent, Win11, and We10X themes. A
few fills come from the Fluentwin store item, which does not state
a license. See ATTRIBUTION.md.

%prep
%autosetup -p1 -n %{name}-%{version}

%build
set -e
pushd plasma/applets/org.kde.windowsmodern.systemtray
CMAKE_BUILD_DIR=build-systray
%cmake -G Ninja
%ninja_build
popd
pushd plasma/applets/org.kde.windowsmodern.icontasks
CMAKE_BUILD_DIR=build-icontasks
%cmake -G Ninja
%ninja_build
popd

%install
set -e
share=%{buildroot}%{_datadir}
DESTDIR=%{buildroot} cmake --install plasma/applets/org.kde.windowsmodern.systemtray/build-systray
DESTDIR=%{buildroot} cmake --install plasma/applets/org.kde.windowsmodern.icontasks/build-icontasks

mkdir -p "$share/aurorae/themes" "$share/color-schemes" "$share/Kvantum" \
	"$share/wallpapers" "$share/plasma/desktoptheme" \
	"$share/plasma/look-and-feel" "$share/plasma/layout-templates" \
	"$share/plasma/plasmoids" "$share/kwin/scripts" "$share/kwin/tabbox" \
	"$share/icons"

/bin/cp -a aurorae/. "$share/aurorae/themes/"
/bin/cp -a color-schemes/*.colors "$share/color-schemes/"
/bin/cp -a Kvantum/. "$share/Kvantum/"
/bin/cp -a wallpaper/. "$share/wallpapers/"

for theme in Windows-modern-dark Windows-modern-light; do
	/bin/cp -a "plasma/desktoptheme/$theme" "$share/plasma/desktoptheme/"
	case "$theme" in
	Windows-modern-dark)
		desc="Windows Modern Dark desktop theme for KDE Plasma 6."
		;;
	Windows-modern-light)
		desc="Windows Modern Light desktop theme for KDE Plasma 6."
		;;
	esac
	cat > "$share/plasma/desktoptheme/$theme/metadata.json" <<EOF
{
    "KPlugin": {
        "Authors": [
            {
                "Email": "jeysef@users.noreply.github.com",
                "Name": "Jeysef"
            }
        ],
        "Description": "$desc",
        "EnabledByDefault": true,
        "Id": "$theme",
        "License": "GPL-3.0",
        "Name": "$theme",
        "Version": "%{version}",
        "Website": "https://github.com/Jeysef/KDE-Windows-Modern"
    },
    "X-Plasma-API": "5.0"
}
EOF
done

for id in org.kde.windowsmodern.dark org.kde.windowsmodern.light; do
	dest="$share/plasma/look-and-feel/$id"
	mkdir -p "$dest"
	/bin/cp -a "plasma/look-and-feel/$id/metadata.json" \
		"plasma/look-and-feel/$id/metadata.desktop" \
		"plasma/look-and-feel/$id/contents" "$dest/"
done
# Store links would offer to download copies of themes this package
# already installs.
python - <<PY
import json, pathlib
root = pathlib.Path("$share/plasma/look-and-feel")
for path in root.glob("*/metadata.json"):
    data = json.loads(path.read_text())
    data.pop("X-KPackage-Dependencies", None)
    path.write_text(json.dumps(data, indent=4) + "\n")
PY

/bin/cp -a plasma/layout-templates/org.kde.windowsmodern.panel \
	"$share/plasma/layout-templates/"
/bin/cp -a plasma/kwinscripts/. "$share/kwin/scripts/"
/bin/cp -a plasma/windowswitcher/. "$share/kwin/tabbox/"

for id in org.kde.windowsmodern.startmenu org.kde.windowsmodern.search \
	org.kde.windowsmodern.showdesktop org.kde.windowsmodern.digitalclock \
	org.kde.windowsmodern.taskview; do
	dest="$share/plasma/plasmoids/$id"
	mkdir -p "$dest"
	/bin/cp -a "plasma/applets/$id/metadata.json" "$dest/"
	/bin/cp -a "plasma/applets/$id/contents" "$dest/"
done

/bin/cp -a icons/windows-modern "$share/icons/"
gtk-update-icon-cache -f "$share/icons/windows-modern"
find "$share/icons/windows-modern" -name icon-theme.cache -delete

loc="%{buildroot}%{_datadir}/locale/fr/LC_MESSAGES"
mkdir -p "$loc"
for po in po/fr/*.po; do
	domain=$(basename "$po" .po)
	if [ "$domain" = plasma_applet_org.kde.plasma.icontasks ]; then
		domain=plasma_applet_org.kde.windowsmodern.icontasks
	fi
	msgfmt -c -o "$loc/$domain.mo" "$po"
done

mkdir -p %{buildroot}%{_docdir}/%{name}
mkdir -p %{buildroot}%{_docdir}/icon-theme-windows-modern
/bin/cp -a LICENSE ATTRIBUTION.md AUTHORS CHANGELOG.md README.md \
	%{buildroot}%{_docdir}/%{name}/
/bin/cp -a LICENSE ATTRIBUTION.md \
	%{buildroot}%{_docdir}/icon-theme-windows-modern/
# Upstream artwork is mode 755. These are data files, not scripts.
find %{buildroot}%{_datadir} %{buildroot}%{_docdir} -type f -exec chmod 644 {} +

%files
%{_docdir}/%{name}
%{_libdir}/qt6/plugins/plasma/applets/org.kde.windowsmodern.systemtray.so
%{_libdir}/qt6/plugins/plasma/applets/org.kde.windowsmodern.icontasks.so
%{_datadir}/aurorae/themes/windows-modern-dark-aurorae
%{_datadir}/aurorae/themes/windows-modern-light-aurorae
%{_datadir}/color-schemes/WindowsModernDark.colors
%{_datadir}/color-schemes/WindowsModernLight.colors
%{_datadir}/Kvantum/Windows-modern
%{_datadir}/wallpapers/Windows-modern
%{_datadir}/plasma/desktoptheme/Windows-modern-dark
%{_datadir}/plasma/desktoptheme/Windows-modern-light
%{_datadir}/plasma/look-and-feel/org.kde.windowsmodern.dark
%{_datadir}/plasma/look-and-feel/org.kde.windowsmodern.light
%{_datadir}/plasma/layout-templates/org.kde.windowsmodern.panel
%{_datadir}/plasma/plasmoids/org.kde.windowsmodern.startmenu
%{_datadir}/plasma/plasmoids/org.kde.windowsmodern.search
%{_datadir}/plasma/plasmoids/org.kde.windowsmodern.showdesktop
%{_datadir}/plasma/plasmoids/org.kde.windowsmodern.digitalclock
%{_datadir}/plasma/plasmoids/org.kde.windowsmodern.taskview
%{_datadir}/kwin/scripts/org.kde.windowsmodern.osd
%{_datadir}/kwin/scripts/org.kde.windowsmodern.snapkeys
%{_datadir}/kwin/scripts/org.kde.windowsmodern.snaplayouts
%{_datadir}/kwin/tabbox/org.kde.windowsmodern.alttab
%{_datadir}/locale/fr/LC_MESSAGES/plasma_applet_org.kde.windowsmodern.digitalclock.mo
%{_datadir}/locale/fr/LC_MESSAGES/plasma_applet_org.kde.windowsmodern.icontasks.mo
%{_datadir}/locale/fr/LC_MESSAGES/plasma_applet_org.kde.windowsmodern.search.mo
%{_datadir}/locale/fr/LC_MESSAGES/plasma_applet_org.kde.windowsmodern.startmenu.mo
%{_datadir}/locale/fr/LC_MESSAGES/plasma_applet_org.kde.windowsmodern.systemtray.mo
%{_datadir}/locale/fr/LC_MESSAGES/plasma_applet_org.kde.windowsmodern.taskview.mo

%files -n icon-theme-windows-modern
%{_docdir}/icon-theme-windows-modern
%{_datadir}/icons/windows-modern
