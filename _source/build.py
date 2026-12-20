"""Usage: python3 build.py   Turns data/*.json into offline pages in ~/Desktop/StackOverflow-Offline"""
import json, html, os, re, datetime, shutil, glob
from common import HERE, OUT, page
NAMES={"html":"HTML","css":"CSS","javascript":"JavaScript"}
os.makedirs(OUT,exist_ok=True)
for f in glob.glob(HERE+"/assets/*"): shutil.copy(f,OUT)
esc=lambda s: html.escape(html.unescape(s))
who=lambda o: esc((o.get("owner") or {}).get("display_name","unknown"))
date=lambda t: datetime.date.fromtimestamp(t).isoformat()
data={t:json.load(open(f"{HERE}/data/{t}.json")) for t in NAMES if os.path.exists(f"{HERE}/data/{t}.json")}
# Questions downloaded by topic also join the language lists they belong to
extra=json.load(open(HERE+"/data/extra.json")) if os.path.exists(HERE+"/data/extra.json") else {}
for i,q in extra.items():
    for t in data:
        if t in q["tags"]: data[t].setdefault(i,q)
allq=dict(extra)
for d in data.values(): allq.update(d)
os.makedirs(OUT+"/q",exist_ok=True)
def local(body):  # links to questions we saved open offline
    body=re.sub(r'(<(?:a|img)\s[^>]*?(?:href|src)=")/(?!/)',r'\1https://stackoverflow.com/',body)
    return re.sub(r'href="https?://(?:www\.)?stackoverflow\.com/(?:questions|q)/(\d+)(?:/[^"]*)?"',lambda m: f'href="{m[1]}.html"' if m[1] in allq else m[0],body)
# Topic pages. The API matches parts of words ("form" in "information"), so check for whole words.
TOPICS=json.load(open(HERE+"/topics.json")); WORDS=dict(re.findall(r'"([^"]+)":\[([^\]]*)\]',open(HERE+"/topics.py").read().split("T={")[1].split("}\n")[0]))
def listing(title,intro,place,ids,href,root):
    rows=[]
    for i in ids:
        q=allq[i]; txt=html.unescape(re.sub(r"<[^>]+>"," ",q["body"])); errs=" ".join(re.findall(r"[A-Za-z]*Error:?[^\n]{0,120}",txt)[:4])
        KEYS[i]=" ".join((html.unescape(q["title"])+" "+" ".join(q["tags"])+" "+errs).lower().split())
        rows.append(f'<li data-t="{html.escape(KEYS[i])}"><a href="{root}q/{i}.html">{esc(q["title"])}</a> <span class="meta">({q["score"]} votes{", ✔" if any(a.get("is_accepted") for a in q["answers"]) else ""})</span></li>')
    open(f"{OUT}/{href}","w").write(page(title+" questions",f'<h1>{esc(title)} questions</h1><p>{intro} ✔ = has an accepted answer.</p><input id="s" type="search" aria-label="Search" placeholder="Search {esc(place)}, or paste an error…"><p class="meta" id="n" role="status"></p><ol id="l">{"".join(rows)}</ol>',root,"questions"))
    return f'<li><a href="{href}"><b>{esc(title)}</b><small>{len(ids):,} questions</small></a></li>'
KEYS={}; where={}; votes=lambda ids: sorted(ids,key=lambda i:-allq[i]["score"])
os.makedirs(OUT+"/topics",exist_ok=True); topiccards=[]; cards=[]
for name in TOPICS:
    pat=re.compile(r"\b(?:"+"|".join(re.escape(w) for w in re.findall(r'"([^"]+)"',WORDS[name]))+r")(?:s|es)?\b",re.I)
    hit=votes(i for i,q in allq.items() if pat.search(html.unescape(q["title"])) and (name!="Data" or "javascript" in q["tags"]))
    f="topics/"+re.sub(r"[^a-z]+","-",name.lower()).strip("-")+".html"; topiccards.append(listing(name,"Questions and answers from Stack Overflow about this topic, most popular first.","this topic",hit,f,"../"))
    for i in hit: where.setdefault(i,[]).append((f,name))
for t,d in data.items():
    cards.append(listing(NAMES[t],"Popular questions and answers from Stack Overflow.",NAMES[t]+" questions",votes(d),f"{t}.html",""))
    for i in d: where.setdefault(i,[]).append((f"{t}.html",NAMES[t]))
