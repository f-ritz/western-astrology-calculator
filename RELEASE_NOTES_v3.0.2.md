## Windows installer

- Added a full Windows x64 setup wizard with per-user installation, selectable destination, Start Menu shortcut, optional desktop shortcut, application icon and uninstaller.
- Registered the application in Windows Installed apps. A stable installation identifier supports in-place upgrades in future versions.
- Kept the portable executable available for use without installation.
- Added automated build, installation, shortcut and uninstallation checks to release CI.
- Updated README installation and build instructions.

The calculation engine is unchanged.

## Downloads

| File | Purpose |
| --- | --- |
| `Western_Astrology_Calculator_Setup.exe` | Recommended Windows installer |
| `Western_Astrology_Calculator.exe` | Portable application |
| `SHA256SUMS.txt` | Integrity checksums for both executables |
| `pyswisseph-2.10.3.2.tar.gz` | Corresponding dependency source |

Both executables are unsigned. The combined application is distributed under AGPL-3.0; matching application source is available at the release tag. See [DEPENDENCIES.md](DEPENDENCIES.md).
