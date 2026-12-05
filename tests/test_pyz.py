import os
import stat
import subprocess
import sys
import zipfile
from pathlib import Path


def test_console_pyz_bundles_app_dependencies_and_runs(tmp_path):
    project_root = Path(__file__).resolve().parents[1]
    script = project_root / "scripts" / "build_pyz.py"
    output = tmp_path / "steam-game-switcher-1.2.3-console-universal.pyz"

    result = subprocess.run(
        [sys.executable, str(script), "--output", str(output)],
        cwd=project_root,
        capture_output=True,
        check=False,
        text=True,
    )

    assert result.returncode == 0, result.stderr
    with zipfile.ZipFile(output) as archive:
        names = set(archive.namelist())
        assert "__main__.py" in names
        assert "steam_game_switcher/cli.py" in names
        assert "steam_game_switcher/gui.py" in names
        assert "platformdirs/__init__.py" in names
        assert "vdf/__init__.py" in names
        assert "LICENSE" in names
        assert "licenses/platformdirs-MIT.txt" in names
        assert "licenses/vdf-MIT.txt" in names
        assert not any("__pycache__" in name for name in names)
    assert b"#!/usr/bin/env python3" in output.read_bytes()[:32]
    if os.name != "nt":
        assert output.stat().st_mode & stat.S_IXUSR

    help_result = subprocess.run(
        [sys.executable, str(output), "--help"],
        capture_output=True,
        check=False,
        text=True,
    )
    assert help_result.returncode == 0
    assert "sgs" in help_result.stdout


def test_console_pyz_defaults_to_release_output_directory(tmp_path):
    project_root = Path(__file__).resolve().parents[1]
    script = project_root / "scripts" / "build_pyz.py"

    result = subprocess.run(
        [sys.executable, str(script), "--output", str(tmp_path / "release-out")],
        cwd=project_root,
        capture_output=True,
        check=False,
        text=True,
    )

    assert result.returncode == 0, result.stderr
    created = list((tmp_path / "release-out").glob("steam-game-switcher-*-console-universal.pyz"))
    assert len(created) == 1
