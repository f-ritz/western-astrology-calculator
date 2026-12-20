"""Western Astrology Calculator desktop application; all calculations live in astro_core."""
import csv, json, sys, threading
from datetime import date, datetime
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from astro_core import (Birth, chart, zodiac, utc_jd, utc_label, positions, aspects, synastry,
                        composite, transits, solar_return, progressed_jd, station_scan,
                        range_positions, aspect_scan, chart_points, BODIES, ASPECT_NAMES, SYSTEMS, DEFAULT_ORBS, VERSION)
from chart_report import write_pdf, chart_lines
from minor_objects import MAIN_MINOR, NUMBERED, LUNAR_POINTS, ANGLE_LOTS

class BirthForm(ttk.Frame):
    def __init__(self,parent,title):
        super().__init__(parent,padding=12)
        self.vars={}
        ttk.Label(self,text=title,style="Heading.TLabel").grid(row=0,column=0,columnspan=2,sticky="w",pady=(0,12))
        fields=[("name","Name",""),("date","Date (YYYY-MM-DD)",""),("time","Time (HH:MM; blank if unknown)",""),
                ("place","City / country",""),("latitude","Latitude",""),("longitude","Longitude",""),
                ("zone","IANA zone or UTC offset",""),("calendar","Calendar","Gregorian"),("fold","DST occurrence","Automatic")]
        for row,(key,label,default) in enumerate(fields,1):
            ttk.Label(self,text=label).grid(row=row,column=0,sticky="w",pady=5,padx=(0,12))
            v=tk.StringVar(value=default); self.vars[key]=v
            opts={"calendar":["Gregorian","Julian"],"fold":["Automatic","First","Second"]}.get(key)
            widget=ttk.Combobox(self,textvariable=v,values=opts,state="readonly",width=28) if opts else ttk.Entry(self,textvariable=v,width=30)
            widget.grid(row=row,column=1,sticky="ew",pady=5)
        self.columnconfigure(1,weight=1)
        ttk.Button(self,text="Look up location…",command=self.lookup).grid(row=10,column=1,sticky="e",pady=8)
        ttk.Label(self,text="Review coordinates and time zone before calculating.\nHistorical dates require a documented UTC offset.",wraplength=330).grid(row=11,column=0,columnspan=2,sticky="w",pady=4)
    def get(self):
        v={k:x.get().strip() for k,x in self.vars.items()}
        if not v["place"]: raise ValueError("Enter a location, or a descriptive label for manual coordinates.")
        v["name"]=v["name"] or "Unnamed"
        v["latitude"]=float(v["latitude"]); v["longitude"]=float(v["longitude"])
        v["fold"]={"Automatic":None,"First":0,"Second":1}[v["fold"]]
        return Birth(**v)
    def lookup(self):
        query=self.vars["place"].get().strip()
        if not query: messagebox.showwarning("Location","Enter city and country."); return
        def work():
            try:
                from geopy.geocoders import Nominatim
                from timezonefinder import TimezoneFinder
                loc=Nominatim(user_agent=f"western-astrology-calculator/{VERSION}").geocode(query,exactly_one=True,timeout=15)
                if not loc: raise ValueError("No location matched. Enter coordinates manually.")
                zone=TimezoneFinder().timezone_at(lat=loc.latitude,lng=loc.longitude)
                if not zone: raise ValueError("No time zone found. Enter coordinates and offset manually.")
                def apply():
                    if messagebox.askyesno("Confirm location",f"{loc.address}\n\n{loc.latitude:.5f}, {loc.longitude:.5f}\n{zone}\n\nUse this location?"):
                        self.vars["latitude"].set(f"{loc.latitude:.6f}");self.vars["longitude"].set(f"{loc.longitude:.6f}");self.vars["zone"].set(zone)
                self.after(0,apply)
            except Exception as e:
                self.after(0,lambda msg=str(e):messagebox.showerror("Lookup failed",msg))
        threading.Thread(target=work,daemon=True).start()

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Western Astrology Calculator")
        self.set_app_icon()
        self.geometry("1140x780"); self.minsize(980,680)
        self.option_add("*Font",("Segoe UI",10) if sys.platform=="win32" else ("TkDefaultFont",10))
        style=ttk.Style()
        if "vista" in style.theme_names(): style.theme_use("vista")
        style.configure("Heading.TLabel",font=("Segoe UI",12,"bold"))
        style.configure("AppTitle.TLabel",font=("Segoe UI",20,"bold"))
        style.configure("TButton",padding=(12,7)); style.configure("TNotebook.Tab",padding=(16,8))
        top=ttk.Frame(self,padding=(20,14));top.pack(fill="x")
        ttk.Label(top,text="Western Astrology Calculator",style="AppTitle.TLabel").pack(anchor="w")
        ttk.Label(top,text=f"Numerical chart workstation  /  v{VERSION}").pack(anchor="w",pady=(2,0))
        bar=ttk.Frame(self,padding=(20,0,20,10));bar.pack(fill="x")
        ttk.Label(bar,text="House system").pack(side="left")
        self.system=tk.StringVar(value="Placidus")
        ttk.Combobox(bar,textvariable=self.system,values=list(SYSTEMS),state="readonly",width=17).pack(side="left",padx=8)
        self.orbvars={a:tk.StringVar(value=str(o)) for a,o in DEFAULT_ORBS.items()}
        ttk.Button(bar,text="Aspect orbs…",command=self.edit_orbs).pack(side="left",padx=8)
        self.nb=ttk.Notebook(self);self.nb.pack(fill="both",expand=True,padx=20,pady=(0,12))
        self.status=tk.StringVar(value="Ready. No chart data has been saved.")
        ttk.Label(self,textvariable=self.status,relief="sunken",padding=(10,6)).pack(fill="x",side="bottom")
        self.latest=None
        self.make_natal();self.make_compare();self.make_forecast();self.make_research()
    def set_app_icon(self):
        assets = Path(__file__).resolve().parent
        if sys.platform == "win32":
            try:
                self.iconbitmap(default=str(assets / "icon.ico"))
                return
            except tk.TclError:
                pass
        self._app_icon = tk.PhotoImage(file=str(assets / "icon.png"))
        self.iconphoto(True, self._app_icon)
    def orbs(self):
        o={a:float(v.get()) for a,v in self.orbvars.items()}
        if any(not 0<=v<=15 for v in o.values()):raise ValueError("Orbs must be 0–15 degrees.")
        return o
    def edit_orbs(self):
        w=tk.Toplevel(self);w.title("Aspect orbs (degrees)");w.transient(self);w.grab_set()
        f=ttk.Frame(w,padding=20);f.pack()
        for i,(a,v) in enumerate(self.orbvars.items()):
            ttk.Label(f,text=f"{a}°").grid(row=i,column=0,pady=4,padx=10)
            ttk.Entry(f,textvariable=v,width=10).grid(row=i,column=1)
        ttk.Button(f,text="Done",command=w.destroy).grid(row=6,columnspan=2,pady=8)
    def tab(self,name):
        f=ttk.Frame(self.nb,padding=12);self.nb.add(f,text=name);return f
    def output(self,parent):
        f=ttk.Frame(parent); f.pack(side="left",fill="both",expand=True,padx=(12,0))
        t=tk.Text(f,wrap="none",font=("Consolas",10),relief="flat",borderwidth=1,padx=10,pady=10,state="disabled")
        ys=ttk.Scrollbar(f,orient="vertical",command=t.yview);xs=ttk.Scrollbar(f,orient="horizontal",command=t.xview)
        t.configure(yscrollcommand=ys.set,xscrollcommand=xs.set)
        t.grid(row=0,column=0,sticky="nsew");ys.grid(row=0,column=1,sticky="ns");xs.grid(row=1,column=0,sticky="ew")
        f.rowconfigure(0,weight=1);f.columnconfigure(0,weight=1)
        return t
    def show(self,t,s):
        t.configure(state="normal");t.delete("1.0","end");t.insert("1.0",s);t.configure(state="disabled")
    def safe(self,fn):
        try:fn()
        except Exception as e:messagebox.showerror("Calculation error",str(e));self.status.set("Calculation failed; check inputs.")
    def make_natal(self):
        tab=self.tab("Natal chart")
        left=ttk.Frame(tab);left.pack(side="left",fill="y")
        self.natal=BirthForm(left,"Subject details");self.natal.pack(fill="x")
        ttk.Button(left,text="Calculate natal chart",command=lambda:self.safe(self.calculate)).pack(fill="x",pady=(10,5))
        ttk.Button(left,text="Save chart PDF…",command=lambda:self.safe(self.pdf)).pack(fill="x",pady=5)
        ttk.Button(left,text="Export chart JSON…",command=lambda:self.safe(self.export_json)).pack(fill="x",pady=5)
        self.nout=self.output(tab)
        self.show(self.nout,"Enter birth details, then select Calculate natal chart.")
    def calculate(self):
        self.latest=None
        self.show(self.nout,"Calculating…")
        self.latest=chart(self.natal.get(),self.system.get(),self.orbs())
        self.show(self.nout,"\n".join(("\n" if k=="head" else "")+s if k!="rule" else "-"*62 for k,s in chart_lines(self.latest)))
        self.status.set(f"Natal chart calculated. {len(self.latest['additional_positions'])} additional positions; {len(self.latest['additional_unavailable'])} unavailable. PDF and JSON ready.")
    def pdf(self):
        if self.latest is None:raise ValueError("Calculate a natal chart first.")
        p=filedialog.asksaveasfilename(defaultextension=".pdf",filetypes=[("PDF document","*.pdf")],initialfile="natal_chart.pdf")
        if p:write_pdf(self.latest,p);self.status.set(f"Saved {p}")
    def export_json(self):
        if self.latest is None:raise ValueError("Calculate a natal chart first.")
        p=filedialog.asksaveasfilename(defaultextension=".json",filetypes=[("JSON","*.json")],initialfile="natal_chart.json")
        if p:Path(p).write_text(json.dumps(self.latest,indent=2,ensure_ascii=False),encoding="utf-8");self.status.set(f"Saved {p}")
    def fmt_aspects(self,rows):
        return "\n".join(f"{r['a']:13} {r['aspect']:13} {r['b']:13} {r['orb']:5.2f}°  {r['motion']}" for r in rows) or "No aspects within selected orbs."
    def fmt_positions(self,p):
        return "\n".join(f"{n:13} {zodiac(v['longitude'])}" for n,v in p.items())
    def make_compare(self):
        tab=self.tab("Synastry / composite")
        left=ttk.Frame(tab);left.pack(side="left",fill="y")
        ttk.Label(left,text="Subject A uses the Natal chart tab.",wraplength=340).pack(anchor="w")
        self.other=BirthForm(left,"Subject B");self.other.pack(fill="x")
        ttk.Button(left,text="Calculate synastry",command=lambda:self.safe(lambda:self.compare(False))).pack(fill="x",pady=5)
        ttk.Button(left,text="Calculate midpoint composite",command=lambda:self.safe(lambda:self.compare(True))).pack(fill="x",pady=5)
        self.cout=self.output(tab)
    def compare(self,mid):
        a=chart(self.natal.get(),self.system.get(),self.orbs());b=chart(self.other.get(),self.system.get(),self.orbs())
        warning="UNKNOWN BIRTH TIME: noon estimate; time-sensitive positions are uncertain.\n\n" if a["unknown_time"] or b["unknown_time"] else ""
        if mid:
            c=composite(a,b,self.orbs());s="MIDPOINT COMPOSITE / planetary longitudes only\n\n"+self.fmt_positions(c["positions"])+"\n\n"+self.fmt_aspects(c["aspects"])
        else:s="SYNASTRY / Subject A × Subject B\n\n"+self.fmt_aspects([{**r,"motion":"N/A"} for r in synastry(a,b,self.orbs())])
        self.show(self.cout,warning+s);self.status.set("Comparison calculated.")
    def make_forecast(self):
        tab=self.tab("Transits / returns")
        left=ttk.Frame(tab,padding=12);left.pack(side="left",fill="y")
        ttk.Label(left,text="Target epoch (UTC)",style="Heading.TLabel").pack(anchor="w",pady=(0,12))
        self.target=tk.StringVar(value=date.today().isoformat())
        self.targettime=tk.StringVar(value="12:00")
        for label,v in [("Date",self.target),("Time",self.targettime)]:
            ttk.Label(left,text=label).pack(anchor="w");ttk.Entry(left,textvariable=v,width=30).pack(fill="x",pady=(2,10))
        ttk.Label(left,text="Uses subject from Natal chart tab.\nSolar return uses birth location and target year.",wraplength=300).pack(anchor="w",pady=8)
        for name,mode in [("Transit aspects","transit"),("Solar return","return"),("Secondary progression","progress")]:
            ttk.Button(left,text=name,command=lambda m=mode:self.safe(lambda:self.forecast(m))).pack(fill="x",pady=5)
        self.fout=self.output(tab)
    def epoch(self,d,t="00:00"):
        return utc_jd(Birth("Epoch",d,t,"UTC",0,0,"+00:00"))[0]
    def forecast(self,mode):
        natal=chart(self.natal.get(),self.system.get(),self.orbs());jd=self.epoch(self.target.get(),self.targettime.get())
        warning="UNKNOWN BIRTH TIME: natal data is a noon estimate.\n\n" if natal["unknown_time"] else ""
        if mode=="transit":s="TRANSITS TO NATAL\n"+utc_label(jd)+"\n\n"+self.fmt_aspects(transits(natal,jd,self.orbs()))
        elif mode=="return":
            j=solar_return(natal,int(self.target.get()[:4]));s="SOLAR RETURN / "+utc_label(j)+"\n\n"+self.fmt_positions(positions(j))
            if not natal["unknown_time"]:
                c=chart(self.natal.get(),self.system.get(),self.orbs(),jd_override=j)
                s+="\n\nHOUSE CUSPS (birth location)\n"+"\n".join(f"{i+1:02}  {zodiac(x)}" for i,x in enumerate(c["houses"]))
        else:
            if jd<natal["jd_ut"]:raise ValueError("Progression target cannot precede birth.")
            j=progressed_jd(natal,jd);p=positions(j)
            s="SECONDARY PROGRESSION / day-for-year\nEphemeris epoch: "+utc_label(j)+"\n\n"+self.fmt_positions(p)+"\n\n"+self.fmt_aspects(p and aspects(p,orbs=self.orbs()))
        self.show(self.fout,warning+s);self.status.set("Forecast calculated.")
    def make_research(self):
        tab=self.tab("Ephemeris / research")
        left=ttk.Frame(tab,padding=12);left.pack(side="left",fill="y")
        ttk.Label(left,text="UTC date range",style="Heading.TLabel").pack(anchor="w",pady=(0,10))
        self.start=tk.StringVar(value=date.today().isoformat());self.end=tk.StringVar(value=f"{date.today().year+1}-01-01");self.step=tk.StringVar(value="1")
        for name,v in [("Start",self.start),("End",self.end),("Step (days)",self.step)]:
            ttk.Label(left,text=name).pack(anchor="w");ttk.Entry(left,textvariable=v,width=30).pack(fill="x",pady=(2,10))
        ttk.Button(left,text="Find planetary stations",command=lambda:self.safe(self.stations)).pack(fill="x",pady=5)
        ttk.Button(left,text="Export ephemeris CSV…",command=lambda:self.safe(self.research)).pack(fill="x",pady=5)
        ttk.Separator(left).pack(fill="x",pady=8)
        ttk.Label(left,text="Exact aspect search",style="Heading.TLabel").pack(anchor="w")
        self.moving=tk.StringVar(value="Venus");self.otherbody=tk.StringVar(value="Mars");self.aspect=tk.StringVar(value="Conjunction");self.fixed=tk.BooleanVar(value=False)
        for label,var,values in [("Moving body",self.moving,list(BODIES)),("Second body",self.otherbody,list(BODIES)+["ASC","MC","DSC","IC"]),("Aspect",self.aspect,list(ASPECT_NAMES.values()))]:
            ttk.Label(left,text=label).pack(anchor="w")
            ttk.Combobox(left,textvariable=var,values=values,state="readonly",width=26).pack(fill="x",pady=2)
        ttk.Checkbutton(left,text="Use fixed natal position of second body",variable=self.fixed).pack(anchor="w",pady=4)
        ttk.Button(left,text="Find exact aspects",command=lambda:self.safe(self.events)).pack(fill="x",pady=4)
        self.rout=self.output(tab)
    def events(self):
        a,b=self.epoch(self.start.get()),self.epoch(self.end.get())
        moving,other=self.moving.get(),self.otherbody.get()
        angle=next(k for k,v in ASPECT_NAMES.items() if v==self.aspect.get())
        fixed=None
        if self.fixed.get():
            points=chart_points(chart(self.natal.get(),self.system.get(),self.orbs()))
            if other not in points:raise ValueError("This natal angle is unavailable without an exact birth time.")
            fixed=points[other]["longitude"]
        self.background("Scanning aspects",lambda:aspect_scan(a,b,moving,other,angle,fixed),lambda r:self.show(self.rout,"\n".join(utc_label(j) for j in r) or "No exact crossings."))
    def stations(self):
        a,b=self.epoch(self.start.get()),self.epoch(self.end.get())
        self.background("Scanning stations",lambda:station_scan(a,b),lambda r:self.show(self.rout,"\n".join(f"{utc_label(x['jd_ut'])}  {x['body']:10} {x['station']}" for x in r) or "No stations."))
    def research(self):
        a,b=self.epoch(self.start.get()),self.epoch(self.end.get());step=float(self.step.get())
        p=filedialog.asksaveasfilename(defaultextension=".csv",filetypes=[("CSV","*.csv")],initialfile="ephemeris.csv")
        if not p:return
        def work():
            rows=range_positions(a,b,step)
            first=next(rows)
            with open(p,"w",newline="",encoding="utf-8") as f:
                w=csv.DictWriter(f,fieldnames=list(first));w.writeheader();w.writerow(first);w.writerows(rows)
            return p
        self.background("Exporting ephemeris",work,lambda r:self.show(self.rout,f"Saved {r}"))
    def background(self,label,work,done):
        self.status.set(label+"…")
        def run():
            try:
                result=work()
                self.after(0,lambda:(done(result),self.status.set("Complete.")))
            except Exception as e:self.after(0,lambda msg=str(e):(messagebox.showerror("Error",msg),self.status.set("Failed.")))
        threading.Thread(target=run,daemon=True).start()

def main():
    if "--self-test" in sys.argv:
        import tempfile
        assets = Path(__file__).resolve().parent
        if not all((assets / name).is_file() for name in ("icon.ico", "icon.png")):
            raise RuntimeError("Application icon resources are missing.")
        c=chart(Birth("Test","2000-01-01","12:00","Greenwich",51.48,0,"+00:00"))
        required=set(MAIN_MINOR)|set(NUMBERED)|set(LUNAR_POINTS)|set(ANGLE_LOTS)|{"True South Node","Mean South Node"}
        if not required.issubset(c["additional_positions"]):
            raise RuntimeError("Packaged ephemeris data missing: "+str(c["additional_unavailable"]))
        with tempfile.TemporaryDirectory() as d:
            p=write_pdf(c,Path(d)/"test.pdf")
            if not p.exists() or abs(c["positions"]["Sun"]["longitude"]-280.37)>0.1:raise RuntimeError("Smoke test failed.")
        return
    app=App();app.mainloop()

if __name__=="__main__":main()
