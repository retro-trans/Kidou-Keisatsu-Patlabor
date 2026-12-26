# -*- coding: utf-8 -*-
"""Write per-mission reading scripts (script order, with portrait ids) to work/source/scenes/ for translators.
Local only: contains Japanese source."""
import sys,io,json,os,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from patlib import ROOT
src=os.path.join(ROOT,"work","source")
recs=[]
for n in("d83","d84"): recs+=json.load(io.open(os.path.join(src,n+".json"),encoding="utf-8"))
by=collections.defaultdict(list); used=set()
for r in recs:
    for u in r.get("uses",[]):
        # missions 0-9 read text from bank $83, 10+ from bank $84: drop pointer matches in the other bank
        if u["mission"]>=0 and (u["mission"]>=10)!=(r["id"].startswith("d84")): continue
        by[u["mission"]].append((u["script_off"],u["face"],u["flag"],r)); used.add(r["id"])
os.makedirs(os.path.join(src,"scenes"),exist_ok=True)
for m,rows in sorted(by.items()):
    rows.sort(key=lambda t:t[0])
    with io.open(os.path.join(src,"scenes","m%02d.txt"%(m+1)),"w",encoding="utf-8") as o:
        o.write(u"# mission index %d (case file %d). script_off | face | flag | id | text\n"%(m,m+1))
        seen=set()
        for off,face,flag,r in rows:
            if r["id"] in seen: o.write(u"f%02X %s  (repeat)\n"%(face,r["id"][1:])); continue
            seen.add(r["id"])
            o.write(u"f%02X %s  %s\n"%(face,r["id"][1:],r["jp"].replace(u"{END}",u"")))
with io.open(os.path.join(src,"scenes","unscripted.txt"),"w",encoding="utf-8") as o:
    for r in recs:
        if r["id"] not in used: o.write(u"%s refs=%s  %s\n"%(r["id"],[hex(x) for x in r["refs"]],r["jp"]))
c=json.load(io.open(os.path.join(src,"cAF.json"),encoding="utf-8"))
with io.open(os.path.join(src,"scenes","cutscenes.txt"),"w",encoding="utf-8") as o:
    for r in c: o.write(u"%s  %s\n"%(r["id"],r["jp"]))
print({m+1:len(v) for m,v in sorted(by.items())}, "unscripted",len(recs)-len(used))
