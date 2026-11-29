import stat
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest


def test_release_archive_contains_project_and_dependency_notices(tmp_path):
    project_root = Path(__file__).resolve().parents[1]
    script = project_root / "scripts" / "package_release.py"
    (tmp_path / "pyproject.toml").write_text('[project]\nversion = "1.2.3"\n', encoding="utf-8")
    executable = tmp_path / "dist" / "sgs" / "sgs"
    executable.parent.mkdir(parents=True)
    executable.write_bytes(b"frozen executable")
    (executable.parent / "_internal" / "PySide6" / "Qt" / "lib").mkdir(parents=True)
    qt_library = executable.parent / "_internal" / "PySide6" / "Qt" / "lib" / "libQt6Core.so"
    qt_library.write_bytes(b"Qt library")
    for filename in (
        "README.md",
        "LICENSE",
        "THIRD-PARTY-NOTICES.md",
        "QT-CORRESPONDING-SOURCE.md",
    ):
        (tmp_path / filename).write_text(filename, encoding="utf-8")
    (tmp_path / "licenses").mkdir()
    for name in (
        "Apache-2.0.txt",
        "GPL-3.0-only.txt",
        "LGPL-3.0-only.txt",
        "PyInstaller-COPYING.txt",
        "PyInstaller-Hooks-LICENSE.txt",
        "platformdirs-MIT.txt",
        "vdf-MIT.txt",
    ):
        (tmp_path / "licenses" / name).write_text(name, encoding="utf-8")

    result = subprocess.run(
        [sys.executable, str(script), "--platform", "linux-x86_64"],
        cwd=tmp_path,
        capture_output=True,
        check=False,
        text=True,
    )

    assert result.returncode == 0, result.stderr
    archive_path = tmp_path / "release-output" / "steam-game-switcher-1.2.3-linux-x86_64.zip"
    root = "steam-game-switcher-1.2.3-linux-x86_64"
    with zipfile.ZipFile(archive_path) as archive:
        names = set(archive.namelist())
        assert f"{root}/README.md" in names
        assert f"{root}/LICENSE" in names
        assert f"{root}/THIRD-PARTY-NOTICES.md" in names
        assert f"{root}/QT-CORRESPONDING-SOURCE.md" in names
        assert f"{root}/licenses/GPL-3.0-only.txt" in names
        assert f"{root}/licenses/LGPL-3.0-only.txt" in names
        assert f"{root}/licenses/Apache-2.0.txt" in names
        assert f"{root}/licenses/PyInstaller-COPYING.txt" in names
        assert f"{root}/licenses/PyInstaller-Hooks-LICENSE.txt" in names
        assert f"{root}/licenses/platformdirs-MIT.txt" in names
        assert f"{root}/licenses/vdf-MIT.txt" in names
        assert f"{root}/sgs/sgs" in names
        assert f"{root}/sgs/_internal/PySide6/Qt/lib/libQt6Core.so" in names
        manifest = archive.read(f"{root}/QT-BUNDLE-CONTENTS.txt").decode()
        assert "_internal/PySide6/Qt/lib/libQt6Core.so" in manifest


def test_release_archive_preserves_relative_symlinks(tmp_path):
    project_root = Path(__file__).resolve().parents[1]
    script = project_root / "scripts" / "package_release.py"
    (tmp_path / "pyproject.toml").write_text('[project]\nversion = "1.2.3"\n', encoding="utf-8")
    bundle = tmp_path / "dist" / "sgs"
    executable = bundle / "sgs"
    executable.parent.mkdir(parents=True)
    executable.write_bytes(b"frozen executable")
    shared_library = bundle / "_internal" / "PySide6" / "Qt" / "lib" / "libQt6Core.so.6"
    shared_library.parent.mkdir(parents=True)
    shared_library.write_bytes(b"Qt shared library")
    symlink = shared_library.parent / "libQt6Core.so"
    try:
        symlink.symlink_to(shared_library.name)
    except (NotImplementedError, OSError):
        pytest.skip("symlinks are not available on this platform")

    for filename in (
        "README.md",
        "LICENSE",
        "THIRD-PARTY-NOTICES.md",
        "QT-CORRESPONDING-SOURCE.md",
    ):
        (tmp_path / filename).write_text(filename, encoding="utf-8")
    (tmp_path / "licenses").mkdir()
    (tmp_path / "licenses" / "LGPL-3.0-only.txt").write_text("LGPL", encoding="utf-8")

    result = subprocess.run(
        [sys.executable, str(script), "--platform", "linux-x86_64"],
        cwd=tmp_path,
        capture_output=True,
        check=False,
        text=True,
    )

    assert result.returncode == 0, result.stderr
    archive_path = tmp_path / "release-output" / "steam-game-switcher-1.2.3-linux-x86_64.zip"
    root = "steam-game-switcher-1.2.3-linux-x86_64"
    link_path = f"{root}/sgs/_internal/PySide6/Qt/lib/libQt6Core.so"
    with zipfile.ZipFile(archive_path) as archive:
        link_info = archive.getinfo(link_path)
        assert stat.S_ISLNK(link_info.external_attr >> 16)
        assert archive.read(link_info).decode() == "libQt6Core.so.6"
