"""Usage: python3 topics.py   Downloads questions by topic into data/extra.json and topics.json"""
import json, os
HERE=os.path.dirname(os.path.abspath(__file__))
exec(open(HERE+"/fetch.py").read().split("tag=sys.argv[1]")[0])
T={"Page layout":["layout","header","footer","flexbox","grid"],"Navbars and menus":["navbar","navigation","menu","dropdown"],
"Side panels":["sidebar","side panel","off-canvas","toggle"],"Data":["fetch","json","localstorage","table","api","array of objects"],
"Animation":["animation","animate","transition","keyframes","scroll"],"Forms and buttons":["form","button","input","validation"],
"Popups and modals":["modal","popup","dialog","tooltip"],"Images and galleries":["image","carousel","background-image"],
"Phones and screen sizes":["responsive","media query","mobile"],"Colors, fonts and dark mode":["dark mode","font","css variables","color"]}
flt=get("filters/create",base="default",include="question.body;question.answers;answer.body",unsafe="false")["items"][0]["filter"]
extra={}; topics={}
for name,words in T.items():
    ids={}
    for w in words:
        for tag in (("javascript",) if name=="Data" else ("css","javascript")):
            d=get("search/advanced",site="stackoverflow",tagged=tag,title=w,sort="votes",order="desc",pagesize=100,page=1,filter=flt)
            for q in d["items"]:
                i=str(q["question_id"]); ids[i]=q["score"]
                q["total_answers"]=q.get("answer_count",0)
                q["answers"]=sorted(q.get("answers",[]),key=lambda a:(not a.get("is_accepted"),-a["score"]))[:6]; extra[i]=q
    topics[name]=sorted(ids,key=lambda i:-ids[i])
    json.dump(extra,open(HERE+"/data/extra.json","w")); json.dump(topics,open(HERE+"/topics.json","w"))
    print(name,len(ids),"quota",d.get("quota_remaining"),flush=True)
