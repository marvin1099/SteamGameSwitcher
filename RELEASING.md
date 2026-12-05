# Release procedure

Codeberg is the canonical repository and release host. GitHub mirrors the
repository and runs GitHub Actions CI and binary builds.

1. Set the version in `pyproject.toml` and update `uv.lock` if needed.
2. Update bundled runtime license files when the release Python version changes.
3. Review `THIRD-PARTY-NOTICES.md` and `QT-CORRESPONDING-SOURCE.md` against the
   locked dependencies and each platform bundle. Confirm the onedir Qt
   libraries remain dynamically replaceable, review the generated bundle
   inventory against the versioned Qt third-party license list, and confirm
   the license/source materials are included. The console zipapp vendors only
   the MIT-licensed `platformdirs` and `vdf` packages; their texts are already
   included.
4. Run the development checks from the README.
5. Commit and tag the release on Codeberg as `v<version>`.
6. Mirror the same commit and tag to GitHub. The GitHub CI workflow checks
   Python 3.11 and 3.14 on Linux, Windows, and macOS. The release workflow
   requires those checks and rejects a tag that differs from the package
   version.
7. After the GitHub release workflow passes, verify the release ZIPs and
   `SHA256SUMS.txt`. Publish or mirror the same release notes, assets, and
   checksum file on Codeberg.
8. Compare the checksum entries on both hosts. Keep Codeberg as the
   authoritative release page; do not make independent source or release
   changes on the GitHub mirror.

The GitHub release workflow publishes GitHub assets. The Codeberg publication
is a separate mirror step and currently requires the repository's configured
release process; no personal access token is embedded in the workflow.

Use `workflow_dispatch` to exercise the build without publishing a release.
