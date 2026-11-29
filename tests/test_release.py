import subprocess
import sys
import tomllib
from pathlib import Path


def test_release_tag_must_match_project_version():
    project_root = Path(__file__).resolve().parents[1]
    with (project_root / "pyproject.toml").open("rb") as project_file:
        version = tomllib.load(project_file)["project"]["version"]

    script = project_root / "scripts" / "check_release_tag.py"
    matching = subprocess.run(
        [sys.executable, str(script), f"v{version}"],
        capture_output=True,
        check=False,
        text=True,
    )
    mismatching = subprocess.run(
        [sys.executable, str(script), f"v{version}.1"],
        capture_output=True,
        check=False,
        text=True,
    )

    assert matching.returncode == 0
    assert "matches project version" in matching.stdout
    assert mismatching.returncode != 0
    assert "does not match project version" in mismatching.stderr
