"""Usage: tools/bin/python learn.py [lessons]   With "lessons", only the lessons are rebuilt (seconds instead of minutes). Builds lessons/, course/ and reference/ in the Desktop folder, and learn.json for build.py"""
import os,re,html,json,shutil,glob,posixpath,time
from multiprocessing import get_context
from urllib.parse import quote
from collections import Counter
from markdown_it import MarkdownIt
from common import HERE,OUT,page
E=html.escape; U=html.unescape; MDN="https://developer.mozilla.org"
def slug(t): return re.sub(r"[^\w.$-]","",re.sub(r"\s+","_",t.strip().lower()))
def ids(h):
    seen=Counter()
    def f(m):
        i=slug(U(re.sub(r"<[^>]+>","",m[2]))); seen[i]+=1
        return f'<h{m[1]} id="{E(i if seen[i]==1 else f"{i}_{seen[i]}")}">{m[2]}</h{m[1]}>'
    return re.sub(r"<h([23456])>(.*?)</h\1>",f,h,flags=re.S)
md=MarkdownIt("commonmark",{"html":True}).enable(["table","strikethrough"])
def play_html(c): return f'<div class="play"><textarea spellcheck="false" aria-label="Code editor">\n{E(c)}</textarea><iframe title="Preview"></iframe></div>'
def play_js(c): return f'<div class="play js"><textarea spellcheck="false" aria-label="Code editor">\n{E(c)}</textarea><pre class="out" role="log" aria-label="Output"></pre><iframe title="Runner"></iframe></div>'

# ---------- Lessons ----------
GROUPS=[("site","Build a website","Start here. Make real pages, one part at a time.",range(1,20)),("css","CSS from zero","For complete beginners: make pages look good, with answers to the exercises.",range(81,90)),("js","JavaScript from zero","For complete beginners: one idea per lesson, with answers to the exercises.",range(21,30)),
        ("bugs","Fix bugs","Find out what's wrong, and why.",range(31,40)),("parts","Page parts","Pieces to add to any site.",range(41,60)),("projects","Projects","Bigger things to build, one step at a time.",[*range(61,70),*range(91,100)]),("online","Put it online","Let other people visit your site, and keep it up to date.",range(71,75)),("server","Your own server","The next step after Google Sheets: a server and a database, in Rust.",range(75,80))]
def lessons():
    shutil.rmtree(OUT+"/lessons",ignore_errors=True); os.makedirs(OUT+"/lessons"); index=[]; groups=[]; hub=""; n=0
    for gid,gname,gdesc,numbers in GROUPS:
        items=[]; cards=""
        for f in sorted(glob.glob(HERE+"/lessons/*.md")):
            name=os.path.basename(f)[:-3]
            if int(name[:2]) not in numbers: continue
            s=open(f).read(); title=re.match(r"# (.*)",s)[1]; desc=s.split("\n")[1]; plays=[]
            def keep(m): plays.append((play_js if m[1]=="js" else play_html)(m[2])); return f"\n@@PLAY{len(plays)-1}@@\n"
            h=ids(md.render(re.sub(r"```(html|js) try\n(.*?)```\n",keep,s,flags=re.S)))
            for i,c in enumerate(plays): h=h.replace(f"<p>@@PLAY{i}@@</p>",c)
            assert "@@PLAY" not in h and plays,name
            open(f"{OUT}/lessons/{name}.html","w").write(page(title,h,"../","lessons","lessons",name))
            items.append([name,title]); n+=1; cards+=f'<li><a href="{name}.html"><b>{E(title)}</b><small>{E(desc)}</small></a></li>'
            index.append({"kind":"Lessons","label":"Lesson","title":title,"desc":desc,"href":f"lessons/{name}.html","key":(title+" "+desc+" "+" ".join(re.findall(r"^#+ (.*)",s,flags=re.M))).lower()})
        groups.append({"id":gid,"name":gname,"items":items}); hub+=f'<h2 id="{gid}">{E(gname)}</h2><p>{E(gdesc)}</p><ul class="cards">{cards}</ul>'
    open(OUT+"/nav-lessons.js","w").write("window.TREE="+json.dumps({"groups":groups},ensure_ascii=False))
    open(OUT+"/lessons/index.html","w").write(page("Lessons",f'<h1>Lessons</h1><p>Each lesson has steps to follow and code you can change and run in the page. <b>New to coding?</b> Do <a href="01-create-a-site.html">Create your first site</a>, then <a href="#css">CSS from zero</a> and <a href="#js">JavaScript from zero</a>, then the rest.</p>{hub}',"../","lessons","lessons",""))
    return index,n

