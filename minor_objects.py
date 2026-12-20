"""Additional geocentric tropical objects, separate from the main planet set."""
from pathlib import Path
import os
from math import isfinite
import swisseph as swe

# Numbered minor planets use the permanent Minor Planet Center designation.
NUMBERED = {
    "Astraea": 5, "Hygiea": 10, "Psyche": 16, "Icarus": 1566,
    "Prometheus": 1809, "Hephaistos": 2212, "Industria": 389, "Midas": 1981,
    "Nemesis": 128, "Karma": 3811, "Amor": 1221, "Union": 1585, "Sappho": 80,
    "Nessus": 7066, "Eros": 433, "Eris": 136199, "Sedna": 90377,
    "Orcus": 90482, "Quaoar": 50000, "Haumea": 136108, "Makemake": 136472,
    "Ixion": 28978,
}
TRANSNEPTUNIAN = {"Eris", "Sedna", "Orcus", "Quaoar", "Haumea", "Makemake", "Ixion"}
MAIN_MINOR = {"Chiron": swe.CHIRON, "Pholus": swe.PHOLUS, "Ceres": swe.CERES,
              "Pallas": swe.PALLAS, "Juno": swe.JUNO, "Vesta": swe.VESTA}
LUNAR_POINTS = {"Mean North Node": swe.MEAN_NODE, "Mean Black Moon Lilith": swe.MEAN_APOG,
                "Osculating Black Moon Lilith": swe.OSCU_APOG,
                "Interpolated Black Moon Lilith": swe.INTP_APOG,
                "Interpolated Priapus": swe.INTP_PERG}
ANGLE_LOTS = ("Vertex", "Antivertex", "Part of Fortune", "Part of Spirit",
              "Part of Eros", "Part of Necessity")
FLAGS = swe.FLG_SWIEPH | swe.FLG_SPEED
EPHE_DIR = Path(__file__).resolve().parent / "ephe"

def ephemeris_path():
    # User-supplied data may supplement or override the bundled files.
    extra = os.environ.get("WESTERN_ASTROLOGY_EPHE_PATH")
    return os.pathsep.join([extra, str(EPHE_DIR)] if extra else [str(EPHE_DIR)])

def additional_objects(jd, planets, angles, cusps, house_of, vertex=None):
    """Return successful positions and explicit unavailable records. Never invent data."""
    swe.set_ephe_path(ephemeris_path())
    values, unavailable = {}, {}
    def point(name, lon, category, source, latitude=None, speed=None, number=None):
        if not isfinite(lon):
            raise ValueError("Non-finite longitude")
        value = {"longitude": lon % 360, "latitude": latitude, "speed": speed,
                 "retrograde": None if speed is None else speed < 0,
                 "category": category, "source": source}
        if number is not None:
            value["minor_planet_number"] = number
        if cusps:
            value["house"] = house_of(value["longitude"], cusps)
        values[name] = value
    def calc(name, ident, category, number=None):
        try:
            v, flags = swe.calc_ut(jd, ident, FLAGS)
            if not all(isfinite(x) for x in (v[0], v[1], v[3])):
                raise ValueError("Invalid ephemeris result")
            if category != "Lunar points" and not (flags & (swe.FLG_SWIEPH | swe.FLG_JPLEPH)):
                raise ValueError("Required file-based ephemeris not available")
            source = "Swiss Ephemeris (file-based)" if category != "Lunar points" else "Swiss Ephemeris lunar calculation"
            point(name, v[0], category, source, v[1], v[3], number)
        except (swe.Error, ValueError) as exc:
            unavailable[name] = {"category": category, "reason": str(exc)}
    for name, ident in MAIN_MINOR.items():
        calc(name, ident, "Centaurs and major asteroids")
    for name, number in NUMBERED.items():
        category = "Trans-Neptunian objects" if name in TRANSNEPTUNIAN else "Other numbered minor planets"
        calc(name, swe.AST_OFFSET + number, category, number)
    for name, ident in LUNAR_POINTS.items():
        calc(name, ident, "Lunar points")
    node = planets["True Node"]
    point("True South Node", node["longitude"] + 180, "Lunar points", "Opposite true north node",
          -node["latitude"], node["speed"])
    if "Mean North Node" in values:
        mean = values["Mean North Node"]
        point("Mean South Node", mean["longitude"] + 180, "Lunar points", "Opposite mean north node",
              -mean["latitude"], mean["speed"])
    else:
        unavailable["Mean South Node"] = {"category": "Lunar points", "reason": "Mean north node unavailable"}
    if "ASC" not in angles or vertex is None:
        for name in ANGLE_LOTS:
            unavailable[name] = {"category": "Angles and lots", "reason": "Exact time and chart angles required"}
    else:
        asc = angles["ASC"]
        sun, moon = (planets[n]["longitude"] for n in ("Sun", "Moon"))
        # Zodiacal arc ASC->DSC describes the below-horizon half. At the horizon
        # use the day convention. Traditional day/night formula reversal.
        arc = (sun - asc) % 360
        day = arc >= 180 or arc < 1e-10
        sign = 1 if day else -1
        fortune = (asc + sign * (moon - sun)) % 360
        spirit = (asc + sign * (sun - moon)) % 360
        for name, lon, source in (
            ("Vertex", vertex, "Swiss Ephemeris house angles"),
            ("Antivertex", vertex + 180, "Opposite Vertex"),
            ("Part of Fortune", fortune, "ASC +/- (Moon - Sun); day/night reversal"),
            ("Part of Spirit", spirit, "ASC +/- (Sun - Moon); day/night reversal"),
            ("Part of Eros", asc + sign * (planets["Venus"]["longitude"] - spirit), "Paulus; ASC +/- (Venus - Spirit)"),
            ("Part of Necessity", asc + sign * (fortune - planets["Mercury"]["longitude"]), "Paulus; ASC +/- (Fortune - Mercury)"),
        ):
            point(name, lon, "Angles and lots", source + ("; day chart" if day else "; night chart") if name.startswith("Part of") else source)
    return values, unavailable
