"""Numerical tropical astrology. No interpretive or presentation dependencies."""
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from math import isfinite
import swisseph as swe
from minor_objects import additional_objects

VERSION = "3.1.0"
SIGNS = ("Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces")
BODIES = {"Sun":swe.SUN,"Moon":swe.MOON,"Mercury":swe.MERCURY,"Venus":swe.VENUS,"Mars":swe.MARS,"Jupiter":swe.JUPITER,"Saturn":swe.SATURN,"Uranus":swe.URANUS,"Neptune":swe.NEPTUNE,"Pluto":swe.PLUTO,"True Node":swe.TRUE_NODE}
SYSTEMS = {"Placidus":b"P","Whole sign":b"W","Equal":b"E","Koch":b"K","Regiomontanus":b"R","Campanus":b"C","Porphyry":b"O"}
DEFAULT_ORBS = {0:8,60:4,90:6,120:6,150:3,180:8}
ASPECT_NAMES = {0:"Conjunction",60:"Sextile",90:"Square",120:"Trine",150:"Quincunx",180:"Opposition"}
FLAGS = swe.FLG_MOSEPH | swe.FLG_SPEED

@dataclass(frozen=True)
class Birth:
    name: str
    date: str
    time: str
    place: str
    latitude: float
    longitude: float
    zone: str
    calendar: str = "Gregorian"
    fold: int | None = None

def signed(x):
    return (x + 180) % 360 - 180

def separation(a,b):
    return abs(signed(a-b))

def zodiac(lon):
    lon = lon % 360
    # Round to arcminutes before splitting so 29°60' cannot appear.
    m = round(lon*60) % 21600
    return f"{SIGNS[m//1800]} {m%1800//60:02d}°{m%60:02d}'"

def utc_jd(b):
    y,m,d = map(int,b.date.split("-"))
    if not 1000 <= y <= 2200:
        raise ValueError("Supported input years: 1000–2200.")
    if b.calendar not in ("Gregorian","Julian"):
        raise ValueError("Choose Gregorian or Julian calendar.")
    leap = y%4==0 and (b.calendar=="Julian" or y%100!=0 or y%400==0)
    if not 1<=m<=12 or not 1<=d<=(31,29 if leap else 28,31,30,31,30,31,31,30,31,30,31)[m-1]:
        raise ValueError("Invalid calendar date.")
    unknown = not b.time.strip()
    h,mi = map(int,(b.time.strip() or "12:00").split(":"))
    if not 0<=h<24 or not 0<=mi<60:
        raise ValueError("Time must be HH:MM (24-hour).")
    z=b.zone.strip()
    if z.startswith(("+","-")):
        a,c=map(int,z[1:].split(":"))
        if not 0<=a<=14 or not 0<=c<60 or (a==14 and c):
            raise ValueError("UTC offset outside ±14:00.")
        offset=(a+c/60)*(1 if z[0]=="+" else -1)
    else:
        if y<1900 or b.calendar=="Julian":
            raise ValueError("Before 1900 or for Julian dates, supply a documented numeric UTC offset (+HH:MM / -HH:MM).")
        if not z:
            raise ValueError("Enter an IANA time zone or numeric UTC offset.")
        tz=ZoneInfo(z)
        naive=datetime(y,m,d,h,mi)
        candidates=[]
        for fold in (0,1):
            aware=naive.replace(tzinfo=tz,fold=fold)
            if aware.astimezone(timezone.utc).astimezone(tz).replace(tzinfo=None)==naive:
                candidates.append((fold,aware.utcoffset().total_seconds()/3600))
        if not candidates:
            raise ValueError("This local time did not exist (DST gap).")
        if len({v for _,v in candidates})>1 and b.fold is None:
            raise ValueError("Ambiguous DST time. Choose first or second occurrence.")
        offset=next((v for f,v in candidates if f==b.fold),candidates[0][1])
    flag=swe.GREG_CAL if b.calendar=="Gregorian" else swe.JUL_CAL
    return swe.julday(y,m,d,h+mi/60-offset,flag),unknown,offset

def positions(jd):
    result={}
    for name,body in BODIES.items():
        vals, flags=swe.calc_ut(jd,body,FLAGS)
        if not all(isfinite(x) for x in vals[:4]):
            raise ValueError(f"Invalid ephemeris result for {name}.")
        result[name]={"longitude":vals[0]%360,"latitude":vals[1],"speed":vals[3],"retrograde":vals[3]<0}
    return result

def house_of(lon,cusps):
    for i,a in enumerate(cusps):
        if (lon-a)%360 < (cusps[(i+1)%12]-a)%360:
            return i+1
    raise ValueError("Invalid house cusps.")

