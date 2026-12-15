# Western Astrology Calculator

**Astral Bureau · Numerical chart workstation · v3.0**

Native Windows desktop software for tropical astrology. Calculates chart data; does not provide interpretations.

## Download

[Windows releases](https://github.com/f-ritz/western-astrology-calculator/releases) · Windows x64, standalone executable.

## Features

- Natal charts: planets, true lunar node, angles, seven house systems, aspects, custom orbs, lunar phase and aspect geometry.
- Synastry and planetary midpoint composites; transit snapshots, solar returns and secondary progressions.
- Planetary stations, exact aspect-date searches (moving-to-moving or moving-to-natal), and ephemeris CSV exports.
- Text-only Astral Bureau natal chart PDFs and structured JSON records.
- Explicit coordinates and time zones; online lookup requires confirmation. Unknown birth time omits houses and angles.

## Run from source

Requires Python 3.11. From the repository root:

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python astrology_gui_fixed.py
```

CLI: `python astrology_calculator.py --help`. Tests: `python -m unittest discover -v`.
Build on Windows: `pip install pyinstaller==6.11.1`, then `python build_exe.py`.

## Calculation conventions

Tropical geocentric Swiss Ephemeris / Moshier analytical positions. Input years 1000–2200; Gregorian (proleptic) or Julian birth dates. Before 1900, provide a documented local-to-UT offset; historical civil time is not inferred. Modern IANA time zones use pinned tzdata (Windows); DST gaps are rejected and ambiguous times require a choice. Future legal time-zone rules are estimates. Unknown time uses noon and time-sensitive positions remain approximate. Polar house systems may be unavailable. Composites are planetary midpoint charts, not Davison charts. Exact-aspect searches bracket crossings at six-hour intervals and can miss tangential contacts; they do not score dates. Solar returns use the birth location. Secondary progression is day-for-year. No interpretation or empirical predictive claims are included.

## License

Original application source: MIT (see [LICENSE](LICENSE)). The Swiss Ephemeris dependency is AGPL-3.0 or commercially licensed; see [dependency notice](DEPENDENCIES.md) for distribution terms and upstream source. Distributed builds incorporating the AGPL dependency are provided under AGPL-3.0 terms.
