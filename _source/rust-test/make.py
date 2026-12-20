"""Puts the code from the two Rust lessons into real projects"""
import re,os,html
H=os.path.dirname(os.path.abspath(__file__)); L=os.path.dirname(H)+"/lessons/"
for f,n in (("75-rust-server","guestbook"),("76-rust-login","login")):
    s=open(L+f+".md").read(); d=f"{H}/{n}"; os.makedirs(d+"/src",exist_ok=True); os.makedirs(d+"/static",exist_ok=True)
    for p,x in ((d+"/src/main.rs",re.search(r"```rust\n(.*?)```",s,re.S)[1]),(d+"/static/index.html",re.search(r"```html try\n(.*?)```",s,re.S)[1])):
        if not os.path.exists(p) or open(p).read()!=x: open(p,"w").write(x)