def aspects(a,b=None,orbs=None):
    orbs=DEFAULT_ORBS if orbs is None else orbs
    same=b is None
    b=a if same else b
    rows=[]
    for i,(n,p) in enumerate(a.items()):
        for j,(m,q) in enumerate(b.items()):
            if same and j<=i: continue
            dist=separation(p["longitude"],q["longitude"])
            for angle,orb in orbs.items():
                if angle not in ASPECT_NAMES or not 0<=orb<=15:
                    raise ValueError("Aspect orbs must be 0–15 degrees.")
                error=abs(dist-angle)
                if error<=orb:
                    future=abs(separation(p["longitude"]+p.get("speed",0)*0.001,q["longitude"]+q.get("speed",0)*0.001)-angle)
                    motion="Exact" if error<1e-7 else ("Applying" if future<error else "Separating")
                    rows.append({"a":n,"aspect":ASPECT_NAMES[angle],"b":m,"orb":round(error,4),"motion":motion,"angle":angle})
    return sorted(rows,key=lambda x:x["orb"])

def patterns(points,orbs=None):
    from itertools import combinations
    edges={frozenset((x["a"],x["b"])):x["angle"] for x in aspects(points,orbs=orbs)}
    out=[]
    for group in combinations(points,3):
        e=[edges.get(frozenset(p)) for p in combinations(group,2)]
        if sorted(x for x in e if x is not None)==[90,90,180]: out.append(("T-square",group))
        if e==[120]*3: out.append(("Grand trine",group))
    for group in combinations(points,4):
        e=[edges.get(frozenset(p)) for p in combinations(group,2)]
        if sorted(x for x in e if x is not None)==[90,90,90,90,180,180]: out.append(("Grand cross",group))
    return out

def angle_points(angles):
    return {n:{"longitude":x,"speed":0} for n,x in angles.items()}

def chart_points(c):
    return {**c["positions"],**angle_points(c["angles"])}

