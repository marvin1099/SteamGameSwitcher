# Qt and PySide corresponding source

The standalone GUI release uses Qt 6.12.0, PySide6-Essentials 6.12.0, and
Shiboken 6.12.0 under their LGPL-3.0-only licensing option. These are
unmodified upstream libraries. The bundle inventory is included as
`QT-BUNDLE-CONTENTS.txt` and should be reviewed alongside the LGPL-module
check in `scripts/check_qt_bundle.py`.

The corresponding source is available at no charge from these versioned
upstream locations:

- **Qt 6.12.0 source archive:** <https://download.qt.io/official_releases/qt/6.12/6.12.0/single/qt-everywhere-src-6.12.0.tar.xz>
- **PySide/Shiboken 6.12.0 source tag:** <https://code.qt.io/cgit/pyside/pyside-setup.git/tree/?h=v6.12.0>
- **Steam Game Switcher source and release build workflow:** <https://codeberg.org/marvin1099/SteamGameSwitcher>

The standalone archive keeps Qt shared libraries in the PyInstaller onedir
folder, separate from the application executable. The SGS source and release
workflow provide the application code and build recipe used to rebuild the
application with a compatible modified Qt library.

The LGPLv3 and GPLv3 license texts are included in the archive under
`licenses/`; LGPLv3 section 4(b) calls for both texts.
