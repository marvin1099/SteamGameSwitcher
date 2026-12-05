# Steam Game Switcher

SGS switches Steam branches by editing a game's local appmanifest. Steam handles
downloads and updates; SGS does not move game files.

## Install

Installing from source requires Python 3.11+, [uv](https://docs.astral.sh/uv/),
and a game installed in a Steam library. Standalone builds are available below.

Codeberg is the canonical repository and release host. GitHub is a mirror used
for GitHub Actions CI. Standalone builds for Linux x86_64, Windows x86_64, and
macOS arm64 are available from [Codeberg Releases](https://codeberg.org/marvin1099/SteamGameSwitcher/releases);
the same release assets are mirrored on
[GitHub Releases](https://github.com/marvin1099/SteamGameSwitcher/releases).
Extract the ZIP without changing its directory structure, then run `sgs`
(`sgs.exe` on Windows) from the included `sgs` folder. The archive also includes
license texts, [third-party notices](THIRD-PARTY-NOTICES.md), and corresponding
Qt source links.

```sh
git clone https://codeberg.org/marvin1099/SteamGameSwitcher.git
cd SteamGameSwitcher
uv tool install .
```

Run `sgs` after installation. If it is not found, add uv's tool directory to your
`PATH`. Install SteamCMD with `sgs steamcmd install`; replace it with
`sgs steamcmd repair`. On Linux, SteamCMD may need 32-bit runtime packages.

### Verify a standalone download

Download the matching `SHA256SUMS.txt` and ZIP from the same release. On Linux,
run this from the directory containing both files:

```sh
sha256sum -c SHA256SUMS.txt
```

On macOS, use:

```sh
shasum -a 256 -c SHA256SUMS.txt
```

On Windows, compare the `Hash` result of
`Get-FileHash .\steam-game-switcher-<version>-windows-x86_64.zip -Algorithm SHA256`
with the matching filename in `SHA256SUMS.txt` (replace `<version>` with the
release version). The checksums are identical on the Codeberg and GitHub
mirrors.

### Console-only universal build

Releases also include
`steam-game-switcher-<version>-console-universal.pyz`: a single console-only
zipapp for any platform. It bundles the CLI and its dependencies and only
requires Python 3.11+ (no uv needed):

```sh
python steam-game-switcher-<version>-console-universal.pyz status
```

On Windows, use `py` instead of `python`. The `.pyz` cannot provide the GUI,
because Qt ships platform-specific compiled libraries; use the platform ZIPs
above (or a source install) for the GUI.

### Optional graphical interface

PySide6 Essentials is not required by the CLI. Install the GUI extra and launch it with:

```sh
uv tool install ".[gui]"
sgs gui
```

If SGS is already installed without the GUI, reinstall the tool with the extra:

```sh
uv tool install --force ".[gui]"
```

The GUI includes branch status and switching, per-game settings and new-game
defaults, manifest backup restore/deletion, branch shortcuts, and SteamCMD
installation. Branch switches run immediately; use Preview for a dry run.
Restoring or deleting a backup asks for confirmation. It uses the same config,
manifest, SteamCMD, and guard options as the CLI; for example,
`sgs --app-id 400 --guard gui`.
On Linux, launching the GUI also registers a matching SVG app-menu launcher
under the user's applications directory so the taskbar can use the same icon.

## Quick start

The default game is Satisfactory (App ID `526870`). Change the saved default with
`sgs defaults --app-id 400`; pass `--app-id` before a command to override it once.
SGS detects the library and manifest automatically when possible.

```sh
sgs branches
sgs status
sgs switch experimental
```

### Choose a branch

```sh
sgs switch                 # next branch
sgs switch previous
sgs switch 2                # second branch in the list
sgs switch experimental --dry-run
```

Names are case-sensitive and must appear in `sgs branches`. Numbers start at 1;
`-1` selects the last branch. Use `public` for the public branch.

If you change branches in Steam after SGS has managed the game, run
`sgs switch <branch>` to reconcile the branch's install folder and manifest
settings, even if Steam already shows that branch as active.

For another game, pass `--app-id`. To select a Steam library manually, pass its
`steamapps` directory:

```sh
sgs --app-id 400 branches
sgs --app-id 400 --steamapps "/path/to/Steam/steamapps" switch public
```

### Install folders

Separate folders are enabled by default. Set or replace a known branch's folder:

```sh
sgs switch experimental --install-dir SatisfactoryEX
```

The branch must appear in `sgs branches`. The folder name must be a single
component. This changes the appmanifest; it does not move files. Use
`sgs settings --shared-folder` to use one folder for all branches, or
`sgs settings --separate-folders` to re-enable separate folders without
switching branches.

### Steam after a switch

These preferences are saved per App ID and are off by default:

```sh
sgs settings --restart-steam-on-switch --launch-game-after-switch
sgs settings --launch-game-when-unchanged
sgs settings --no-restart-steam-on-switch --no-launch-game-after-switch
sgs switch experimental
sgs status
```

`sgs settings` only reads or saves preferences; it does not inspect or edit a
manifest, switch branches, restart Steam, or launch the game. Steam restart and
`--launch-game-after-switch` apply only when changing branches.
`--launch-game-when-unchanged` separately allows launching when the requested
branch is already active; it is off by default. When restart is enabled, Steam is
closed gracefully before branch changes and restarted afterward. If it will not
close, SGS aborts; it never force-terminates Steam. By default, SGS warns if Steam
is running or its status cannot be checked, then proceeds; the user is responsible
for Steam's state. Pass `--guard` before a command to refuse manifest edits in
those cases when SGS is not automatically restarting Steam; `--no-guard`
explicitly selects the warning-only behavior. Game launch uses
`steam://rungameid/<AppID>`.

Use `sgs defaults` to view or change defaults for new game entries:

```sh
sgs defaults --restart-steam --launch-game --separate-folders
sgs defaults --launch-game-when-unchanged
```

Use `--no-restart-steam`, `--no-launch-game`, or
`--no-launch-game-when-unchanged` to turn defaults off. Defaults affect new game
entries only; existing games keep their saved settings.

### Cache and shortcuts

Branch data normally refreshes every 24 hours. `--refresh` requires a successful
fresh fetch and fails rather than using stale data. `--cache` uses expired cache
data if available and fetches only when no usable cache exists. These options
cannot be combined.

```sh
sgs --refresh branches
sgs --cache switch experimental
```

Create branch launchers with `sgs shortcuts experimental public`. By default,
they go to the app launcher folder: Linux Applications menu, Windows Start Menu,
or macOS `~/Applications`. SGS prints the destination path. Use `--output DIR`
to choose another folder or `--force` to replace existing launchers.

## Backups

List, restore, or delete backups:

```sh
sgs backup list
sgs backup restore 1                       # number from the list
sgs backup restore 0123456789abcdef        # stable backup ID
sgs backup delete 1                        # asks before deleting
sgs backup delete --global-numbering 3 --yes
```

By default, the list is filtered to the selected App ID. Numbers are generated
from the current newest-first list, not saved, so they can change as backups
change. Filter to another game or use global numbering with:

```sh
sgs backup list --app-id 400
sgs backup restore --app-id 400 1
sgs backup list --all
sgs backup restore --global-numbering 2
sgs backup delete --global-numbering 3 --yes
```

When needed, restore saves the current manifest before replacing it. Delete
removes only the backup record, not the live manifest. To restore another
manifest, put `--manifest PATH` before the `backup` command.
Branch-changing restores follow the game's saved restart and launch preferences.
With the default warning-only behavior, SGS proceeds if Steam may be running;
pass `--guard` to refuse if SGS is not automatically restarting Steam for that
branch change.

## Config and safety

- Config and `backups.json` are stored in the user config directory; use
  `--config PATH` to choose another location.
- By default, SGS warns but proceeds if Steam is running or its status cannot be
  checked; the user is responsible for Steam's state. Use `--guard` to refuse the
  manifest edit when SGS is not automatically restarting Steam. The saved restart
  preference asks Steam to close and relaunch on branch changes; if Steam will not
  close, SGS aborts and never force-terminates it.
- Older JSON `profiles` snapshots are moved to `backups.json` on the next real
  (non-dry-run) switch. Snapshots in the original standalone script's `SGS.txt`
  file are not imported automatically; keep that file if you still need those
  legacy snapshots.

## Development

From the project directory, install development dependencies and the GUI test
dependency with `uv sync --extra gui`.

```sh
uv run ruff check .
uv run ruff format --check .
uv run pytest
```

See [RELEASING.md](RELEASING.md) for the Codeberg-to-GitHub release checklist
and [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md) for dependency notices
included with standalone builds.

Licensed under the GNU Affero General Public License v3 only
([AGPL-3.0-only](https://spdx.org/licenses/AGPL-3.0-only.html)); see [LICENSE](LICENSE).
