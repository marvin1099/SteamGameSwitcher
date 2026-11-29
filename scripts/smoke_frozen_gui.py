"""Smoke-test that a frozen GUI starts on a headless CI runner."""

from __future__ import annotations

import argparse
import os
import subprocess
import tempfile
from pathlib import Path

_SMOKE_TIMEOUT_SECONDS = 12
_APP_ID = 526870


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "executable",
        nargs="?",
        type=Path,
        help="frozen executable (defaults to dist/sgs/sgs[.exe])",
    )
    args = parser.parse_args()
    executable_name = "sgs.exe" if os.name == "nt" else "sgs"
    executable = args.executable or Path("dist") / "sgs" / executable_name
    if not executable.is_file():
        raise SystemExit(f"Frozen executable not found: {executable}")

    with tempfile.TemporaryDirectory(prefix="sgs-gui-smoke-") as temp_directory:
        temporary_path = Path(temp_directory)
        manifest_path = temporary_path / f"appmanifest_{_APP_ID}.acf"
        manifest_path.write_text(
            '"AppState"\n{\n'
            f'\t"appid"\t"{_APP_ID}"\n'
            '\t"name"\t"SGS GUI Smoke Test"\n'
            '\t"installdir"\t"SGS-GUI-Smoke-Test"\n'
            "}\n",
            encoding="utf-8",
        )

        command = [
            str(executable.resolve()),
            "--app-id",
            str(_APP_ID),
            "--manifest",
            str(manifest_path),
            "--config",
            str(temporary_path / "config.json"),
            "--steamcmd",
            str(temporary_path / "steamcmd-does-not-exist"),
            "gui",
        ]
        environment = os.environ.copy()
        environment["QT_QPA_PLATFORM"] = "offscreen"
        environment["XDG_DATA_HOME"] = str(temporary_path / "xdg-data")

        try:
            result = subprocess.run(
                command,
                capture_output=True,
                check=False,
                encoding="utf-8",
                errors="replace",
                env=environment,
                text=True,
                timeout=_SMOKE_TIMEOUT_SECONDS,
            )
        except subprocess.TimeoutExpired:
            print(
                f"Frozen GUI stayed open for {_SMOKE_TIMEOUT_SECONDS} seconds; "
                "startup smoke test passed."
            )
            return

        details = "\n".join(part for part in (result.stdout.strip(), result.stderr.strip()) if part)
        raise SystemExit(
            f"Frozen GUI exited before the smoke-test timeout "
            f"(status {result.returncode}).\n{details}"
        )


if __name__ == "__main__":
    main()
