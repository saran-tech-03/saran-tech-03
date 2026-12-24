#!/usr/bin/env python3
"""Generate local, script-free SVG panels from public GitHub metadata."""
import datetime as dt
import html
import json
import math
import os
from pathlib import Path
import urllib.request
import urllib.parse

ROOT = Path(__file__).resolve().parents[1]
USER = "saransb0325"
PALETTES = {
    "dark": ("#040C09", "#0A1912", "#1C5038", "#46FFA2", "#D1F7E0", "#91B9A4", "#1C392A"),
    "light": ("#F2FBF5", "#FFFFFF", "#A4D3B5", "#087D43", "#173A29", "#456B55", "#DCF0E1"),
}

def esc(s): return html.escape(str(s), quote=True)
def t(x,y,s,size=16,c=None,anchor="start",weight=400):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{c or fg}" text-anchor="{anchor}" font-weight="{weight}">{esc(s)}</text>'
def rect(x,y,w,h,fill=None,stroke=None,rx=8):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill or panel}" stroke="{stroke or edge}"/>'
def path(d,c=None,**kwargs):
    return f'<path d="{d}" fill="none" stroke="{c or accent}" ' + " ".join(f'{k.replace("_","-")}="{v}"' for k,v in kwargs.items()) + "/>"
def svg(name,w,h,body):
    out=ROOT/"assets"/theme/(name+".svg")
    out.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="ui-monospace, SFMono-Regular, Consolas, monospace"><title>{esc(name.replace("-"," ").title())}</title>{rect(.5,.5,w-1,h-1,bg,edge,14)}{body}</svg>\n',encoding="utf-8")
def heading(label,sub=""):
    return t(24,34,label,17,accent,weight=700)+ (t(876,34,sub,11,muted,"end") if sub else "")+path("M24 48 H876",edge)
def card(x,y,w,h,label,value=None,desc=None):
    b=rect(x,y,w,h)+t(x+16,y+24,label,12,muted,weight=700)
    if value is not None: b+=t(x+16,y+57,value,25,accent,weight=700)
    if desc: b+=t(x+16,y+h-15,desc,11,muted)
    return b
def short(s,n): return str(s or "")[:n-1]+"…" if len(str(s or ""))>n else str(s or "")
def anim(attr,vals,dur,begin="0s"):
    return f'<animate attributeName="{attr}" values="{vals}" dur="{dur}" begin="{begin}" repeatCount="indefinite"/>'
