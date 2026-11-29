"""Check that a release tag agrees with the project version."""

from __future__ import annotations

import argparse
import tomllib
from pathlib import Path


def validate_release_tag(tag: str, version: str) -> None:
    """Reject release tags that do not exactly match the package version."""
    expected = f"v{version}"
    if tag != expected:
        raise ValueError(f"Release tag {tag!r} does not match project version {expected!r}.")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("tag", help="release tag to validate, for example v1.0.0")
    args = parser.parse_args()

    project_file = Path(__file__).resolve().parents[1] / "pyproject.toml"
    with project_file.open("rb") as project_stream:
        version = tomllib.load(project_stream)["project"]["version"]

    try:
        validate_release_tag(args.tag, version)
    except ValueError as error:
        parser.error(str(error))
    print(f"Release tag {args.tag} matches project version {version}.")


if __name__ == "__main__":
    main()
