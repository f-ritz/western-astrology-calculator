<div align="center">

<img src="icon.png" alt="Western Astrology Calculator icon" width="88">

# Western Astrology Calculator

**Desktop software for numerical tropical astrology and ephemeris research.**

[![Latest release](https://img.shields.io/github/v/release/f-ritz/western-astrology-calculator)](https://github.com/f-ritz/western-astrology-calculator/releases/latest)
[![Windows x64](https://img.shields.io/badge/platform-Windows%20x64-0078D4)](https://github.com/f-ritz/western-astrology-calculator/releases/latest)
[![Windows build](https://github.com/f-ritz/western-astrology-calculator/actions/workflows/windows-v3.yml/badge.svg)](https://github.com/f-ritz/western-astrology-calculator/actions/workflows/windows-v3.yml)
[![License: MIT (source)](https://img.shields.io/badge/source-MIT-blue)](LICENSE)

[**Download Windows installer**](https://github.com/f-ritz/western-astrology-calculator/releases/latest/download/Western_Astrology_Calculator_Setup.exe) · [Portable EXE](https://github.com/f-ritz/western-astrology-calculator/releases/latest/download/Western_Astrology_Calculator.exe) · [Release notes](https://github.com/f-ritz/western-astrology-calculator/releases/latest)

</div>

A standalone desktop application for calculating natal charts, comparing charts, studying transits and searching historical planetary events. It provides numerical results and structured exports without automated interpretation. Calculations run locally using Swiss Ephemeris.

## Installation

| Requirement | Details |
| --- | --- |
| Operating system | Windows 10 or 11, 64-bit |
| Runtime | Self-contained; Python is not required |
| Permissions | Per-user installation; no administrator access required |
| Network | Optional; required only for location lookup |

1. Download `Western_Astrology_Calculator_Setup.exe` from the [latest release](https://github.com/f-ritz/western-astrology-calculator/releases/latest).
2. Run the installer and follow the setup wizard. Choose an installation location and optionally create a desktop shortcut.
3. Launch Western Astrology Calculator from the Start Menu. Enter birth data or use location lookup, then review coordinates and time zone before calculating.

The default installation is in `%LOCALAPPDATA%\Programs\Western Astrology Calculator`. New versions can be installed over the existing installation. To remove the program, use Windows Settings → Apps → Installed apps.

For use without installation, download the portable `Western_Astrology_Calculator.exe` instead.

Both downloads are unsigned, so Windows may display a publisher warning. Verify either against its release checksum:

```powershell
Get-FileHash .\Western_Astrology_Calculator_Setup.exe -Algorithm SHA256
```

Compare the result with `SHA256SUMS.txt` on the release page.

## Features

| Workspace | Capabilities |
| --- | --- |
| **Natal chart** | Planetary positions, true lunar node, angles, house cusps, aspects, lunar phase, T-squares, grand trines, grand crosses, and 41 additional objects/points |
| **Synastry / composite** | Inter-chart aspects and planetary midpoint composites |
| **Transits / returns** | Natal transit aspects, solar returns and secondary progressions |
| **Ephemeris / research** | Planetary stations, exact aspect crossings between moving bodies or against natal positions, and historical time-series export |

- Seven selectable house systems: Placidus, Whole Sign, Equal, Koch, Regiomontanus, Campanus and Porphyry.
- Custom aspect orbs; Gregorian and Julian calendars; IANA time zones and numeric UTC offsets.
- Local computations for input years 1000–2200 AD.
- Optional location lookup with manual coordinates and time-zone confirmation.

### Additional objects

The natal chart displays the following separately from the existing planets and angles. These do not participate in the main chart's aspects, patterns, synastry, return, or research scans.

- **Centaurs and main asteroids:** Chiron, Pholus, Ceres, Pallas, Juno, Vesta.
- **Numbered minor planets:** Astraea, Hygiea, Psyche, Icarus, Prometheus, Hephaistos, Industria, Midas, Nemesis, Karma, Amor, Union, Sappho, Nessus, Eros.
- **Trans-Neptunian objects:** Eris, Sedna, Orcus, Quaoar, Haumea, Makemake, Ixion.
- **Lunar points:** mean north node, mean and osculating Black Moon Lilith, interpolated Black Moon Lilith and Priapus, true and mean south node.
- **Angles and lots:** Vertex, Antivertex, Parts of Fortune, Spirit, Eros and Necessity (day/night reversal, Paulus conventions for Eros and Necessity). Unknown birth times omit these six calculated points.

All available positions include tropical longitude, house when birth time is known, and motion where applicable. JSON also records latitude, speed, source, object category and permanent asteroid numbers where applicable.

### Export formats

| Format | Output |
| --- | --- |
| PDF | Monochrome, typeset natal chart record with positions, houses, aspects, lunar geometry and a separate additional-object section |
| JSON | Structured natal chart data, including separate additional_positions and additional_unavailable fields |
| CSV | Ephemeris time series for spreadsheet or programmatic research |

## Run from source

Python 3.11 is the supported Windows build environment.

```powershell
git clone https://github.com/f-ritz/western-astrology-calculator.git
cd western-astrology-calculator
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe fetch_ephemeris.py
.venv\Scripts\python.exe astrology_gui_fixed.py
```

### Command-line interface

The natal chart calculator can also run without the graphical interface.

```powershell
.venv\Scripts\python.exe astrology_calculator.py --date 2000-01-01 --time 12:00 --place Greenwich --lat 51.48 --lon 0 --zone +00:00 --pdf natal_chart.pdf --json natal_chart.json
```

Run `astrology_calculator.py --help` for the complete argument reference.

### Development and Windows build

```powershell
.venv\Scripts\python.exe -m unittest discover -v
.venv\Scripts\python.exe -m pip install pyinstaller==6.11.1
.venv\Scripts\python.exe build_exe.py
```

Alternatively, run `build.bat` to create the environment, test the engine and build the application.

Output: `dist/Western_Astrology_Calculator.exe`.

To build the installer, install [Inno Setup 6.3 or later](https://jrsoftware.org/isinfo.php), activate the Python environment and run:

```powershell
.\.venv\Scripts\Activate.ps1
powershell -ExecutionPolicy Bypass -File .\build_installer.ps1
```

Installer output: `dist/Western_Astrology_Calculator_Setup.exe`. Release builds run automated numerical tests, verify the executable icon resources, smoke-test the portable application, then test installation, shortcuts, the installed application and uninstallation before publication.

## Calculation conventions and limitations

- Tropical, geocentric major-planet positions use the Swiss Ephemeris Moshier analytical ephemeris. Additional physical objects use Swiss Ephemeris data files included in the Windows build. Source users run fetch_ephemeris.py once; optional data may be supplied using WESTERN_ASTROLOGY_EPHE_PATH. Missing files or out-of-range dates are reported as unavailable, never approximated.
- Dates before 1900 and all Julian dates require a documented numeric UTC offset. Modern time-zone calculations use IANA rules; future civil-time rules may change.
- Unknown birth times use noon as an estimate and omit houses and angles. Certain house systems are unavailable at polar latitudes.
- Composites use planetary midpoints; solar returns use the natal location; secondary progressions use day-for-year.
- Exact-aspect searches bracket crossings at six-hour intervals and can miss tangential contacts. Historical coverage is spot-tested rather than exhaustively validated.
- Location lookup sends the entered place query to an external geocoding service. No birth data is needed for lookup.

## Repository

- [Releases](https://github.com/f-ritz/western-astrology-calculator/releases) — Windows executables, checksums and release history.
- [Issues](https://github.com/f-ritz/western-astrology-calculator/issues) — bug reports and feature requests.
- [Dependency and distribution notice](DEPENDENCIES.md) — ephemeris, dependency and executable licensing.

## License

The original application source is licensed under [MIT](LICENSE). The combined executable is distributed under **AGPL-3.0** due to the Swiss Ephemeris dependency. Matching source is available at the release tag and the accompanying PySwissEph source archive.
