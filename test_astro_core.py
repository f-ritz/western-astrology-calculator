import tempfile
import os
from minor_objects import MAIN_MINOR, NUMBERED, LUNAR_POINTS, ANGLE_LOTS
import unittest
from pathlib import Path
from astro_core import *
from chart_report import write_pdf

def birth(d="2000-01-01",t="12:00",z="+00:00",calendar="Gregorian",fold=None):
    return Birth("Test",d,t,"Greenwich",51.48,0,z,calendar,fold)

class Calculations(unittest.TestCase):
    def test_j2000(self):
        c=chart(birth())
        self.assertAlmostEqual(c["jd_ut"],2451545.0,places=6)
        self.assertAlmostEqual(c["positions"]["Sun"]["longitude"],280.37,delta=.05)
        self.assertAlmostEqual(c["positions"]["Moon"]["longitude"],223.32,delta=.1)
        self.assertEqual(len(c["houses"]),12)
        self.assertEqual(len(c["angles"]),4)
        self.assertTrue(all(1<=p["house"]<=12 for p in c["positions"].values()))
    def test_angle_aspects_and_exact_events(self):
        c=chart(birth())
        self.assertTrue(any(r["b"] in c["angles"] for r in c["aspects"]))
        self.assertTrue(all(r["motion"]=="N/A" for r in c["aspects"] if r["b"] in c["angles"]))
        events=aspect_scan(2451545,2451580,"Moon","Sun",0)
        self.assertGreaterEqual(len(events),1)
        for j in events:
            p=positions(j)
            self.assertLess(separation(p["Moon"]["longitude"],p["Sun"]["longitude"]),1e-4)
    def test_range(self):
        for year in (1000,1500,1900,2000,2200):
            c=chart(birth(f"{year}-01-01"))
            self.assertEqual(len(c["positions"]),11)
            self.assertTrue(all(0<=p["longitude"]<360 for p in c["positions"].values()))
    def test_unknown(self):
        c=chart(birth(t=""))
        self.assertTrue(c["unknown_time"])
        self.assertFalse(c["houses"])
        self.assertFalse(c["angles"])
        self.assertFalse(any("house" in v for v in c["positions"].values()))
    def test_date_and_dst(self):
        with self.assertRaises(ValueError):utc_jd(birth("1900-02-29"))
        with self.assertRaises(ValueError):utc_jd(birth("2024-03-10","02:30","America/Chicago"))
        with self.assertRaises(ValueError):utc_jd(birth("2024-11-03","01:30","America/Chicago"))
        a=utc_jd(birth("2024-11-03","01:30","America/Chicago",fold=0))[0]
        b=utc_jd(birth("2024-11-03","01:30","America/Chicago",fold=1))[0]
        self.assertAlmostEqual((b-a)*24,1,places=5)
        self.assertAlmostEqual(utc_jd(birth("1582-10-04",calendar="Julian"))[0]+1,
                               utc_jd(birth("1582-10-15"))[0],places=6)
    def test_patterns(self):
        p={n:{"longitude":l} for n,l in zip("ABC",(0,90,180))}
        self.assertIn(("T-square",("A","B","C")),patterns(p))
        self.assertEqual(separation(359,1),2)
    def test_return_and_composite(self):
        a=chart(birth());b=chart(birth("2001-01-01"))
        j=solar_return(a,2001)
        self.assertLess(separation(a["positions"]["Sun"]["longitude"],positions(j)["Sun"]["longitude"]),1e-5)
        self.assertEqual(len(composite(a,b)["positions"]),11)
        self.assertTrue(synastry(a,b))
        self.assertAlmostEqual(progressed_jd(a,a["jd_ut"]+365.2422),a["jd_ut"]+1)
    def test_export(self):
        c=chart(birth())
        with tempfile.TemporaryDirectory() as d:
            p=write_pdf(c,Path(d)/"test.pdf")
            self.assertTrue(p.read_bytes().startswith(b"%PDF"))
        self.assertEqual(len(list(range_positions(2451545,2451546))),22)
    def test_additional_objects_are_separate(self):
        c=chart(birth())
        extra=c["additional_positions"]
        missing=c["additional_unavailable"]
        required=set(MAIN_MINOR)|set(NUMBERED)|set(LUNAR_POINTS)|set(ANGLE_LOTS)|{"True South Node","Mean South Node"}
        self.assertEqual(set(extra)|set(missing),required)
        self.assertFalse(set(extra)&set(c["positions"]))
        self.assertFalse(set(extra)&set(missing))
        self.assertTrue(all(0<=p["longitude"]<360 and 1<=p["house"]<=12 for p in extra.values()))
        self.assertTrue(all(x["a"] not in extra and x["b"] not in extra for x in c["aspects"]))
        self.assertAlmostEqual(separation(extra["True South Node"]["longitude"],c["positions"]["True Node"]["longitude"]),180)
        self.assertAlmostEqual(separation(extra["Vertex"]["longitude"],extra["Antivertex"]["longitude"]),180)
        for t in ("12:00","00:00"):
            x=chart(birth(t=t))
            p=x["positions"]; e=x["additional_positions"]
            sign=1 if (p["Sun"]["longitude"]-x["angles"]["ASC"])%360 >= 180 else -1
            self.assertAlmostEqual(e["Part of Fortune"]["longitude"],(x["angles"]["ASC"]+sign*(p["Moon"]["longitude"]-p["Sun"]["longitude"]))%360)
            self.assertAlmostEqual(e["Part of Spirit"]["longitude"],(x["angles"]["ASC"]+sign*(p["Sun"]["longitude"]-p["Moon"]["longitude"]))%360)
        u=chart(birth(t=""))
        self.assertTrue(set(ANGLE_LOTS).issubset(u["additional_unavailable"]))
        self.assertTrue(all("house" not in p for p in u["additional_positions"].values()))
        if os.environ.get("REQUIRE_EXTENDED_EPHEMERIS"):
            self.assertFalse(missing,missing)
            for name,num in NUMBERED.items():
                self.assertEqual(extra[name]["minor_planet_number"],num)
                self.assertIn("file-based",extra[name]["source"])
            # Independent direct Swiss Ephemeris comparison for representative bodies.
            for name, ident in (("Ceres",swe.CERES),("Eros",swe.AST_OFFSET+433),("Eris",swe.AST_OFFSET+136199)):
                v,_=swe.calc_ut(c["jd_ut"],ident,swe.FLG_SWIEPH|swe.FLG_SPEED)
                self.assertAlmostEqual(extra[name]["longitude"],v[0]%360,places=7)
    def test_station(self):
        rows=station_scan(2451545,2451911,("Mercury",))
        self.assertGreaterEqual(len(rows),4)
        for row in rows:
            self.assertLess(abs(positions(row["jd_ut"])["Mercury"]["speed"]),.0001)

if __name__=="__main__":unittest.main()
