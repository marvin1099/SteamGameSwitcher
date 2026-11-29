import subprocess
import sys
from pathlib import Path

_CHECKER = Path(__file__).resolve().parents[1] / "scripts" / "check_qt_bundle.py"


def test_qt_bundle_allows_lgpl_modules(tmp_path):
    library = tmp_path / "PySide6" / "Qt" / "lib" / "libQt6Widgets.so"
    library.parent.mkdir(parents=True)
    library.touch()

    result = subprocess.run(
        [sys.executable, str(_CHECKER), str(tmp_path)],
        capture_output=True,
        check=False,
        text=True,
    )

    assert result.returncode == 0, result.stderr


def test_qt_bundle_rejects_gpl_only_virtual_keyboard(tmp_path):
    library = tmp_path / "PySide6" / "Qt" / "lib" / "libQt6VirtualKeyboard.so"
    library.parent.mkdir(parents=True)
    library.touch()

    result = subprocess.run(
        [sys.executable, str(_CHECKER), str(tmp_path)],
        capture_output=True,
        check=False,
        text=True,
    )

    assert result.returncode != 0
    assert "GPL-only Qt modules" in result.stderr