def static():
    b=""
    for x in range(20,900,28):
        b+=path(f"M{x} 8 V270",edge,stroke_width=".45",opacity=".45")
    for y in range(12,280,24): b+=path(f"M9 {y} H891",edge,stroke_width=".45",opacity=".45")
    for i in range(15):
        x=22+i*60
        b+=f'<g opacity=".28">{t(x,20+(i*13)%80,"1010",11,accent)}{anim("opacity",".1;.45;.1",str(3+i%4)+"s",str(i/7)+"s")}</g>'
    b+=path("M24 66 V24 H160 M740 24 H876 V66 M24 210 V252 H160 M740 252 H876 V210",accent,stroke_width=2)
    b+=t(34,46,"SARAN_OS / v2.0",13,accent,weight=700)+t(866,46,"PROFILE INTERFACE",13,muted,"end")
    b+=f'<g transform="translate(690 133)"><circle r="86" stroke="{edge}" stroke-dasharray="3 7" fill="none"/><circle r="73" stroke="{accent}" stroke-dasharray="55 405" fill="none" stroke-width="2"><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="9s" repeatCount="indefinite"/></circle><circle r="61" fill="{panel}" stroke="{edge}"/><path d="M-34 -34 L0 -48 34 -34 V5 Q34 37 0 52 Q-34 37 -34 5 Z" fill="{grid}" stroke="{accent}" stroke-width="2"/>{path("M-17 0 L-4 13 20 -15",accent,stroke_width=5,stroke_linecap="round")}</g>'
    b+=t(52,131,"S A R A N",56,fg,weight=700)+t(55,160,"CYBERSECURITY ENGINEERING STUDENT",16,accent)+t(55,188,"RESEARCH / LEARN / BUILD / SECURE",13,muted)+t(55,222,"Krishnagiri, Tamil Nadu, India",13,fg)
    b+=f'<rect x="26" y="20" width="848" height="1.5" fill="{accent}" opacity=".3">{anim("y","20;252;20","8s")}</rect>'
    svg("hero",900,276,'<style>@keyframes glow{0%,100%{opacity:1;filter:drop-shadow(0 0 2px #46FFA2)}50%{opacity:.55;filter:drop-shadow(0 0 12px #46FFA2)}}text[font-size="56"]{animation:glow 3s ease-in-out infinite}g[transform="translate(690 133)"]{animation:glow 4s ease-in-out infinite}</style>'+b)
    b=heading("IDENTITY TERMINAL","PROFILE BOOT SEQUENCE")
    for i,s in enumerate(["$ whoami  →  Saran","> Cybersecurity Engineering student","> Ethical hacking enthusiast / aspiring security researcher","> Learning through authorized labs and independent research"]):
        b+=f'<g>{t(28,78+i*27,s,15,accent if i==0 else fg)}{anim("opacity","0;0;1;1;1",str(8)+"s",str(i*.42)+"s")}</g>'
    b+=f'<rect x="29" y="181" width="10" height="15" fill="{accent}">{anim("opacity","1;1;0;0;1","1.4s")}</rect>'
    svg("boot",900,214,b)
    b=path("M0 16 H100 L118 4 H190 L208 16 H400 L418 28 H482 L500 16 H692 L710 4 H782 L800 16 H900",edge,stroke_width=1.5)
    for x in [100,190,400,482,710,800]: b+=f'<circle cx="{x}" cy="16" r="3" fill="{accent}"/>'
    b+=f'<circle cy="16" r="4" fill="{accent}">{anim("cx","12;888;12","9s")}</circle>'
    svg("divider",900,32,b)
    b=heading("SECURITY MODULES","LEARNING INTERESTS")
    groups=[("OFFENSIVE SECURITY",["Ethical hacking","Penetration testing","Web application security","Vulnerability assessment"]),("DEFENSIVE SECURITY",["Network security","Defensive security","Digital forensics","Security research"])]
    for i,(label,items) in enumerate(groups):
        x=24+i*432
        b+=rect(x,62,420,172)+t(x+18,92,label,16,accent,weight=700)
        for j,item in enumerate(items): b+=t(x+18,121+j*26,"+ "+item,15,fg)
    svg("modules",900,248,b)
    b=heading("LEARNING ROADMAP","PLANNED LEARNING SEQUENCE")
    steps=["Networking","Linux admin","Python","Ethical hacking","OWASP Top 10","Authorized labs","Research"]
    points=[(86+i*121,105) for i in range(7)]
    b+=path("M86 105 H812",edge,stroke_width=3)
    for i,((x,y),s) in enumerate(zip(points,steps)):
        b+=f'<circle cx="{x}" cy="{y}" r="17" fill="{panel}" stroke="{accent}" stroke-width="2"/>'+t(x,y+5,str(i+1),14,accent,"middle",700)+t(x,143,s,11,fg,"middle")
    svg("roadmap",900,166,b)
    svg("footer",900,82,path("M24 20 H260 L276 32 H624 L640 20 H876",edge)+t(450,55,"DRIVEN BY CURIOSITY / DEFINED BY INTEGRITY / DEDICATED TO SECURITY",13,accent,"middle",700))

def request(url, payload=None, token=None):
    headers={"Accept":"application/vnd.github+json","User-Agent":"SARAN_OS-dashboard"}
    if token: headers["Authorization"]="Bearer "+token
    if payload is not None: headers["Content-Type"]="application/json"
    req=urllib.request.Request(url,data=json.dumps(payload).encode() if payload is not None else None,headers=headers)
    with urllib.request.urlopen(req,timeout=35) as response: return json.load(response)

