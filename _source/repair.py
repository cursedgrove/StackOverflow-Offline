"""Usage: python3 repair.py   Re-requests questions that the API returned without text or answers."""
import json, os, glob
HERE=os.path.dirname(os.path.abspath(__file__))
exec(open(HERE+"/fetch.py").read().split("tag=sys.argv[1]")[0])
sets={f:json.load(open(f)) for f in glob.glob(HERE+"/data/*.json")}
def broken(q): return "body" not in q or (q["total_answers"]>0 and not q["answers"]) or any("body" not in a for a in q["answers"])
ids=sorted({i for d in sets.values() for i,q in d.items() if broken(q)}); print("to repair:",len(ids))
body={}; ans={}
for k in range(0,len(ids),50):
    part=";".join(ids[k:k+50])
    for q in get(f"questions/{part}",site="stackoverflow",pagesize=100,filter="withbody")["items"]: body[str(q["question_id"])]=q.get("body")
    for page in range(1,26):
        items=get(f"questions/{part}/answers",site="stackoverflow",sort="votes",order="desc",pagesize=100,page=page,filter="withbody")["items"]
        for a in items: ans.setdefault(str(a["question_id"]),{})[a["answer_id"]]=a
        if len(items)<90: break  # has_more is unreliable
for f,d in sets.items():
    for i in [i for i,q in d.items() if broken(q)]:
        if body.get(i): d[i]["body"]=body[i]
        if i in ans: d[i]["answers"]=sorted((a for a in ans[i].values() if "body" in a),key=lambda a:(not a.get("is_accepted"),-a["score"]))[:6]
    json.dump(d,open(f+".tmp","w")); os.replace(f+".tmp",f)
    print(os.path.basename(f),len(d),"still broken:",sum(map(broken,d.values())))
