"""Package a replaceable PyInstaller onedir bundle with licensing materials."""

from __future__ import annotations

import argparse
import os
import stat
import tomllib
import zipfile
from pathlib import Path

from check_qt_bundle import find_gpl_only_modules


def _write_tree(archive: zipfile.ZipFile, source: Path, archive_root: str) -> None:
    """Store an onedir bundle, preserving symlinks used by macOS/Linux builds."""
    for path in sorted(source.rglob("*")):
        relative_path = path.relative_to(source)
        archive_path = f"{archive_root}/{relative_path.as_posix()}"
        if path.is_symlink():
            info = zipfile.ZipInfo(archive_path)
            info.create_system = 3
            info.external_attr = (stat.S_IFLNK | 0o777) << 16
            archive.writestr(info, os.readlink(path))
        elif path.is_file():
            archive.write(path, archive_path)
        elif path.is_dir():
            archive.writestr(f"{archive_path}/", b"")


def _bundle_inventory(bundle_directory: Path) -> str:
    """List Qt/PySide/Shiboken and bundled C++ runtime files in a bundle."""
    entries = []
    for path in sorted(bundle_directory.rglob("*")):
        if not path.is_file() and not path.is_symlink():
            continue
        relative_path = path.relative_to(bundle_directory)
        lower_parts = {part.casefold() for part in relative_path.parts}
        lower_name = path.name.casefold()
        is_qt_or_binding = any(part == "pyside6" or "shiboken6" in part for part in lower_parts)
        is_cpp_runtime = lower_name.startswith(
            ("libicu", "icu", "libstdc++", "libgcc", "libpython")
        )
        if is_qt_or_binding or is_cpp_runtime:
            entries.append(relative_path.as_posix())
    return (
        "Qt/PySide/Shiboken and bundled C++ runtime files in this archive:\n\n"
        + "\n".join(entries)
        + "\n"
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--platform",
        required=True,
        choices=("linux-x86_64", "windows-x86_64", "macos-arm64"),
    )
    parser.add_argument("--bundle-dir", type=Path, default=Path("dist") / "sgs")
    parser.add_argument("--output-dir", type=Path, default=Path("release-output"))
    args = parser.parse_args()

    with Path("pyproject.toml").open("rb") as project_file:
        version = tomllib.load(project_file)["project"]["version"]

    executable_name = "sgs.exe" if args.platform == "windows-x86_64" else "sgs"
    bundle_directory = args.bundle_dir
    executable = bundle_directory / executable_name
    if not executable.is_file():
        parser.error(f"PyInstaller onedir executable not found at {executable}")
    forbidden_qt_files = find_gpl_only_modules(bundle_directory)
    if forbidden_qt_files:
        details = "\n".join(str(path) for path in forbidden_qt_files)
        parser.error(f"GPL-only Qt modules found in the LGPL release bundle:\n{details}")

    output_directory = args.output_dir
    output_directory.mkdir(parents=True, exist_ok=True)
    archive_path = output_directory / (f"steam-game-switcher-{version}-{args.platform}.zip")
    archive_root = archive_path.stem

    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.write("README.md", f"{archive_root}/README.md")
        archive.write("LICENSE", f"{archive_root}/LICENSE")
        archive.write("THIRD-PARTY-NOTICES.md", f"{archive_root}/THIRD-PARTY-NOTICES.md")
        archive.write(
            "QT-CORRESPONDING-SOURCE.md",
            f"{archive_root}/QT-CORRESPONDING-SOURCE.md",
        )
        for license_file in sorted(Path("licenses").glob("*.txt")):
            archive.write(license_file, f"{archive_root}/licenses/{license_file.name}")
        archive.writestr(
            f"{archive_root}/QT-BUNDLE-CONTENTS.txt",
            _bundle_inventory(bundle_directory),
        )
        _write_tree(archive, bundle_directory, f"{archive_root}/sgs")

    print(f"Created {archive_path}")


if __name__ == "__main__":
    main()
