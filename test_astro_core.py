import tempfile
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
    def test_station(self):
        rows=station_scan(2451545,2451911,("Mercury",))
        self.assertGreaterEqual(len(rows),4)
        for row in rows:
            self.assertLess(abs(positions(row["jd_ut"])["Mercury"]["speed"]),.0001)

if __name__=="__main__":unittest.main()