def chart(b,system="Placidus",orbs=None,jd_override=None):
    if not (isfinite(b.latitude) and isfinite(b.longitude) and -90<b.latitude<90 and -180<=b.longitude<=180):
        raise ValueError("Enter valid latitude and longitude.")
    if system not in SYSTEMS: raise ValueError("Unknown house system.")
    jd,unknown,offset=utc_jd(b)
    if jd_override is not None: jd,unknown=jd_override,False
    p=positions(jd)
    cusps=[]; angles={}; vertex=None
    if not unknown:
        try:
            c,a=swe.houses_ex(jd,b.latitude,b.longitude,SYSTEMS[system])
        except swe.Error as exc:
            raise ValueError("House system unavailable at this latitude; select Whole sign or Equal.") from exc
        cusps=list(c)
        vertex=a[3]
        angles={"ASC":a[0],"MC":a[1],"DSC":(a[0]+180)%360,"IC":(a[1]+180)%360}
        for v in p.values(): v["house"]=house_of(v["longitude"],cusps)
    phase=(p["Moon"]["longitude"]-p["Sun"]["longitude"])%360
    phases=("New","Waxing crescent","First quarter","Waxing gibbous","Full","Waning gibbous","Last quarter","Waning crescent")
    # Angle movement is not derived from planetary longitude speeds.
    natal_aspects=aspects(p,orbs=orbs)
    natal_aspects.extend({**row,"motion":"N/A"} for row in aspects(p,angle_points(angles),orbs))
    natal_aspects.sort(key=lambda row:row["orb"])
    pattern_points={**p,**angle_points({n:x for n,x in angles.items() if n in ("ASC","MC")})}
    extra, unavailable = additional_objects(jd,p,angles,cusps,house_of,vertex)
    # Nearest of eight phase sectors, not an exact phase-event timestamp.
    return {"birth":asdict(b),"jd_ut":jd,"utc_offset_hours":offset,"unknown_time":unknown,"house_system":system,
            "positions":p,"additional_positions":extra,"additional_unavailable":unavailable,"houses":cusps,"angles":angles,"aspects":natal_aspects,"patterns":patterns(pattern_points,orbs),
            "moon_phase":{"elongation":phase,"sector":phases[int((phase+22.5)//45)%8]},
            "ephemeris":"Swiss Ephemeris / Moshier analytical","orbs":DEFAULT_ORBS if orbs is None else orbs}

def synastry(a,b,orbs=None):
    return [{**r,"motion":"N/A"} for r in aspects(chart_points(a),chart_points(b),orbs)]

def transits(natal,jd,orbs=None):
    # Natal longitudes are fixed; applying/separating reflects moving transit only.
    fixed={n:{**p,"speed":0} for n,p in chart_points(natal).items()}
    return aspects(positions(jd),fixed,orbs)

def composite(a,b,orbs=None):
    p={}
    for n,v in a["positions"].items():
        delta=signed(b["positions"][n]["longitude"]-v["longitude"])
        if abs(abs(delta)-180)<1e-8:
            raise ValueError(f"Ambiguous midpoint for {n} at opposition.")
        p[n]={"longitude":(v["longitude"]+delta/2)%360}
    # Midpoint composite planetary positions only, not a Davison chart.
    return {"positions":p,"aspects":[{**x,"motion":"N/A"} for x in aspects(p,orbs=orbs)]}

def solar_return(natal,year):
    if not 1000<=year<=2200: raise ValueError("Year outside supported range.")
    target=natal["positions"]["Sun"]["longitude"]
    birth=natal["birth"]
    _,m,d=map(int,birth["date"].split("-"))
    flag=swe.GREG_CAL if birth["calendar"]=="Gregorian" else swe.JUL_CAL
    center=swe.julday(year,m,min(d,28),12,flag)+(d-min(d,28))
    lo,hi=center-5,center+5
    def f(j): return signed(swe.calc_ut(j,swe.SUN,FLAGS)[0][0]-target)
    if not f(lo)<=0<=f(hi): raise ValueError("Solar return not bracketed.")
    for _ in range(45):
        mid=(lo+hi)/2
        if f(mid)<0: lo=mid
        else: hi=mid
    return (lo+hi)/2

def progressed_jd(natal,target):
    return natal["jd_ut"]+(target-natal["jd_ut"])/365.2422

def station_scan(start,end,names=("Mercury","Venus","Mars","Jupiter","Saturn","Uranus","Neptune","Pluto")):
    if not 0<end-start<=3660: raise ValueError("Station scan requires a range of 1–3660 days.")
    out=[]
    for n in names:
        body=BODIES[n]
        def speed(j): return swe.calc_ut(j,body,FLAGS)[0][3]
        lo=start; v=speed(lo)
        while lo<end:
            hi=min(lo+1,end); w=speed(hi)
            if (v<0)!=(w<0):
                l,r=lo,hi
                for _ in range(35):
                    mid=(l+r)/2
                    if (speed(mid)<0)==(v<0): l=mid
                    else: r=mid
                out.append({"body":n,"jd_ut":(l+r)/2,"station":"Retrograde" if w<0 else "Direct"})
            lo,v=hi,w
    return sorted(out,key=lambda x:x["jd_ut"])

def utc_label(jd):
    y,m,d,h=swe.revjul(jd,swe.GREG_CAL)
    minute=round(h*60)
    if minute==1440: return utc_label(swe.julday(y,m,d,0,swe.GREG_CAL)+1)
    return f"{y:04d}-{m:02d}-{d:02d} {minute//60:02d}:{minute%60:02d} UTC"

def range_positions(start,end,step=1):
    if not 0<step or not 0<=end-start<=36600 or (end-start)/step>10000:
        raise ValueError("Limit: 10,001 samples; positive step; at most 100 years.")
    i=0
    while start+i*step<=end+1e-9:
        jd=start+i*step
        for name,v in positions(jd).items():
            yield {"jd_ut":jd,"utc":utc_label(jd),"body":name,**v}
        i+=1

def aspect_scan(start,end,moving,other,angle,natal_lon=None):
    """Exact geocentric aspect epochs; scan at 6-hour intervals and bisect crossings.
    If natal_lon is supplied, the second body is fixed at the natal longitude.
    """
    if not 0<end-start<=3660: raise ValueError("Aspect search range: up to ten years.")
    if moving not in BODIES or (other not in BODIES and (natal_lon is None or other not in ("ASC","MC","DSC","IC"))) or angle not in ASPECT_NAMES:
        raise ValueError("Select valid bodies and aspect.")
    if moving==other and natal_lon is None: raise ValueError("Choose distinct moving bodies.")
    targets=[angle] if angle in (0,180) else [angle,-angle]
    def lon(j,n):return swe.calc_ut(j,BODIES[n],FLAGS)[0][0]
    def f(j,t):return signed(lon(j,moving)-(lon(j,other) if natal_lon is None else natal_lon)-t)
    out=[]
    for t in targets:
        lo=start; v=f(lo,t)
        while lo<end:
            hi=min(lo+.25,end); w=f(hi,t)
            if abs(v)<1e-9: out.append(lo)
            if v*w<0 and abs(v-w)<180:
                l,r=lo,hi
                for _ in range(35):
                    mid=(l+r)/2
                    if (f(mid,t)<0)==(v<0):l=mid
                    else:r=mid
                out.append((l+r)/2)
            lo,v=hi,w
        if abs(v)<1e-9:out.append(end)
    result=[]
    for j in sorted(out):
        if not result or abs(j-result[-1])>1e-5:result.append(j)
    return result
