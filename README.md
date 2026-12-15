# Western Astrology Calculator

**Astral Bureau · Desktop software for tropical astrology**

[![Windows x64](https://img.shields.io/badge/platform-Windows%20x64-0078D4)](https://github.com/f-ritz/western-astrology-calculator/releases) [![Release](https://img.shields.io/github/v/release/f-ritz/western-astrology-calculator)](https://github.com/f-ritz/western-astrology-calculator/releases/latest) [![Build](https://github.com/f-ritz/western-astrology-calculator/actions/workflows/windows-v3.yml/badge.svg)](https://github.com/f-ritz/western-astrology-calculator/actions/workflows/windows-v3.yml)

A standalone numerical workstation for natal charts, chart comparisons, transit calculations, and historical ephemeris research. Produces structured chart records without automated interpretation.

## Download

**[Download Windows executable](https://github.com/f-ritz/western-astrology-calculator/releases/latest/download/Western_Astrology_Calculator.exe)** · [Release notes and checksums](https://github.com/f-ritz/western-astrology-calculator/releases/latest)

Windows x64. No Python installation required. The executable is unsigned.

## Capabilities

| Module | Functions |
| --- | --- |
| Natal chart | Planetary positions, lunar node, angles, house cusps, aspects, lunar phase and aspect patterns |
| Chart comparison | Synastry and planetary midpoint composites |
| Forecasting | Transit snapshots, solar returns and secondary progressions |
| Ephemeris | Exact aspect searches, planetary stations and historical time-series export |
| Reporting | Monochrome natal chart PDF, JSON chart records and CSV ephemeris data |

Seven house systems, configurable aspect orbs, confirmed location lookup, manual coordinates and time-zone input. Birth dates from 1000 to 2200 AD.

## Run from source

Python 3.11 is the supported build environment.

```powershell
git clone https://github.com/f-ritz/western-astrology-calculator.git
cd western-astrology-calculator
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python astrology_gui_fixed.py
```

For command-line usage, run `python astrology_calculator.py --help`.

To test or build the Windows executable:

```powershell
python -m unittest discover -v
python -m pip install pyinstaller==6.11.1
python build_exe.py
```

Build output: `dist/Western_Astrology_Calculator.exe`.

## Calculation conventions

- Tropical, geocentric Swiss Ephemeris / Moshier analytical positions; Gregorian or Julian calendar.
- Historical dates before 1900 and Julian dates require a documented UTC offset. Modern IANA time zones are supported; future civil-time rules may change.
- Unknown birth time uses noon as an estimate and omits houses and angles. Some house systems are unavailable at polar latitudes.
- Composites use planetary midpoints; solar returns use the birth location; secondary progressions use day-for-year.
- Exact-aspect searches bracket crossings at six-hour intervals and can miss tangential contacts. Historical coverage is spot-tested, not exhaustively validated.

## License

Original application source: [MIT](LICENSE). Combined executable: AGPL-3.0 under the Swiss Ephemeris dependency terms. See [dependency and distribution notice](DEPENDENCIES.md).

---

Astral Bureau · [astralbureau.com](https://astralbureau.com)
