"""Reject Qt modules that are GPL-only when using the LGPL distribution path."""

from __future__ import annotations

import argparse
from pathlib import Path

_GPL_ONLY_QT_MODULES = (
    "qtcanvaspainter",
    "qtcoap",
    "qtgraphs",
    "qtgrpc",
    "qthttpserver",
    "qtlottie",
    "qtmqtt",
    "qtnetworkauthorization",
    "qtqmlcompiler",
    "qtquick3d",
    "qtquicktimeline",
    "qtvirtualkeyboard",
    "qtwaylandcompositor",
)


def find_gpl_only_modules(bundle: Path) -> list[Path]:
    """Return bundled files that appear to belong to GPL-only Qt modules."""
    offenders = []
    for path in bundle.rglob("*"):
        normalized_path = (
            str(path.relative_to(bundle)).casefold().replace("_", "").replace("qt6", "qt")
        )
        if any(module in normalized_path for module in _GPL_ONLY_QT_MODULES):
            offenders.append(path)
    return offenders


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("bundle", type=Path, help="PyInstaller onedir output directory")
    args = parser.parse_args()
    if not args.bundle.is_dir():
        parser.error(f"PyInstaller bundle directory not found: {args.bundle}")

    offenders = find_gpl_only_modules(args.bundle)
    if offenders:
        details = "\n".join(str(path) for path in offenders)
        parser.error(f"GPL-only Qt modules are not permitted in the LGPL release:\n{details}")
    print("No known GPL-only Qt module files found in the bundle.")


if __name__ == "__main__":
    main()