def fetch():
    data={"repos":None,"calendar":None,"metrics":None,"updated":dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")}
    try:
        repos=[]
        for page_num in range(1, 11):
            page=request(f"https://api.github.com/users/{USER}/repos?type=owner&sort=updated&direction=desc&per_page=100&page={page_num}")
            repos.extend(page)
            if len(page)<100: break
        data["repos"]=[{k:r.get(k) for k in ("name","description","language","stargazers_count","forks_count","updated_at","pushed_at","fork","archived")} for r in repos if not r.get("private")]
        data["repos_truncated"]=len(page)==100
    except Exception as e:
        print("Repository feed unavailable:",type(e).__name__,str(e)[:150])
    token=os.environ.get("GH_TOKEN")
    if token:
        query="""query($login:String!){user(login:$login){followers{totalCount} contributionsCollection{totalCommitContributions totalIssueContributions totalPullRequestContributions totalPullRequestReviewContributions contributionCalendar{totalContributions weeks{contributionDays{date weekday contributionCount}}}}}}"""
        try:
            r=request("https://api.github.com/graphql",{"query":query,"variables":{"login":USER}},token)
            if r.get("errors"): raise RuntimeError("GitHub returned GraphQL errors; check token access.")
            u=r["data"]["user"]
            cc=u["contributionsCollection"]
            data["calendar"]=cc["contributionCalendar"]
            data["metrics"]={k:v for k,v in cc.items() if k!="contributionCalendar"}
            data["metrics"]["followers"]=u["followers"]["totalCount"]
        except Exception as e:
            print("Contribution data unavailable:",type(e).__name__,str(e)[:150])
    else: print("No GH_TOKEN: contribution data unavailable.")
    return data

def unavailable(name,title,msg):
    svg(name,900,144,heading(title,"DATA UNAVAILABLE")+t(450,93,msg,16,muted,"middle")+t(450,119,"Run the dashboard workflow to refresh.",12,muted,"middle"))
def visual(data):
    repos=data.get("repos")
    cal=data.get("calendar")
    metrics=data.get("metrics")
    stamp=data.get("updated","Not refreshed")
    if repos is None:
        for name,title in [("repos","REPOSITORY DATABASE"),("latest","RECENT REPOSITORY ACTIVITY"),("languages","REPOSITORY LANGUAGES")]:
            unavailable(name,title,"Awaiting public repository data.")
    else:
        selected=[r for r in repos if r["name"].lower()!=USER and not r.get("fork") and not r.get("archived")][:4]
        for name,title,rows in [("repos","REPOSITORY DATABASE",selected),("latest","RECENT REPOSITORY ACTIVITY",repos[:4])]:
            b=heading(title,stamp)
            if not rows:
                b+=t(450,95,"No matching public repositories yet.",16,muted,"middle")
                svg(name,900,130,b)
                continue
            for i,r in enumerate(rows):
                x=24+(i%2)*432;y=62+(i//2)*105
                b+=rect(x,y,420,94)+t(x+14,y+24,short(r["name"],34),17,accent,weight=700)
                b+=t(x+14,y+46,short(r.get("description") or "No description provided",49),12,fg)
                b+=t(x+14,y+70,f'{r.get("language") or "Unspecified"} / stars {r.get("stargazers_count",0)} / updated {(r.get("updated_at") or "")[:10]}',11,muted)
            svg(name,900,62+math.ceil(len(rows)/2)*105+8,b)
        from collections import Counter
        counts=Counter(r["language"] for r in repos if r.get("language"))
        b=heading("REPOSITORY LANGUAGES","PRIMARY LANGUAGES / PUBLIC REPOSITORIES")
        for i,(lang,n) in enumerate(counts.most_common(6)):
            y=65+i*29
            b+=t(24,y+15,short(lang,22),13,fg)+rect(230,y,550,17,grid,edge,3)+rect(230,y,max(1,550*n/max(counts.values())),17,accent,accent,3)+t(870,y+14,n,13,accent,"end")
        if not counts:b+=t(450,94,"No language data available.",15,muted,"middle")
        svg("languages",900,max(124,78+len(counts.most_common(6))*29),b)
    if cal is None:
        for name,title in [("activity","CONTRIBUTION ACTIVITY"),("snake","CONTRIBUTION SNAKE"),("pacman","CONTRIBUTION PAC-MAN"),("city","3D CONTRIBUTION CITY")]:
            unavailable(name,title,"Awaiting contribution calendar data.")
    else:
        weeks=cal["weeks"]
        values=[sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks]
        b=heading("CONTRIBUTION ACTIVITY","WEEKLY TOTALS / LAST YEAR")
        maxv=max(values+[1])
        for i in range(5): 
            y=66+i*30;b+=path(f"M50 {y} H870",edge)+t(40,y+4,round(maxv*(4-i)/4),10,muted,"end")
        coords=[(50+i*820/max(1,len(values)-1),186-v/maxv*120) for i,v in enumerate(values)]
        if coords:
            b+=path("M"+" L".join(f"{x:.2f} {y:.2f}" for x,y in coords),accent,stroke_width=2,stroke_linejoin="round")
        b+=t(50,212,"Older",11,muted)+t(870,212,"Recent",11,muted,"end")
        svg("activity",900,232,b)
        cells=[(i,d["weekday"],d["contributionCount"]) for i,w in enumerate(weeks) for d in w["contributionDays"]]
        peak=max([n for _,_,n in cells]+[1])
        step=min(15,820/max(1,len(weeks)))
        for kind in ("snake","pacman"):
            b=heading("CONTRIBUTION "+kind.upper(),"ANIMATED CALENDAR / LAST YEAR")
            for i,j,n in cells:
                x=40+i*step;y=66+j*step
                b+=f'<rect x="{x:.2f}" y="{y:.2f}" width="{step-2:.2f}" height="{step-2:.2f}" rx="2" fill="{accent if n else grid}" opacity="{.28+.72*math.sqrt(n/peak) if n else 1}" stroke="{edge}" stroke-width=".3"/>'
            route=[]
            for j in range(7):
                xs=range(len(weeks)) if j%2==0 else reversed(range(len(weeks)))
                route += [(40+i*step+(step-2)/2,66+j*step+(step-2)/2) for i in xs]
            if route:
                motion="M"+" L".join(f"{x:.2f} {y:.2f}" for x,y in route)
                if kind=="snake":
                    for k in range(6):
                        b+=f'<circle r="{max(2,step*.38-k*.25):.2f}" fill="{fg}" stroke="{accent}" opacity="{1-k*.11}"><animateMotion path="{motion}" dur="35s" begin="{k*.14}s" repeatCount="indefinite"/></circle>'
                else:
                    b+=f'<g><path d="M0 0 L6 -5 A8 8 0 1 0 6 5 Z" fill="#E9C548" stroke="{bg}"/><animateMotion path="{motion}" dur="35s" repeatCount="indefinite" rotate="auto"/></g>'
            b+=t(40,192,"Calendar shading reflects actual contribution counts; animation is decorative.",11,muted)
            svg(kind,900,208,b)
        b=heading("NEON CONTRIBUTION CITY","ISOMETRIC / LAST YEAR")

        active_days=sum(1 for _,_,n in cells if n>0)
        peak_day=max((n for _,_,n in cells),default=0)

        b+=card(24,62,276,76,"CONTRIBUTIONS",str(cal["totalContributions"]))
        b+=card(312,62,276,76,"ACTIVE DAYS",str(active_days))
        b+=card(600,62,276,76,"PEAK ACTIVITY",str(peak_day))

        for i,j,n in sorted(cells,key=lambda q:q[0]*2.3+q[1]*9):
            x=128+i*13-j*7
            y=220+i*2.3+j*9
            h=8+76*math.sqrt(n/max(peak_day,1)) if n else 0
            top=y-h

            b+=f'<path d="M{x} {y} l8 -3 8 3 -8 3 Z" fill="{grid}" stroke="{edge}" stroke-width=".7"/>'

            if n:
                b+=f'<path d="M{x} {top} l8 3 v{h} l-8 -3 Z" fill="{accent}" opacity=".38" stroke="{accent}" stroke-width=".7"/>'
                b+=f'<path d="M{x+8} {top+3} l8 -3 v{h} l-8 3 Z" fill="{accent}" opacity=".18" stroke="{accent}" stroke-width=".7"/>'
                b+=f'<path d="M{x} {top} l8 -3 8 3 -8 3 Z" fill="{accent}" stroke="{fg}" stroke-width=".6"/>'

                for floor in range(7,int(h),9):
                    fy=top+floor
                    b+=path(f"M{x} {fy} l8 3 8 -3",accent,stroke_width=".65",opacity=".8")

        seen=set()
        for i,w in enumerate(weeks):
            for d in w["contributionDays"]:
                date=dt.date.fromisoformat(d["date"])
                month=date.strftime("%Y-%m")
                if month not in seen:
                    seen.add(month)
                    x=86+i*13
                    y=293+i*2.3
                    b+=t(x,y,date.strftime("%b"),10,muted)

        b+=f'<rect x="30" y="145" width="840" height="2" fill="{accent}" opacity=".16">{anim("y","145;415;145","8s")}</rect>'

        b+=t(24,444,"Building heights reflect actual daily contributions.",12,muted)
        svg("city",900,464,b)
    b=heading("GITHUB TELEMETRY",stamp)
    vals=[("PUBLIC REPOSITORIES",("≥" if data.get("repos_truncated") else "")+str(len(repos)) if repos is not None else "—"),("CONTRIBUTIONS",str(cal["totalContributions"]) if cal else "—"),("FOLLOWERS",str(metrics["followers"]) if metrics else "—"),("REPOSITORY STARS",("≥" if data.get("repos_truncated") else "")+str(sum(r.get("stargazers_count") or 0 for r in repos)) if repos is not None else "—")]
    if cal:
        days=sorted((d["date"],d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"])
        best=run=0
        for _,n in days:
            run=run+1 if n else 0
            best=max(best,run)
        current=0
        trailing=days[:]
        if trailing and trailing[-1][0]==dt.datetime.now(dt.timezone.utc).date().isoformat() and trailing[-1][1]==0: trailing.pop()
        for _,n in reversed(trailing):
            if not n: break
            current+=1
        vals.extend([("CURRENT STREAK",str(current)+" days"),("LONGEST STREAK",str(best)+" days")])
    else: vals.extend([("CURRENT STREAK","—"),("LONGEST STREAK","—")])
    for i,(label,value) in enumerate(vals): b+=card(24+(i%2)*432,62+(i//2)*87,420,76,label,value)
    b+=t(24,337,"Contributions and streaks: calendar year window. Other values: public snapshot. — unavailable.",11,muted)
    svg("analytics",900,355,b)
    b=heading("DEVELOPER METRICS","LAST YEAR / CONTRIBUTIONS VISIBLE TO THE API")
    entries=[("COMMITS","totalCommitContributions"),("PULL REQUESTS","totalPullRequestContributions"),("ISSUES","totalIssueContributions"),("PR REVIEWS","totalPullRequestReviewContributions")]
    for i,(label,key) in enumerate(entries): b+=card(24+i*216,62,204,80,label,str(metrics[key]) if metrics else "—")
    svg("metrics",900,160,b)

def update_readme(data):
    p=ROOT/"README.md"
    s=p.read_text()
    for marker,rows in [
        ("PROJECTS", [r for r in data["repos"] if r["name"].lower()!=USER and not r.get("fork") and not r.get("archived")][:4] if data.get("repos") is not None else None),
        ("RECENT",data["repos"][:4] if data.get("repos") is not None else None)
    ]:
        start=f"<!-- {marker}:START -->"; end=f"<!-- {marker}:END -->"
        if start not in s or end not in s: raise ValueError("Missing README markers")
        if rows is None:
            content="Public repository data has not been fetched successfully yet."
        elif not rows:
            content="No matching public repositories found."
        else:
            content="\n".join(f'- [`{r["name"]}`](https://github.com/{USER}/{urllib.parse.quote(r["name"],safe="")})' for r in rows)
        a,rest=s.split(start,1); _,z=rest.split(end,1)
        s=a+start+"\n\n"+content+"\n\n"+end+z
    p.write_text(s)

if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--offline",action="store_true",help="Create starter assets without making network requests.")
    parser.add_argument("--fixture",type=Path,help="Test rendering with sample JSON; never publish fixtures.")
    args=parser.parse_args()
    data=json.loads(args.fixture.read_text()) if args.fixture else ({"repos":None,"calendar":None,"metrics":None,"updated":"Awaiting first refresh"} if args.offline else fetch())
    for theme,(bg,panel,edge,accent,fg,muted,grid) in PALETTES.items():
        static()
        visual(data)
    update_readme(data)