for i,q in allq.items():
    t=esc(q["title"]); more=" · ".join(f'<a href="../{f}">{esc(n)}</a>' for f,n in where.get(i,[]))
    p=[f'<p class="meta"><a href="../questions.html">Questions</a> › {more}</p>',f"<h1>{t}</h1>",
      f'<p class="meta"><b>{q["score"]} votes</b> · asked {date(q["creation_date"])} by {who(q)} · '+"".join(f'<span class="tag">{esc(x)}</span>' for x in q["tags"])+f' · <a href="{q["link"]}">original on Stack Overflow</a></p>',local(q["body"])]
    for a in q["answers"]:
        ok=a.get("is_accepted")
        p.append(f'<div class="ans{" acc" if ok else ""}"><p class="meta"><b>{a["score"]} votes</b>{" · ✔ accepted answer" if ok else ""} · by {who(a)} · {date(a["creation_date"])} · <a href="https://stackoverflow.com/a/{a["answer_id"]}">original</a></p>{local(a["body"])}</div>')
    if q["total_answers"]>len(q["answers"]): p.append(f'<p class="meta">Showing {len(q["answers"])} of {q["total_answers"]} answers.</p>')
    p.append('<hr><p class="meta">From Stack Overflow, by the authors named above, licensed CC BY-SA.</p>')
    open(f"{OUT}/q/{i}.html","w").write(page(html.unescape(q["title"]),"\n".join(p),"../","questions"))
# Search data: [words to match, title, address, votes, labels, kind, short name]
learn=json.load(open(HERE+"/learn.json"))
found=[[x["key"],x["title"],x["href"],x.get("weight",0),[x["label"]],x["kind"],x.get("short","")] for x in learn]
for i,q in allq.items():
    L=[NAMES[t] for t,d in data.items() if i in d]; found.append([KEYS.get(i) or html.unescape(q["title"]).lower(),html.unescape(q["title"]),f"q/{i}.html",q["score"],L,"Questions"])
rust="../Learn-Rust/4-StackOverflow-Errors/index.html"
if os.path.exists(os.path.join(OUT,rust)):
    rows=re.findall(r'<li data-t="([^"]*)"><a href="q/(\d+)\.html">(.*?)</a> <span class="meta">\((-?\d+) votes',open(os.path.join(OUT,rust)).read())
    found+=[[" ".join(html.unescape(k).split()),html.unescape(t),os.path.dirname(rust)+f"/q/{i}.html",int(v),["Rust"],"Questions"] for k,i,t,v in rows if i not in allq]
    cards.append(f'<li><a href="{rust}"><b>Rust</b><small>{len(rows):,} questions, in your Learn-Rust folder</small></a></li>')
open(OUT+"/search.js","w").write("const Q="+json.dumps(found,ensure_ascii=False,separators=(",",":"))+";")
credit='<p class="meta">Questions and answers are from Stack Overflow, licensed CC BY-SA. The course and reference are by MDN contributors, licensed CC BY-SA 2.5. Each page credits its source. Downloaded 2026-12-20.</p>'
open(OUT+"/questions.html","w").write(page("Questions and answers",f'<h1>Questions and answers</h1><p>From Stack Overflow. Pick what you\'re working on, or use the search box at the top.</p><h2>By topic</h2><ul class="cards">{"".join(topiccards)}</ul><h2>By language</h2><ul class="cards">{"".join(cards)}</ul>{credit}',"","questions"))
n=lambda k:sum(x["kind"]==k for x in learn); card=lambda h,t,d:f'<li><a href="{h}"><b>{t}</b><small>{d}</small></a></li>'
pick=lambda p:"".join(card(x["href"],esc(x["title"]),esc(x["desc"])) for x in learn if x["kind"]=="Lessons" and x["href"].split("/")[1][:2] in p)
open(OUT+"/index.html","w").write(page("Learn to build websites",f'''<h1>Learn to build websites</h1><div id="home-search"><input type="search" aria-label="Search everything" placeholder="What do you want to build, look up or fix?" autofocus><div class="out" hidden></div></div>
<h2>Where to go</h2><ul class="cards">{card("lessons/index.html","Lessons",f"{n('Lessons')} short lessons. Build something step by step.")}{card("reference/index.html","Reference",f"{n('Reference'):,} pages. Look up any HTML, CSS or JavaScript.")}{card("course/index.html","Course",f"{n('Course')} chapters. The full MDN course, in order.")}{card("questions.html","Questions",f"{len(allq):,} answered questions, and more for Rust.")}</ul>
<h2>New to coding? Start here</h2><ol class="cards">{pick({"01","81","21","65"})}</ol><h2>Something broken?</h2><ul class="cards">{pick({"31"})}{card("reference/javascript/reference/errors/index.html","Error messages","What each JavaScript error means, and how to fix it.")}</ul>
<p class="meta">Tip: press <kbd>/</kbd> on any page to search.</p>{credit}''',"","home"))
print({t:len(d) for t,d in data.items()},"question pages",len(allq),"search entries",len(found))