# ---------- MDN pages ----------
DOCS=HERE+"/mdn/files/en-us"; SRC={"learn_web_development":"course","web/html":"reference/html","web/css":"reference/css","web/javascript":"reference/javascript","web/api":"reference/browser"}
PAGES={}; CSSI={}; REDIR={}; BCD={}; CSSD={}; L10N={}
def fm(raw):
    a,b=re.match(r"---\n(.*?)\n---\n(.*)",raw,re.S).groups(); d={}; k=None
    for l in a.split("\n"):
        m=re.match(r"([\w-]+):\s*(.*)",l)
        if m: k=m[1]; v=m[2].strip(); d[k]=v if v not in(">-",">","|","") else ""
        elif k and l.strip(): d[k]=(d[k]+(" " if d[k] else "")+l.strip().removeprefix("- ")).strip()
    for k in("title","short-title"):
        if k in d:
            v=d[k]
            if v[:1]=='"': v=v[1:-1].replace('\\"','"').replace("\\\\","\\")
            elif v[:1]=="'": v=v[1:-1].replace("''","'")
            d[k]=v.replace("`","")
    return d,b
def out(doc):
    for s,o in SRC.items():
        if doc==s or doc.startswith(s+"/"): return o+doc[len(s):]
def setup():
    for s in SRC:
        for d,_,fs in os.walk(f"{DOCS}/{s}"):
            if "index.md" in fs: PAGES[os.path.relpath(d,DOCS)]=fm(open(d+"/index.md").read())
    for l in open(DOCS+"/_redirects.txt"):
        if l[0]!="#" and "\t" in l:
            a,b=l.rstrip("\n").split("\t"); REDIR[a.lower()]=b
    for p in PAGES:
        m=re.match(r"web/css/reference/(properties|values|selectors|at-rules)/(.+)$",p)
        if m: CSSI.setdefault((m[1],m[2].split("/")[-1]),p)
    BCD.update(json.load(open(HERE+"/mdn-data/bcd.json"))); L10N.update(json.load(open(HERE+"/mdn-data/l10n.json")))
    for k in("properties","syntaxes","at-rules","selectors"): CSSD[k]=json.load(open(f"{HERE}/mdn-data/{k}.json"))
def link(url,rel):
    """Offline address if we have the page, otherwise the live one"""
    if url.startswith(("#","mailto:")): return url
    m=re.match(r"(?:https://developer\.mozilla\.org)?(/en-US/docs/[^#?]*)(\?[^#]*)?(#.*)?$",url,re.I)
    if not m: return MDN+url if url.startswith("/") else url
    p=m[1].rstrip("/"); frag=m[3] or ""
    for _ in range(3):
        doc=p.lower()[len("/en-us/docs/"):]
        if doc in PAGES: return quote(posixpath.join(os.path.relpath(out(doc),out(rel)),"index.html"),safe="/@")+frag.lower()
        r=REDIR.get(p.lower())
        if not r: break
        p,_,f=r.partition("#"); frag=frag or("#"+f if f else "")
        if not p.lower().startswith("/en-us/docs/"): return p if p.startswith("http") else MDN+p
    return MDN+p+frag
