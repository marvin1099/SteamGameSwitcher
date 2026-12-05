"""Build a universal console-only zipapp (.pyz) of the CLI.

The CLI depends only on pure-Python packages (`vdf`, `platformdirs`) and the
standard library, so a single zipapp runs on any platform with Python 3.11+.
The GUI needs compiled PySide6/Qt libraries and stays out of this artifact.
"""

from __future__ import annotations

import argparse
import importlib.util
import shutil
import tomllib
import zipapp
import zipfile
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[1]
_PYZ_SUFFIX = "console-universal.pyz"


def _package_source(name: str) -> Path:
    """Return the source directory of an installed pure-Python package."""
    spec = importlib.util.find_spec(name)
    if spec is None or not spec.submodule_search_locations:
        raise SystemExit(f"Dependency {name!r} is not an importable package")
    return Path(spec.submodule_search_locations[0])


def _copy_package(source: Path, target_root: Path, name: str) -> None:
    shutil.copytree(
        source,
        target_root / name,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
        dirs_exist_ok=True,
    )


def build_pyz(output: Path) -> None:
    """Assemble the application, vendored dependencies, and license texts."""
    with (_PROJECT_ROOT / "pyproject.toml").open("rb") as project_file:
        version = tomllib.load(project_file)["project"]["version"]
    if output.suffix != ".pyz":
        output.mkdir(parents=True, exist_ok=True)
        output = output / f"steam-game-switcher-{version}-{_PYZ_SUFFIX}"

    contents = output.parent / f".{_PYZ_SUFFIX}-build-{version}"
    if contents.exists():
        shutil.rmtree(contents)
    contents.mkdir(parents=True)

    _copy_package(_PROJECT_ROOT / "src" / "steam_game_switcher", contents, "steam_game_switcher")
    for dependency in ("platformdirs", "vdf"):
        _copy_package(_package_source(dependency), contents, dependency)
    shutil.copy2(_PROJECT_ROOT / "LICENSE", contents / "LICENSE")
    licenses_directory = contents / "licenses"
    licenses_directory.mkdir()
    for name in ("platformdirs-MIT.txt", "vdf-MIT.txt"):
        shutil.copy2(_PROJECT_ROOT / "licenses" / name, licenses_directory / name)
    (contents / "__main__.py").write_text(
        "import sys\n"
        "from steam_game_switcher.cli import main\n\n"
        'if __name__ == "__main__":\n'
        "    sys.exit(main())\n",
        encoding="utf-8",
    )

    zipapp.create_archive(
        contents,
        interpreter="/usr/bin/env python3",
        target=output,
        compressed=True,
    )
    shutil.rmtree(contents)
    output.chmod(0o755)

    with zipfile.ZipFile(output) as archive:
        entry_point = archive.read("__main__.py").decode(encoding="utf-8")
    if "steam_game_switcher.cli" not in entry_point:
        raise SystemExit(f"Zipapp entry point missing in {output}")
    print(f"Created {output}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=_PROJECT_ROOT / "release-output",
        help="zipapp file path or directory (default: release-output/)",
    )
    args = parser.parse_args()
    build_pyz(args.output)


if __name__ == "__main__":
    main()
