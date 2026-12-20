"""Usage: python3 fetch.py TAG [PAGES]   Saves the top-voted questions for a tag, with answers, to data/TAG.json"""
import json, gzip, time, urllib.request, urllib.parse, urllib.error, sys, os
API="https://api.stackexchange.com/2.3"; HERE=os.path.dirname(os.path.abspath(__file__))
def get(path, **params):
    url=f"{API}/{path}?"+urllib.parse.urlencode(params)
    for attempt in range(4):
        try:
            req=urllib.request.Request(url, headers={"User-Agent":"offline-reader/1.0","Accept-Encoding":"gzip"})
            with urllib.request.urlopen(req, timeout=120) as r:
                raw=r.read()
                if r.headers.get("Content-Encoding")=="gzip": raw=gzip.decompress(raw)
            d=json.loads(raw); break
        except urllib.error.HTTPError as e:
            b=e.read()
            try: b=gzip.decompress(b)
            except OSError: pass
            if e.code<500: raise SystemExit(f"API refused: {e.code} {b[:300]!r}")
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e: print("retry:",e,flush=True)
        time.sleep(5*(attempt+1))
    else: raise SystemExit("gave up after 4 tries")
    time.sleep(d.get("backoff",0)+0.5)
    return d
tag=sys.argv[1]; pages=min(int(sys.argv[2]) if len(sys.argv)>2 else 25,25)  # 25 pages is the limit without a key
inc=["question.body","question.answers","answer.body"]
flt=get("filters/create",base="default",include=";".join(inc),unsafe="false")["items"][0]["filter"]
f=f"{HERE}/data/{tag}.json"; qs={}
for page in range(1,pages+1):
    d=get("questions",site="stackoverflow",tagged=tag,sort="votes",order="desc",pagesize=100,page=page,filter=flt)
    if not d["items"]: break  # has_more is unreliable, so only an empty page means the end
    for q in d["items"]:
        q["total_answers"]=q.get("answer_count",len(q.get("answers",[])))
        a=sorted(q.get("answers",[]),key=lambda a:(not a.get("is_accepted"),-a["score"]))
        q["answers"]=a[:6]; qs[str(q["question_id"])]=q
    json.dump(qs,open(f+".tmp","w")); os.replace(f+".tmp",f)
    if page in (1,5,10,15,20,25): print(tag,"page",page,"questions",len(qs),"quota",d.get("quota_remaining"),flush=True)
    if d.get("quota_remaining",99)<5: print("stopped: daily limit nearly used"); break