def args(a): return [U(x.strip() if x[0] not in "\"'`" else x[1:-1].replace('\\"','"')) for x in re.findall(r'"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\'|`[^`]*`|[^,\s][^,]*',a or "")]
FENCE=re.compile(r"^( *)(`{3,})([^\n`]*)\n(.*?)^ *\2`* *$\n?",re.S|re.M)
def dedent(code,ind): return re.sub(r"^ {0,%d}"%len(ind),"",code,flags=re.M) if ind else code
def blocks(body): return [(m.start(),m[3].strip(),dedent(m[4],m[1])) for m in FENCE.finditer(body)]
FIX='<script>addEventListener("click",e=>{const a=e.target.closest&&e.target.closest(\'a[href^="#"]\');if(a){e.preventDefault();const t=document.getElementById(a.getAttribute("href").slice(1));t&&t.scrollIntoView()}})</script>'
def doc(h,c,j,extra="",tail=""): return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>body{{background:#fff;color:#000;font-family:sans-serif}}{extra}{c}</style></head><body>{h}<script>{j.replace("</script","<"+chr(92)+"/script")}</script>{tail}</body></html>'
def frame(d,hgt): return f'<iframe class="sample" title="Example" sandbox="allow-scripts allow-forms allow-modals" loading="lazy" style="height:{max(80,min(int(hgt),900))}px" srcdoc="{E(d)}"></iframe>'
norm=lambda x:re.sub(r"\W|_","",x.lower())
def lang(got,*l): return "\n".join(c for k,c in got if re.split(r"[-_]",k)[0] in l)
def sample(id_,body):
    B=blocks(body); got=[(i.split()[0],c) for _,i,c in B if "live-sample___"+id_.lower() in i.lower().split()]
    if not got:
        for m in re.finditer(r"^(#+) (.*)$",body,re.M):
            if norm(U(m[2]))==norm(id_):
                nxt=re.search(r"^#{1,%d} "%len(m[1]),body[m.end():],re.M); end=m.end()+nxt.start() if nxt else len(body)
                got=[(i.split()[0],c) for p,i,c in B if i and m.end()<=p<end]; break
    h,c,j=lang(got,"html"),lang(got,"css"),lang(got,"js","javascript")
    return doc(h,c,j)+FIX if h or c or j else None
def interactive(body):
    B=blocks(body); got=[(i.split()[0],c) for _,i,c in B if "interactive-example" in i.split()]; ch=[c.strip() for _,i,c in B if "interactive-example-choice" in i.split()]
    h,c,j=lang(got,"html"),lang(got,"css"),lang(got,"js","javascript")
    if ch:
        css='.choices{float:left;width:44%;margin-right:2%}.choices button{display:block;width:100%;text-align:left;font:13px/1.4 monospace;white-space:pre-wrap;padding:8px;margin:0 0 6px;border:2px solid #ccc;border-radius:6px;background:#f5f5f5;color:#000;cursor:pointer}.choices button[aria-pressed=true]{border-color:#0a58ca;background:#e3edfb}.result{overflow:auto}.hidden{display:none}'
        js='{const e=document.getElementById("example-element")||document.querySelector(".result"),b=[...document.querySelectorAll(".choices button")],o=e.getAttribute("style")||"";const pick=x=>{e.setAttribute("style",o+";"+x.textContent);for(const y of b)y.setAttribute("aria-pressed",y===x)};for(const x of b)x.onclick=()=>pick(x);pick(b[0])}'
        btn="".join(f'<button type="button">{E(x)}</button>' for x in ch); tall=sum(30+18*(x.count("\n")+1) for x in ch)
        return "<p><b>Try it:</b> click a choice to see what it does.</p>"+frame(doc(f'<div class="choices">{btn}</div><div class="result">{h}</div>',c,j,css,f"<script>{js}</script>"),max(300,tall+40))
    if j and not h: return play_js(j)
    if h or c: return frame(doc(h,c,j)+FIX,320)
    return ""
def a_(url,text,rel,code=True): t=E(text); return f'<a href="{E(link(url,rel))}">{"<code>"+t+"</code>" if code else t}</a>'
def cssref(name,text,frag,rel):
    n=name.strip(); b=n.strip("<>").split()[0].rstrip("()") if n.strip("<>") else n; k=b.lower()
    if k.startswith("::"): tries=[("selectors","_doublecolon_"+k[2:])]
    elif k.startswith(":"): tries=[("selectors","_colon_"+k[1:]+("_function" if "()" in n else "")),("selectors","_colon_"+k[1:])]
    elif k.startswith("@"): tries=[("at-rules",k)]
    else: tries=[("values",k),("properties",k)] if n[0]=="<" or "(" in n else [("properties",k),("values",k),("at-rules",k)]
    for t in tries+[(a,k.split("/")[-1]) for a in("properties","values","at-rules","selectors")]:
        if t in CSSI: return a_("/en-US/docs/"+CSSI[t]+frag,text or n,rel)
    return a_("/en-US/docs/Web/CSS/"+b+frag,text or n,rel)
def jsref(name,text,frag,rel):
    p=name.replace("()","").replace(" ","_"); opts=[p,p.replace(".prototype.","/").replace(".prototype",""),p.replace(".prototype","").replace(".","/")]
    for o in opts:
        for pre in("web/javascript/reference/global_objects/","web/javascript/reference/"):
            if (pre+o).lower() in PAGES: return a_("/en-US/docs/"+pre+o+frag,text or name,rel)
    return a_("/en-US/docs/Web/JavaScript/Reference/Global_Objects/"+opts[-1]+frag,text or name,rel)
def compat(keys):
    rows=[]; cols=[("chrome","Chrome"),("edge","Edge"),("firefox","Firefox"),("safari","Safari"),("chrome_android","Chrome on Android"),("safari_ios","Safari on iPhone")]
    def cell(s):
        L=s if isinstance(s,list) else [s]; L=[x for x in L if x]
        if not L: return "<td>Unknown</td>"
        best=next((x for x in L if x.get("version_added") and not x.get("flags") and not x.get("prefix") and not x.get("alternative_name") and not x.get("version_removed")),None)
        if best:
            v=best["version_added"]; t="Not released yet" if v=="preview" else "Yes" if v is True else "Since "+str(v).replace("≤","")+(" or older" if "≤" in str(v) else "")
            return f'<td class="yes">✔ {t}{" (partly)" if best.get("partial_implementation") else ""}</td>'
        x=L[0]
        if x.get("version_added") and x.get("version_removed"): return f'<td class="no">✘ Removed in {E(str(x["version_removed"]))}</td>'
        if x.get("prefix"): return f'<td>Only as <code>{E(x["prefix"])}…</code></td>'
        if x.get("flags"): return '<td class="no">✘ Off by default</td>'
        return '<td class="no">✘ No</td>'
    for k in keys:
        n=BCD
        for p in k.split("."): n=n.get(p,{}) if isinstance(n,dict) else {}
        for name,x in [(k.split(".")[-1],n)]+[(a,b) for a,b in n.items() if a!="__compat"]:
            c=x.get("__compat") if isinstance(x,dict) else None
            if c:
                d=c.get("description"); rows.append(f'<tr><th>{d if d else "<code>"+E(name)+"</code>"}</th>'+"".join(cell(c["support"].get(b)) for b,_ in cols)+"</tr>")
    if not rows: return "<p>No data for this feature.</p>"
    return "<p>The numbers are browser versions. Anything from the last few years should have a ✔ if the number looks small.</p><table><tr><th></th>"+"".join(f"<th>{n}</th>" for _,n in cols)+"</tr>"+"".join(rows)+"</table>"
def specs(keys):
    u=[]
    for k in keys:
        n=BCD
        for p in k.split("."): n=n.get(p,{}) if isinstance(n,dict) else {}
        s=n.get("__compat",{}).get("spec_url",[]); u+=s if isinstance(s,list) else [s]
    return "<ul>"+"".join(f'<li><a href="{E(x)}">{E(x.split("//")[1])}</a></li>' for x in dict.fromkeys(u))+"</ul>" if u else "<p>Not part of a current standard.</p>"
def syntax(rel):
    b=rel.split("/")[-1]; name=re.sub(r"^_doublecolon_","::",re.sub(r"^_colon_",":",b)).replace("_function","")
    if "/at-rules/" in rel:
        parts=rel.split("/at-rules/")[1].split("/"); at=CSSD["at-rules"].get(parts[0],{}); s=at.get("descriptors",{}).get(parts[1],{}).get("syntax") if len(parts)>1 else at.get("syntax"); name=parts[-1]
    else: s=(CSSD["properties"].get(name) or CSSD["selectors"].get(name) or CSSD["selectors"].get(name+"()") or CSSD["syntaxes"].get(name) or CSSD["syntaxes"].get(name+"()") or {}).get("syntax")
    if not s: return f'<p>See the <a href="{MDN}/en-US/docs/{PAGES[rel][0]["slug"]}#formal_syntax">formal syntax on MDN</a>.</p>'
    lines=[(f"{name} =" if not name.startswith(("@",":")) else "")+("\n  " if not name.startswith(("@",":")) else "")+s]; todo=re.findall(r"<([\w()-]+)",s); seen={name}
    while todo and len(lines)<12:
        t=todo.pop(0)
        if t in seen: continue
        seen.add(t); x=CSSD["syntaxes"].get(t,{}).get("syntax")
        if x: lines.append(f"<{t}> =\n  {x}"); todo+=re.findall(r"<([\w()-]+)",x)
    return "<pre>"+E("\n\n".join(lines))+"</pre>"
def info(rel):
    d=CSSD["properties"].get(rel.split("/")[-1])
    if not d: return f'<p>See the <a href="{MDN}/en-US/docs/{PAGES[rel][0]["slug"]}#formal_definition">formal definition on MDN</a>.</p>'
    def t(v):
        if isinstance(v,list): return "as each of these: "+", ".join(cssref(x,"","",rel) for x in v)
        if isinstance(v,bool): return "yes" if v else "no"
        x=L10N.get(v,{}).get("en-US") if isinstance(L10N.get(v),dict) else None
        if x: return re.sub(r"\{\{\s*(\w+)\((.*?)\)\s*\}\}",lambda m:macro(m,rel,"",[]),x)
        return f"<code>{E(str(v))}</code>"
    rows=[("Starting value","initial"),("Applies to","appliesto"),("Passed down to children (inherited)","inherited"),("Percentages","percentages"),("Computed value","computed"),("Animation type","animationType")]
    return "<table>"+"".join(f"<tr><th>{n}</th><td>{t(d[k])}</td></tr>" for n,k in rows if k in d)+"</table>"
REFS={"svgelement":("Web/SVG/Reference/Element/","<%s>"),"svgattr":("Web/SVG/Reference/Attribute/","%s"),"mathmlelement":("Web/MathML/Reference/Element/","<%s>"),"httpheader":("Web/HTTP/Reference/Headers/","%s"),"httpstatus":("Web/HTTP/Reference/Status/","%s"),"httpmethod":("Web/HTTP/Reference/Methods/","%s"),"csp":("Web/HTTP/Reference/Headers/Content-Security-Policy/","%s")}
def macro(m,rel,body,store):
    n=m[1].lower(); a=args(m[2]); g=lambda i:a[i] if len(a)>i else ""
    def block(h): store.append(h); return f"\n\n@@S{len(store)-1}@@\n\n"
    frag=lambda i:("#"+g(i).lstrip("#")) if g(i) else ""
    if n=="cssxref" and a: return cssref(a[0],g(1),frag(2),rel)
    if n in("jsxref","jsref") and a: return jsref(a[0],g(1),frag(2),rel)
    if n=="domxref" and a: return a_("/en-US/docs/Web/API/"+a[0].replace("()","").replace(" ","_").replace(".","/")+frag(2),g(1) or a[0],rel)
    if n=="htmlelement" and a: return a_("/en-US/docs/Web/HTML/Reference/Elements/"+("Heading_Elements" if re.fullmatch(r"h[1-6]",a[0]) else a[0])+frag(2),g(1) or f"<{a[0]}>",rel)
    if n in REFS and a: return a_("/en-US/docs/"+REFS[n][0]+a[0],g(1) or REFS[n][1]%a[0],rel)
    if n=="glossary" and a: return a_("/en-US/docs/Glossary/"+a[0].replace(" ","_"),g(1) or a[0],rel,False)
    if n=="rfc" and a: return f'<a href="https://datatracker.ietf.org/doc/html/rfc{E(a[0])}">RFC {E(a[0])}</a>'
    if n=="interactiveexample": return block(interactive(body))
    if n in("embedlivesample","livesamplelink") and a:
        d=sample(a[0],body)
        if d is None: STAT["example missing"]+=1; return "(This live example is only on the MDN website.)"
        STAT["examples"]+=1; h=re.sub(r"\D.*","",g(2)); return block(frame(d,int(h or 230)+30))
    if n=="embedyoutube" and a: return f'<a href="https://www.youtube.com/watch?v={E(a[0])}">Watch the video (needs internet)</a>'
    if n=="embedghlivesample" and a: return f'<a href="https://mdn.github.io/{E(a[0])}">Open the live example (needs internet)</a>'
    if n in("subpageswithsummaries","listsubpages"):
        return "\n\n"+"\n".join(f"- [{E(PAGES[p][0]['title'])}](/en-US/docs/{PAGES[p][0]['slug']})" for p in sorted(PAGES) if os.path.dirname(p)==rel)+"\n\n"
    if n in("previousmenunext","nextmenu","previousmenu","previousnext","previous","next"): return ""      # the page has its own previous/next links
    keys=PAGES[rel][0].get("browser-compat","").split() if rel else []
    if n=="compat": return block(compat(keys))
    if n=="specifications": return block(specs(keys))
    if n=="csssyntax": return block(syntax(rel))
    if n=="csssyntaxraw": return block("<pre>"+E(g(0))+"</pre>")
    if n=="cssinfo": return block(info(rel))
    if n=="js_property_attributes": return block("<p class=\"meta\">Can be changed: %s · Appears in loops: %s · Can be reconfigured: %s</p>"%tuple("yes" if x=="1" else "no" for x in (a+["0"]*3)[:3]))
    if n=="optional_inline": return "<em>(optional)</em>"
    if n=="deprecated_inline": return "<em>(outdated)</em>"
    if n=="experimental_inline": return "<em>(experimental)</em>"
    if n=="non-standard_inline": return "<em>(not standard)</em>"
    if n in("apiref","defaultapisidebar","webextapiref","inheritancediagram"): return ""      # menus and pictures made by the MDN site
    if n=="securecontext_inline": return "<em>(https only)</em>"
    if n=="securecontext_header": return block('<p class="meta"><b>Needs a secure page:</b> works on <code>https://</code> sites and on <code>localhost</code>.</p>')
    if n=="availableinworkers":
        w=g(0).lower(); kind=("every kind of web worker except service workers" if "except_service" in w else "dedicated web workers and service workers" if "except_shared" in w else "dedicated web workers" if "dedicated" in w else "service workers" if "service" in w else "shared web workers" if "shared" in w else "web workers")
        return block(f'<p class="meta">{"Also works" if not w or w.startswith("window") else "Only works"} in {kind}.</p>')
    if n in("listgroups","apilistalpha"):
        return "\n\n"+"\n".join(f"- [{E(PAGES[p][0]['title'])}](/en-US/docs/{PAGES[p][0]['slug']})" for p in sorted(PAGES) if os.path.dirname(p)==rel and p.endswith("_api")==(n=="listgroups"))+"\n\n"
    if n=="readonlyinline": return "<em>(read-only)</em>"
    if n=="seecompattable": return block('<p class="warn"><b>Experimental:</b> check the browser support table before you use this.</p>')
    if n=="deprecated_header": return block('<p class="warn"><b>Outdated:</b> don\'t use this in new code. It may stop working.</p>')
    if n=="non-standard_header": return block('<p class="warn"><b>Not standard:</b> this doesn\'t work in every browser.</p>')
    STAT["unknown "+n]+=1; return ""
MAC=re.compile(r"(?<!\\)\{\{\s*([A-Za-z_][\w-]*)\s*(?:\(((?:\"(?:[^\"\\]|\\.)*\"|'(?:[^'\\]|\\.)*'|[^\"'])*?)\))?\s*\}\}",re.S)
STAT=Counter()
def render(rel):
    STAT.clear(); meta,body=PAGES[rel]; title=meta["title"]; store=[]; o=[]; pos=0
    sub=lambda t:MAC.sub(lambda x:macro(x,rel,body,store),t)
    for m in FENCE.finditer(body):
        o.append(sub(body[pos:m.start()])); pos=m.end(); w=m[3].split()
        if not {"hidden","interactive-example","interactive-example-choice"}&set(w): o.append(m[0].replace("\\{{","{{"))
    o.append(sub(body[pos:])); s="".join(o).replace("\\{{","{{")
    s=re.sub(r"^([ \t]*(?:> )*)> \[!(\w+)\]",lambda x:f"{x[1]}> **{x[2].capitalize()}:**",s,flags=re.M)
    h=md.render(s); h=re.sub(r"<li>(\s*<p>)?\s*: +",lambda x:'<li class="def">'+(x[1] or ""),h); h=ids(h)
    h=re.sub(r"(?:<p>)?@@S(\d+)@@(?:</p>)?",lambda x:store[int(x[1])],h)
    h=re.sub(r'(<a\s[^>]*?href=")([^"]+)(")',lambda x:x[1]+(x[2] if not x[2].startswith(("/","https://developer.mozilla.org")) else E(link(U(x[2]),rel)))+x[3],h)
    h=re.sub(r'(<img\s[^>]*?src=")(?![a-z]+:|/)([^"]*/)([^"/]+")',lambda x:x[1]+x[2].lower()+x[3],h)   # our folder names are lowercase
    h=re.sub(r'(<img\s[^>]*?src=")(/[^"]+)(")',lambda x:x[1]+MDN+x[2]+x[3],h)
    p=out(rel); sec="course" if p.startswith("course") else "reference"; base="course" if sec=="course" else "/".join(p.split("/")[:2]); d=f"{OUT}/{p}"; os.makedirs(d,exist_ok=True)
    src=f"{MDN}/en-US/docs/{meta['slug']}"
    foot=f'<hr><p class="meta">“{E(title)}” by <a href="{src}/contributors.txt">MDN contributors</a>, from <a href="{src}">MDN Web Docs</a>, licensed <a href="https://creativecommons.org/licenses/by-sa/2.5/">CC BY-SA 2.5</a>. Reformatted for offline use.</p>'
    open(d+"/index.html","w").write(page(title,f"<h1>{E(title)}</h1>{h}{foot}","../"*(p.count("/")+1),sec,base.split("/")[-1],p[len(base)+1:]))
    for f in os.listdir(f"{DOCS}/{rel}"):
        q=f"{DOCS}/{rel}/{f}"
        if os.path.isfile(q) and f!="index.md": shutil.copy(q,d)
    left=re.findall(r"(?<![\\{])\{\{\s*[A-Za-z]\w*(?:\(|\}\})",re.sub(r"<(pre|code|textarea)[ >].*?</\1>|srcdoc=\"[^\"]*\"","",h,flags=re.S))
    if left: STAT["leftover "+rel]+=len(left)
    return dict(STAT)
def order(rel,ch):
    """Children in the order their parent page mentions them, then by name"""
    b=PAGES[rel][1].lower(); f=lambda c:b.find("/"+c+")"); g=lambda c:b.find("/"+c+"#")
    return sorted(ch,key=lambda c:((f(c) if f(c)>=0 else 10**9),short(c).lower())) if rel.startswith("learn") else sorted(ch,key=lambda c:re.sub(r"^[^a-z]+","",short(c).lower()) or short(c))
def short(p):
    m=PAGES[p][0]; return m.get("short-title") or re.sub(r"^CSS (?=.)|^JavaScript (?=.)","",m["title"]) if not p.startswith("learn") else m["title"]
def trees():
    kids={}
    for p in PAGES:
        q=os.path.dirname(p)
        while q and q not in PAGES: q=os.path.dirname(q)
        kids.setdefault(q,[]).append(p)
    for s,o in SRC.items():
        rows=[]
        def walk(p): rows.append([p[len(s)+1:],short(p)]); [walk(c) for c in order(p,kids.get(p,[]))]
        walk(s); name=o.split("/")[-1]; rows[0][1]={"course":"Course","html":"HTML","css":"CSS","javascript":"JavaScript","browser":"Browser features"}[name]
        open(f"{OUT}/nav-{name}.js","w").write("window.TREE="+json.dumps({"base":o+"/","pages":rows},ensure_ascii=False,separators=(",",":")))
def hub():
    sec=lambda t,d,L:f'<h2 id="{slug(t)}">{t}</h2><p>{d}</p><ul class="cards">'+"".join(f'<li><a href="{E(x[0])}/index.html"><b>{E(x[1])}</b><small>{E(x[2])}</small></a></li>' for x in L)+"</ul>"
    H=sec("HTML","The tags that make up a page.",[("html/reference/elements","Elements (tags)","Every tag, like <div>, <a> and <button>"),("html/reference/attributes","Attributes","Settings for tags, like href and disabled"),("html/reference/global_attributes","Global attributes","Settings that work on every tag, like class and id"),("html","All of HTML","Guides and how-tos")])
    H+=sec("CSS","How the page looks.",[("css/reference/properties","Properties","Every style, like color, flex and margin"),("css/reference/selectors","Selectors","Choosing what to style, like :hover"),("css/reference/values","Values and functions","Like calc(), px and colors"),("css/reference/at-rules","At-rules","Like @media and @keyframes"),("css/guides","Guides","Flexbox, grid, animations and more, explained"),("css","All of CSS","Everything in one place")])
    H+=sec("JavaScript","How the page behaves.",[("javascript/guide","Guide","The whole language, chapter by chapter"),("javascript/reference/global_objects/array","Arrays","Every list tool, like map and filter"),("javascript/reference/global_objects/string","Strings","Every text tool"),("javascript/reference/global_objects","All built-in objects","Math, Date, JSON, Promise and more"),("javascript/reference/statements","Statements","if, for, function, const and more"),("javascript/reference/operators","Operators","+, ===, ?., ... and more"),("javascript/reference/errors","Error messages","What each error means and how to fix it"),("javascript","All of JavaScript","Everything in one place")])
    H+=sec("Browser features","What JavaScript can ask the browser to do (Web APIs).",[("browser/document","document","Find, create and change things on the page"),("browser/element","Element","Everything one tag on the page can do"),("browser/window","window","Timers, scrolling, size and more"),("browser/fetch_api","fetch","Load data from the internet"),("browser/web_storage_api","localStorage","Save data in the browser"),("browser/event","Events","Clicks, typing and other things that happen"),("browser/canvas_api","Canvas","Draw pictures and games"),("browser","All browser features","Everything in one place")])
    for x in re.findall(r'href="([^"]+)"',H): assert os.path.exists(f"{OUT}/reference/{x}"),x
    open(OUT+"/reference/index.html","w").write(page("Reference",f'<h1>Reference</h1><p>Look up exactly how something works. The fastest way is the search box at the top: type <code>flex</code>, <code>map</code> or <code>button</code>.</p>{H}<p class="meta">From <a href="{MDN}">MDN Web Docs</a> by MDN contributors, licensed CC BY-SA 2.5.</p>',"../","reference"))
if __name__=="__main__":
    import sys
    t0=time.time(); index,n=lessons()
    if "lessons" in sys.argv:
        index+=[x for x in json.load(open(HERE+"/learn.json")) if x["kind"]!="Lessons"]; json.dump(index,open(HERE+"/learn.json","w")); print("lessons",n); sys.exit()
    setup()
    for o in("course","reference"): shutil.rmtree(f"{OUT}/{o}",ignore_errors=True)
    total=Counter()
    with get_context("fork").Pool(2) as pool:
        for s in pool.imap_unordered(render,sorted(PAGES),chunksize=20): total.update(s)
    trees(); hub()
    KIND={"html":"HTML reference","css":"CSS reference","javascript":"JavaScript reference","browser":"Browser reference"}
    for p,(m,_) in sorted(PAGES.items()):
        o=out(p)
        if p in SRC and p=="learn_web_development": continue
        ref=o.startswith("reference"); last=p.split("/")[-1]; nm=re.sub(r"^_(double)?colon_",lambda x:"::" if x[1] else ":",last)
        index.append({"kind":"Reference" if ref else "Course","label":KIND[o.split("/")[1]] if ref else "Course","title":m["title"],"desc":"","href":quote(o,safe="/@")+"/index.html","key":(m["title"]+" "+" ".join(o.split("/")[1:]).replace("_"," ")).lower(),"short":nm if ref else "","weight":3 if re.search(r"/reference/(properties|elements|global_objects|statements)/[^/]+$",o) else 1 if "/browser/" in o and not re.search(r"/browser/([a-z_-]+_api|(window|document|element|htmlelement|storage|console|event|eventtarget|node|response)(/[^/]+)?)$",o) else 2 if "/reference/" in o or "/browser/" in o else 1})
    json.dump(index,open(HERE+"/learn.json","w"))
    print("lessons",n,"MDN pages",len(PAGES),dict(total),f"{time.time()-t0:.0f}s")
