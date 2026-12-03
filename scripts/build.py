import json, os, sys, random, datetime, base64, urllib.request
from html import escape as e
USER = os.environ.get("GH_USER", "doctoracid")
BG, RED, DIM, TXT, MUTE = "#0d1117", "#ff2e3e", "#6e1c24", "#f5f5f5", "#8a8a8a"
Q = """query($u:String!){user(login:$u){name avatarUrl followers{totalCount}
 contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}
 repositories(ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false,first:100,orderBy:{field:STARGAZERS,direction:DESC}){
 totalCount nodes{name description stargazerCount pushedAt languages(first:10,orderBy:{field:SIZE,direction:DESC}){totalSize edges{size node{name}}}}}}}"""

def fetch():
    if "--sample" in sys.argv:
        days=[0]*371
        for i,n in zip([2,43,45,51,58,70,75,190,192,198,200,205,210,260,350,352,360],[12,7,4,3,1,1,1,6,5,4,6,1,1,3,4,1,1]): days[i]=n
        def repo(n,desc,ago,pct):
            when=(datetime.datetime.now(datetime.timezone.utc)-datetime.timedelta(days=ago)).isoformat()
            ed=[{"size":pct,"node":{"name":"TypeScript"}},{"size":100-pct,"node":{"name":"CSS"}}] if pct else []
            return {"name":n,"description":desc,"stargazerCount":0,"pushedAt":when,"languages":{"totalSize":100 if pct else 0,"edges":ed}}
        return {"name":"Madushan","avatarUrl":None,"followers":{"totalCount":0},
          "contributionsCollection":{"contributionCalendar":{"totalContributions":61,"weeks":[{"contributionDays":[{"contributionCount":n} for n in days[w*7:w*7+7]]} for w in range(53)]}},
          "repositories":{"totalCount":12,"nodes":[repo("madu","Madushan Portfolio Website",152,98),repo("Lovable",None,370,0),repo("da-premium-main",None,370,95),repo("pathacks-v2",None,370,0)]}}
    req = urllib.request.Request("https://api.github.com/graphql",
        json.dumps({"query":Q,"variables":{"u":USER}}).encode(),
        {"Authorization":"bearer "+os.environ["GITHUB_TOKEN"]})
    res = json.load(urllib.request.urlopen(req))
    if res.get("errors"): sys.exit(res["errors"])
    return res["data"]["user"]

def box(x,y,w,h,stroke=DIM,fill="none"):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="1.5" stroke-dasharray="6 4"/>'

def save(name, h, body):
    open(f"assets/{name}.svg","w").write(
     f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{h}" viewBox="0 0 900 {h}" font-family="Segoe UI,Helvetica,Arial,sans-serif">'
     f'<rect width="900" height="{h}" fill="{BG}"/>{body}{box(1,1,898,h-2,RED)}</svg>')

