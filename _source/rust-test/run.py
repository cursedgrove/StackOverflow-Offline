"""Runs the two Rust lessons' servers for real and uses their pages in Chrome"""
import subprocess,os,sys,time,json,tempfile,shutil,urllib.request,urllib.error,re
H=os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.dirname(H)); src=open("check.py").read()
exec(src[:src.index("import sys\n")]+src[src.index("import threading"):src.index("LOCAL=")]); B="http://localhost:3000"
import socket
with socket.socket() as s: assert s.connect_ex(("127.0.0.1",3000)),"port 3000 is in use"
def req(m,u,d=None,h={}):
    r=urllib.request.Request(B+u,method=m,data=None if d is None else json.dumps(d).encode(),headers={**({"Content-Type":"application/json"} if d is not None else {}),**h})
    try: x=urllib.request.urlopen(r); return x.status,x.read().decode(),x.headers
    except urllib.error.HTTPError as e: return e.code,e.read().decode(),e.headers
class Server:
    def __init__(s,n,d): s.n,s.d=n,d
    def __enter__(s):
        s.p=subprocess.Popen([f"{H}/target/debug/{s.n}"],cwd=s.d,stdout=subprocess.PIPE,text=True); assert "3000" in s.p.stdout.readline(); return s
    def __exit__(s,*a): s.p.terminate(); s.p.wait()
def browser(c,js):
    ctx=c.call("Target.createBrowserContext")["browserContextId"]; t=c.call("Target.createTarget",url=B,browserContextId=ctx)["targetId"]; s=c.call("Target.attachToTarget",targetId=t,flatten=True)["sessionId"]
    js='(async()=>{while(document.readyState!="complete")await new Promise(r=>setTimeout(r,20));const q=x=>document.querySelector(x),un=async f=>{for(let i=0;i<400&&!f();i++)await new Promise(r=>setTimeout(r,20))};'+js+'})()'
    for _ in range(50):
        r=c.call("Runtime.evaluate",s,expression="location.href")["result"].get("value","")
        if r.startswith(B): break
        time.sleep(.1)
    r=c.call("Runtime.evaluate",s,expression=js,awaitPromise=True,returnByValue=True); return r["result"].get("value",r),s
c=Chrome()
try:
    d=tempfile.mkdtemp(); shutil.copytree(H+"/guestbook/static",d+"/static")
    with Server("guestbook",d):
        assert req("GET","/api/messages")[1]=="[]"
        assert req("POST","/api/messages",{"name":" ","text":"x"})[0]==400 and req("POST","/api/messages",{"name":"a","text":"x"*501})[0]==400 and req("POST","/api/messages",{"name":"a"})[0]==422
        assert req("POST","/api/messages",{"name":"Bo'); DROP TABLE messages;--","text":"hi"})[0]==201
        assert req("GET","/../Cargo.toml")[0]>=400 and req("GET","/site.db")[0]==404
        r,_=browser(c,'await un(()=>q("article"));q("[name=name]").value="Al";q("[name=text]").value="<b>hey";q("#form button").click();await un(()=>document.querySelectorAll("article").length==2);return [...document.querySelectorAll("article")].map(x=>x.textContent).join("|")'); assert r=="Al<b>hey|Bo'); DROP TABLE messages;--hi",r
    with Server("guestbook",d): assert len(json.loads(req("GET","/api/messages")[1]))==2
    print("guest book PASS"); shutil.rmtree(d)
    d=tempfile.mkdtemp(); shutil.copytree(H+"/login/static",d+"/static")
    with Server("login",d):
        assert req("GET","/api/me")[0]==401 and req("PUT","/api/me",{"note":"x"})[0]==401 and req("GET","/api/me",h={"Cookie":"session="})[0]==401
        assert req("POST","/api/signup",{"username":"sam","password":"short"})[0]==400 and req("POST","/api/signup",{"username":"a b","password":"long enough 1"})[0]==400
        r,s=browser(c,'''const f=q("#enter"),S=()=>q("#status").textContent,go=async(b,u,p)=>{f.username.value=u;f.password.value=p;f.querySelector(`[value=${b}]`).click();await un(()=>S()!="One moment…")};await go("signup","Sam","correct horse");if(q("#private").hidden)return S();q("#note").value="my <note>";q("#private button").click();await un(()=>S()=="Saved!");return q("#who").textContent+S()+document.cookie'''); assert r=="samSaved!",r
        c.call("Page.reload",s); time.sleep(.5)
        r=c.call("Runtime.evaluate",s,expression='(async()=>{for(let i=0;i<300&&(!window.document.querySelector("#private")||document.querySelector("#private").hidden);i++)await new Promise(r=>setTimeout(r,20));const n=document.querySelector("#note").value;document.querySelector("#logout").click();for(let i=0;i<300&&document.querySelector("#enter").hidden;i++)await new Promise(r=>setTimeout(r,20));return n+(await fetch("/api/me")).status})()',awaitPromise=True)["result"].get("value"); assert r=="my <note>401",r
        st,_,h=req("POST","/api/login",{"username":"SAM","password":"correct horse"}); ck=h["Set-Cookie"]; assert st==200 and all(x in ck for x in("HttpOnly","Secure","SameSite=Strict","Path=/")),ck
        tok=ck.split(";")[0]; assert json.loads(req("GET","/api/me",h={"Cookie":tok})[1])=={"username":"sam","note":"my <note>"}
        assert req("POST","/api/signup",{"username":"sam","password":"something else"})[1]=="That username is taken."
        assert [req("POST","/api/login",{"username":"sam","password":"wrong wrong"})[0] for _ in range(6)]==[401]*5+[429] and req("POST","/api/login",{"username":"nobody","password":"wrong wrong"})[0]==401
        raw=open(d+"/accounts.db","rb").read(); assert b"correct horse" not in raw and b"$argon2id$" in raw
        assert req("POST","/api/logout",h={"Cookie":tok})[0]==200 and req("GET","/api/me",h={"Cookie":tok})[0]==401
    print("login server PASS"); shutil.rmtree(d)
finally: c.close()
