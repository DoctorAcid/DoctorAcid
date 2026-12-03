import json, os, sys, random, datetime, urllib.request
from html import escape as e
USER = os.environ.get("GH_USER", "doctoracid")
BG, RED, DIM, TXT, MUTE = "#0a0a0a", "#ff2e3e", "#4a0d13", "#f5f5f5", "#8a8a8a"
Q = """query($u:String!){user(login:$u){name followers{totalCount}
 contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}
 repositories(ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false,first:100,orderBy:{field:STARGAZERS,direction:DESC}){
 totalCount nodes{name description stargazerCount primaryLanguage{name}}}}}"""

def fetch():
    if "--sample" in sys.argv:
        r = random.Random(7)
        return {"name":"Madushan","followers":{"totalCount":0},
          "contributionsCollection":{"contributionCalendar":{"totalContributions":0,"weeks":[{"contributionDays":[{"contributionCount":r.choice([0,0,1,2,3,5,9])} for _ in range(7)]} for _ in range(53)]}},
          "repositories":{"totalCount":0,"nodes":[]}}
    req = urllib.request.Request("https://api.github.com/graphql",
        json.dumps({"query":Q,"variables":{"u":USER}}).encode(),
        {"Authorization":"bearer "+os.environ["GITHUB_TOKEN"]})
    res = json.load(urllib.request.urlopen(req))
    if res.get("errors"): sys.exit(res["errors"])
    return res["data"]["user"]

def save(name, h, body):
    open(f"assets/{name}.svg","w").write(
     f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{h}" viewBox="0 0 900 {h}" font-family="Segoe UI,Helvetica,Arial,sans-serif">'
     f'<rect width="900" height="{h}" rx="14" fill="{BG}"/>{body}</svg>')

def t(x,y,s,size=16,fill=TXT,extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" {extra}>{e(str(s))}</text>'

d = fetch()
cal = d["contributionsCollection"]["contributionCalendar"]
repos = d["repositories"]

save("hero",240, f'<defs><radialGradient id="g" cx="85%" cy="20%" r="70%"><stop offset="0" stop-color="{RED}" stop-opacity=".45"/><stop offset="1" stop-color="{RED}" stop-opacity="0"/></radialGradient></defs>'
 f'<rect width="900" height="240" rx="14" fill="url(#g)"/><rect x="48" y="62" width="56" height="5" fill="{RED}"/>'
 + t(48,128,d["name"] or USER,52,TXT,'font-weight="700"') + t(48,166,"UI/UX Designer & Frontend Developer",20,RED)
 + t(48,198,"Next.js · React · TypeScript · Tailwind CSS · GSAP · Figma",15,MUTE))

# isometric city: one building per day, 53 weeks x 7 days
weeks = cal["weeks"]
top = max([x["contributionCount"] for w in weeks for x in w["contributionDays"]] + [1])
cells = sorted(((i,j,x["contributionCount"]) for i,w in enumerate(weeks) for j,x in enumerate(w["contributionDays"])), key=lambda c:c[0]+c[1])
out = ""
for i,j,n in cells:
    x, y = 152+(i-j)*13, 110+(i+j)*5.6
    h = 3 + (n/top)**0.6*80 if n else 2
    a,b,c = ("#ff5663","#c4101f","#7d0a14") if n else ("#222","#161616","#101010")
    out += (f'<path d="M{x} {y-h}l12 5.2v{h}l-12-5.2z" fill="{c}" transform="translate(-12 0)"/>'
            f'<path d="M{x} {y+5.2-h}l12-5.2v{h}l-12 5.2z" fill="{b}"/>'
            f'<path d="M{x-12} {y-h}l12-5.2 12 5.2-12 5.2z" fill="{a}"/>')
save("city",480,out)

stats = [(cal["totalContributions"],"Contributions (1 yr)"),(repos["totalCount"],"Public repos"),
 (sum(r["stargazerCount"] for r in repos["nodes"]),"Stars"),(d["followers"]["totalCount"],"Followers")]
save("stats",140,"".join(f'<rect x="{24+i*216}" y="20" width="204" height="100" rx="10" fill="#121212" stroke="{DIM}"/>'
 + t(44+i*216,70,v,34,RED,'font-weight="700"') + t(44+i*216,100,l,14,MUTE) for i,(v,l) in enumerate(stats)))

cards = ""
for i,r in enumerate(repos["nodes"][:4]):
    x,y = 24+(i%2)*432, 20+(i//2)*128
    desc = r["description"] or "No description yet"
    if len(desc)>52: desc = desc[:51]+"…"
    lang = (r["primaryLanguage"] or {}).get("name","")
    cards += (f'<rect x="{x}" y="{y}" width="420" height="116" rx="10" fill="#121212" stroke="{DIM}"/>'
      + t(x+20,y+34,r["name"][:38],18,RED,'font-weight="700"') + t(x+20,y+64,desc,14) + t(x+20,y+96,f'★ {r["stargazerCount"]}   {lang}',13,MUTE))
save("projects",280, cards or t(450,145,"Projects appear after the first run",18,MUTE,'text-anchor="middle"'))

save("social",90, "".join(f'<rect x="{150+i*210}" y="22" width="180" height="46" rx="23" fill="none" stroke="{RED}"/>'
 + t(240+i*210,51,s,16,TXT,'text-anchor="middle"') for i,s in enumerate(["GitHub","blackgiantstudio","@blackgiantHQ"])))