def t(x,y,s,size=16,fill=TXT,extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" {extra}>{e(str(s))}</text>'

d = fetch()
cal = d["contributionsCollection"]["contributionCalendar"]
repos = d["repositories"]

def avatar():
    try:
        raw = urllib.request.urlopen(d["avatarUrl"]).read() if d["avatarUrl"] else open("assets/avatar.png","rb").read()
    except OSError:
        return ""
    mime = "png" if raw[:4]==b"\x89PNG" else "jpeg"
    return f'<image x="48" y="40" width="112" height="112" href="data:image/{mime};base64,{base64.b64encode(raw).decode()}"/>'

totals = {}
for r in repos["nodes"]:
    for x in r["languages"]["edges"]: totals[x["node"]["name"]] = totals.get(x["node"]["name"],0)+x["size"]
langs = sorted(totals,key=totals.get,reverse=True)[:4]
if "--sample" in sys.argv: langs = ["TypeScript","JavaScript","CSS","HTML"]
save("hero",240, avatar() + box(44,36,120,120,RED)
 + t(192,62,"@"+USER,16,RED,'font-weight="700" letter-spacing="2"') + t(192,112,d["name"] or USER,48,TXT,'font-weight="700"')
 + t(192,144,"Design Engineer",18,MUTE)
 + "".join(box(44+i*136,180,124,34)+t(106+i*136,202,l,14,TXT,'text-anchor="middle" font-weight="700"') for i,l in enumerate(langs)))

# isometric city: one building per day, 53 weeks x 7 days
weeks = cal["weeks"]
top = max([x["contributionCount"] for w in weeks for x in w["contributionDays"]] + [1])
cells = sorted(((i,j,x["contributionCount"]) for i,w in enumerate(weeks) for j,x in enumerate(w["contributionDays"])), key=lambda c:c[0]+c[1])
out = ""
for i,j,n in cells:
    x, y = 152+(i-j)*13, 110+(i+j)*5.6
    h = 3 + (n/top)**0.6*80 if n else 2
    a,b,c = ("#ff5663","#c4101f","#7d0a14") if n else ("#21262d","#1b2028","#161b22")
    out += (f'<path d="M{x} {y-h}l12 5.2v{h}l-12-5.2z" fill="{c}" transform="translate(-12 0)"/>'
            f'<path d="M{x} {y+5.2-h}l12-5.2v{h}l-12 5.2z" fill="{b}"/>'
            f'<path d="M{x-12} {y-h}l12-5.2 12 5.2-12 5.2z" fill="{a}"/>')
days = [x["contributionCount"] for w in weeks for x in w["contributionDays"]]
out += (t(640,50,"CONTRIBUTION CITY",13,RED,'letter-spacing="2" font-weight="700"') + t(640,92,cal["totalContributions"],36,TXT,'font-weight="700"')
 + t(640,116,"contributions in the last year",14,MUTE) + t(640,144,f"{sum(n>0 for n in days)} active days",14,MUTE)
 + t(640,166,f"Busiest day: {max(days+[0])}",14,MUTE))
save("city",480,out)

stats = [(sum(r["stargazerCount"] for r in repos["nodes"]),"Stars"),(cal["totalContributions"],"Contributions"),
 (repos["totalCount"],"Repos"),(d["followers"]["totalCount"],"Followers")]
save("stats",210, t(24,46,"Profile Signal",26,TXT,'font-weight="700"') + t(24,72,"Live GitHub stats",14,RED)
 + "".join(box(24+i*216,92,204,96)+t(44+i*216,122,l,14,MUTE)+t(44+i*216,164,v,34,RED,'font-weight="700"') for i,(v,l) in enumerate(stats)))

def ago(iso):
    n = (datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(iso.replace("Z","+00:00"))).days
    return f"{n//365}y ago" if n>=365 else f"{n//30}mo ago" if n>=30 else f"{n}d ago"

FEATURED = ["madu","Lovable","da-premium-main","pathacks-v2"]
by = {r["name"]:r for r in repos["nodes"]}
picks = [by[n] for n in FEATURED if n in by] or repos["nodes"][:4]
cards = t(24,40,"PROJECTS.LIST   ./projects.sh --all",14,RED,'xml:space="preserve" font-family="monospace"') + t(876,40,f"{len(picks)} projects",14,MUTE,'text-anchor="end"')
for i,r in enumerate(picks):
    x,y = 24+(i%2)*432, 60+(i//2)*160
    L = r["languages"]
    cards += (box(x,y,420,144) + t(x+20,y+34,r["name"][:34],18,TXT,'font-weight="700"')
      + t(x+20,y+62,(r["description"] or "No description provided.")[:48],14,MUTE)
      + t(x+20,y+126,f'★ {r["stargazerCount"]}   updated {ago(r["pushedAt"])}',13,MUTE))
    if L["totalSize"]:
        top_l = L["edges"][0]; pct = round(100*top_l["size"]/L["totalSize"])
        cards += (t(x+20,y+94,f'{top_l["node"]["name"]} {pct}%',13,RED)
          + f'<rect x="{x+170}" y="{y+85}" width="230" height="8" fill="#21262d"/><rect x="{x+170}" y="{y+85}" width="{230*pct/100}" height="8" fill="{RED}"/>')
save("projects",388,cards)

save("social",90, "".join(box(150+i*210,22,180,46,RED)
 + t(240+i*210,51,s,16,TXT,'text-anchor="middle"') for i,s in enumerate(["GitHub @doctoracid","Website","X @blackgiantHQ"])))
