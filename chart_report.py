"""Text-only Western Astrology Calculator chart records. No interpretation."""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from astro_core import zodiac, utc_label

def ascii_text(s):
    return str(s).replace("–","-").replace("—","-").encode("latin-1","replace").decode("latin-1")

def chart_lines(c):
    b=c["birth"]
    out=[("head","01 / INPUT RECORD"),
         ("text",f"Subject: {b['name']}"),("text",f"Place: {b['place']}"),
         ("text",f"Local date: {b['date']} ({b['calendar']})"),
         ("text",f"Local time: {b['time'] or 'UNKNOWN / NOON ESTIMATE'}"),
         ("text",f"Zone: {b['zone']} | UTC offset {c['utc_offset_hours']:+.4g} h"),
         ("text",f"Coordinates: {b['latitude']:.5f}, {b['longitude']:.5f}"),
         ("text",f"Epoch: {utc_label(c['jd_ut'])} | JD(UT) {c['jd_ut']:.6f}"),
         ("text",f"Zodiac: Tropical | Houses: {c['house_system']}"),
         ("text",f"Ephemeris: {c['ephemeris']}")]
    if c["unknown_time"]:
        out += [("text","TIME UNKNOWN: positions/aspects are noon estimates;"),("text","houses and angles omitted. Moon position is time-sensitive.")]
    out += [("head","02 / PLANETARY POSITIONS"),("text",f"{'BODY':<13}{'POSITION':<24}{'HOUSE':>6}{'MOTION':>9}"),("rule","")]
    for n,p in c["positions"].items():
        out.append(("text",f"{n:<13}{zodiac(p['longitude']):<24}{str(p.get('house','-')):>6}{'R' if p['retrograde'] else 'D':>9}"))
    out += [("text","R = retrograde; D = direct."),("head","03 / HOUSE CUSPS AND ANGLES")]
    if not c["houses"]: out.append(("text","Not computed: birth time unknown."))
    else:
        for i in range(6):
            out.append(("text",f"{i+1:02d}  {zodiac(c['houses'][i]):<23}{i+7:02d}  {zodiac(c['houses'][i+6])}"))
        for n,x in c["angles"].items(): out.append(("text",f"{n:<5}{zodiac(x)}"))
    out += [("head","04 / NATAL ASPECTS"),("text",f"{'BODY A':<13}{'ASPECT':<14}{'BODY B':<13}{'ORB':>7}  MOTION"),("rule","")]
    for x in c["aspects"]:
        out.append(("text",f"{x['a']:<13}{x['aspect']:<14}{x['b']:<13}{x['orb']:>7.2f}  {x['motion']}"))
    if not c["aspects"]: out.append(("text","None within selected orbs."))
    out += [("text","N/A = movement not computed for chart angles."),("head","05 / LUNAR PHASE AND GEOMETRY"),("text",f"Moon phase sector: {c['moon_phase']['sector']}"),
            ("text",f"Sun-Moon elongation: {c['moon_phase']['elongation']:.2f} deg")]
    for n,group in c["patterns"]: out.append(("text",f"{n}: {', '.join(group)}"))
    if not c["patterns"]: out.append(("text","No T-square, grand trine or grand cross within orbs."))
    out += [("text","Orbs (angle: allowed deviation, degrees):"),
            ("text",", ".join(f"{a}: {o}" for a,o in c["orbs"].items()))]
    out += [("head","06 / ADDITIONAL OBJECTS"),
            ("text","Separate positions; excluded from major-planet aspects/patterns."),
            ("text","R = retrograde; D = direct; - = not applicable.")]
    extra=c.get("additional_positions",{})
    missing=c.get("additional_unavailable",{})
    categories=("Centaurs and major asteroids","Other numbered minor planets",
                "Trans-Neptunian objects","Lunar points","Angles and lots")
    for category in categories:
        out.append(("text",category.upper()))
        out.append(("text",f"{'OBJECT':<30}{'POSITION':<24}{'HOUSE':>6}{'MOTION':>8}"))
        out.append(("rule",""))
        for name,p in extra.items():
            if p["category"] != category: continue
            motion = "-" if p["retrograde"] is None else ("R" if p["retrograde"] else "D")
            out.append(("text",f"{name:<30}{zodiac(p['longitude']):<24}{str(p.get('house','-')):>6}{motion:>8}"))
        for name,p in missing.items():
            if p["category"] == category:
                out.append(("text",f"{name}: unavailable ({p['reason']})"))
    out += [("text","Additional-object source: Swiss Ephemeris data files and calculated points."),
            ("text","Lots use day/night reversal. Unknown times omit Vertex and lots."),
            ("head","END OF RECORD")]
    return out

def write_pdf(c,path):
    path=Path(path)
    pdf=canvas.Canvas(str(path),pagesize=letter)
    pdf.setTitle("Western Astrology Calculator | Natal Chart Record")
    pdf.setAuthor("Western Astrology Calculator")
    w,h=letter; page=0; y=0
    def new_page():
        nonlocal page,y
        if page: pdf.showPage()
        page+=1
        pdf.setStrokeColorRGB(0,0,0)
        pdf.rect(31,31,w-62,h-62,stroke=1,fill=0)
        pdf.rect(35,35,w-70,h-70,stroke=1,fill=0)
        pdf.setFont("Courier-Bold",17); pdf.drawString(49,h-61,"WESTERN ASTROLOGY CALCULATOR")
        pdf.setFont("Courier",10); pdf.drawString(49,h-79,"NATAL CHART RECORD")
        pdf.line(49,h-89,w-49,h-89)
        pdf.setFont("Courier",8); pdf.drawString(49,47,"NUMERICAL RECORD / NO INTERPRETATION")
        pdf.drawRightString(w-49,47,f"PAGE {page:02d}")
        y=h-111
    new_page()
    import textwrap
    section=""
    for kind,s in chart_lines(c):
        s=ascii_text(s)
        if kind=="head":
            if s in ("04 / NATAL ASPECTS","06 / ADDITIONAL OBJECTS") or y<100: new_page()
            section=s
            y-=8; pdf.setFont("Courier-Bold",11); pdf.drawString(49,y,s); y-=17
        elif kind=="rule":
            if y<72: new_page()
            pdf.line(49,y+5,w-49,y+5); y-=8
        else:
            for line in textwrap.wrap(s,width=81,replace_whitespace=False,drop_whitespace=False) or [""]:
                if y<72:
                    new_page()
                    if section=="04 / NATAL ASPECTS":
                        pdf.setFont("Courier-Bold",11);pdf.drawString(49,y,"04 / NATAL ASPECTS (CONT.)");y-=19
                        pdf.setFont("Courier",10);pdf.drawString(49,y,f"{'BODY A':<13}{'ASPECT':<14}{'BODY B':<13}{'ORB':>7}  MOTION");y-=10
                        pdf.line(49,y+3,w-49,y+3);y-=12
                pdf.setFont("Courier",10); pdf.drawString(49,y,line); y-=13
    pdf.save()
    return path
