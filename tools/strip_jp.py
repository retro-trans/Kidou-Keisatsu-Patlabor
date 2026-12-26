"""Write the committable English copies: work/translation/en/<block>.en.json with id, English, and the fingerprint of the source row (no Japanese
script). Fails if a Japanese character is left in a dialogue row. strip_jp.py"""
import os,io,json,re,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import build
T=build.load_en(); D=os.path.join(build.ROOT,"work","translation","en")
for b in("d83","d84","cAF"):
    rows=[]
    for r in json.load(io.open(os.path.join(build.ROOT,"work","source",b+".json"),encoding="utf-8")):
        if r["jp"]=="{END}": rows.append(dict(id=r["id"],sha1=r["sha1"],en="",note="empty in source"))
        elif r["id"] in T: rows.append(dict(id=r["id"],sha1=r["sha1"],en=T[r["id"]]))
        else: rows.append(dict(id=r["id"],sha1=r["sha1"],en=None,note="already English in source (staff roll)"))
    s=json.dumps(rows,ensure_ascii=False,indent=0); assert not re.search(r"[\u3000-\u9fff\uff00-\uffef]",s),b
    io.open(os.path.join(D,b+".en.json"),"w",encoding="utf-8",newline="\n").write(s+"\n"); print(b,len(rows))
