"""Command-line numerical natal chart calculator."""
import argparse
import json
from pathlib import Path
from astro_core import Birth, chart, SYSTEMS
from chart_report import write_pdf

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--name",default="Unnamed")
    p.add_argument("--date",required=True,help="YYYY-MM-DD")
    p.add_argument("--time",default="",help="HH:MM; omit if unknown")
    p.add_argument("--place",required=True)
    p.add_argument("--lat",type=float,required=True)
    p.add_argument("--lon",type=float,required=True)
    p.add_argument("--zone",required=True,help="IANA zone or numeric UTC offset; use --zone=-06:00 for negative offsets")
    p.add_argument("--calendar",choices=["Gregorian","Julian"],default="Gregorian")
    p.add_argument("--fold",type=int,choices=[0,1])
    p.add_argument("--houses",choices=SYSTEMS,default="Placidus")
    p.add_argument("--pdf",type=Path)
    p.add_argument("--json",type=Path)
    a=p.parse_args()
    c=chart(Birth(a.name,a.date,a.time,a.place,a.lat,a.lon,a.zone,a.calendar,a.fold),a.houses)
    if a.pdf:write_pdf(c,a.pdf)
    data=json.dumps(c,ensure_ascii=False,indent=2)
    if a.json:a.json.write_text(data,encoding="utf-8")
    else:print(data)

if __name__=="__main__":main()
