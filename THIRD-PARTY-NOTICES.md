# Third-party notices

This file applies to the standalone release archives. It is included with each
archive along with the project license and the license texts under `licenses/`.
The Qt/PySide license choice for these builds is the **LGPL-3.0-only** option
offered by the distributed Qt for Python packages. The release build checks for
known Qt modules offered only under GPL; each archive includes an inventory so
the collected files can be reviewed.

Steam Game Switcher itself is licensed under AGPL-3.0-only; see [LICENSE](LICENSE).
AGPLv3 is compatible with the LGPLv3 option for a combined work; the application
source remains AGPL-3.0-only. Qt/PySide and Shiboken components are conveyed
under the selected LGPL-3.0-only option and their source is linked below. The
Qt libraries are dynamically linked in the onedir bundle. The exact Qt/PySide
files in each platform archive are listed in `QT-BUNDLE-CONTENTS.txt`.

## Qt for Python and Qt

The release build uses the locked versions of:

- `PySide6-Essentials` 6.12.0 — LGPL-3.0-only option.
- `shiboken6` 6.12.0 — LGPL-3.0-only option.
- Qt 6.12.0 framework libraries and plugins — LGPL-3.0-only option;
  module-specific third-party terms remain applicable.

The LGPL-3.0 and GPL-3.0 license texts are included in `licenses/`. LGPLv3
section 4(b) requires a copy of the GNU GPL as well as the LGPL text. See
[QT-CORRESPONDING-SOURCE.md](QT-CORRESPONDING-SOURCE.md) for the exact
Qt/PySide source versions and public source locations.

Qt contains third-party components with their own licenses and notices. The
components vary with the files collected into each platform build; consult the
bundle inventory and the [Qt 6.12 third-party license list](https://doc.qt.io/qt-6.12/licenses-used-in-qt.html).
Only attributions for components actually present in a given archive apply.

## Other bundled components

- `platformdirs` 4.14.7 — MIT License.
- `vdf` 3.4 — MIT License.
- `pyinstaller-hooks-contrib` 2026.10 — GPL-2.0-or-later for build-time hooks;
  Apache-2.0 for runtime hooks included in generated executables. Its
  distribution license bundle is included in `licenses/`.
- CPython 3.12 — Python Software Foundation License; text included in
  `licenses/Python-3.12.16-LICENSE.txt`.
- PyInstaller 6.22.3 — GPL-2.0-or-later with the Bootloader Exception for
  generated executables; its license terms are included in
  `licenses/PyInstaller-COPYING.txt`.
- Linux builds may bundle ICU and `libstdc++` runtime libraries. Their license
  terms and versions vary by build host; the ICU and GCC Runtime Library
  Exception license texts are included in `licenses/`.
- Windows builds bundle the Microsoft Visual C++ runtime libraries (for
  example `MSVCP140.dll` and `VCRUNTIME140.dll`) and Qt's software OpenGL
  fallback `opengl32sw.dll`, which is built from Mesa. See
  [Microsoft redistribution terms](https://learn.microsoft.com/en-us/cpp/windows/determining-which-dlls-to-redistribute)
  and the [Mesa license](https://docs.mesa3d.org/license.html).

The exact MIT license texts for `platformdirs` and `vdf` are included as
`licenses/platformdirs-MIT.txt` and `licenses/vdf-MIT.txt`.

Additional references:

- [ICU licensing](https://icu.unicode.org/license)
- [GCC Runtime Library Exception](https://gcc.gnu.org/onlinedocs/libstdc++/manual/license.html)
- [PyInstaller license and exception](https://pyinstaller.org/en/stable/license.html)
- [Python license](https://docs.python.org/3/license.html)

This notice is not legal advice. Review the generated inventory and upstream
Qt attributions whenever the locked versions or collected bundle contents
change.
