import json, os, urllib.request
from collections import Counter
from html import escape

USER = "aliaagamall"
SKIP = {"Jupyter Notebook"}  # notebook outputs inflate the percentages
QUERY = """query($u:String!,$c:String){user(login:$u){followers{totalCount}
repositories(first:100,after:$c,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){
totalCount pageInfo{hasNextPage endCursor}
nodes{stargazerCount languages(first:20){edges{size node{name color}}}}}}}"""

stars, sizes, colors, cursor = 0, Counter(), {}, None
while True:
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": QUERY, "variables": {"u": USER, "c": cursor}}).encode(),
        {"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"]})
    user = json.load(urllib.request.urlopen(req))["data"]["user"]
    repos = user["repositories"]
    for r in repos["nodes"]:
        stars += r["stargazerCount"]
        for e in r["languages"]["edges"]:
            name = e["node"]["name"]
            if name not in SKIP:
                sizes[name] += e["size"]
                colors[name] = e["node"]["color"] or "#8B72E0"
    if not repos["pageInfo"]["hasNextPage"]:
        break
    cursor = repos["pageInfo"]["endCursor"]

code = "font-family:Consolas,Menlo,monospace"
serif = "font-family:'Times New Roman',Times,serif"
out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 330">',
       '<rect width="800" height="330" rx="22" fill="#1B1740"/>']

def text(x, y, s, size, fill, font, extra=""):
    out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" style="{font}" {extra}>{escape(str(s))}</text>')

tiles = [("followers", user["followers"]["totalCount"], "#8B72E0"),
         ("stars", stars, "#D9688A"),
         ("repositories", repos["totalCount"], "#3FB58C")]
for i, (label, value, color) in enumerate(tiles):
    x = 30 + i * 253
    out.append(f'<rect x="{x}" y="25" width="234" height="105" rx="16" fill="none" stroke="{color}" stroke-width="2"/>')
    text(x + 117, 82, value, 48, "#FFFFFF", serif, 'text-anchor="middle"')
    text(x + 117, 112, label, 17, color, code, 'text-anchor="middle"')

text(30, 175, "Languages I use", 26, "#FFFFFF", serif)
top = sizes.most_common(6)
total = sum(v for _, v in top) or 1
x = 30
for name, v in top:
    w = 740 * v / total
    out.append(f'<rect x="{x:.1f}" y="195" width="{w:.1f}" height="16" fill="{colors[name]}"/>')
    x += w
for i, (name, v) in enumerate(top):
    cx, cy = 38 + (i % 3) * 253, 250 + (i // 3) * 40
    out.append(f'<circle cx="{cx}" cy="{cy - 6}" r="7" fill="{colors[name]}"/>')
    text(cx + 18, cy, f"{name} {100 * v / total:.1f}%", 17, "#C9C6E8", code)
out.append("</svg>")

os.makedirs("assets", exist_ok=True)
open("assets/stats.svg", "w", encoding="utf-8").write("".join(out))
