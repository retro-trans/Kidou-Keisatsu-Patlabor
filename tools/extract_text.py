# -*- coding: utf-8 -*-
"""Extract all known encoded text from the original ROM into work/source/*.json (local only, never committed).
Each record: id, bank, off (ROM file offset), addr (SNES address), len (bytes incl. terminator),
jp (decoded source with control tokens), sha1 (fingerprint of the raw bytes), refs (ROM offsets of
16-bit pointers to the string found in script/code areas).
Control tokens: \\n = FC newline, {FD} = page break (wait for button), {FE} = blank cell, {F8} = half blank,
{F7:xx} = attribute/colour change (cutscene engine), {END} = FB terminator."""
import sys,io,json,hashlib,os,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from patlib import *
BLOCKS=[
 # name, start, end (exclusive), engine
 ("d83",0x1B108,0x1F63E,"dialogue"),
 ("d84",0x20072,0x24FB3,"dialogue"),
 ("cAF",0x17C4FD,0x17F45A,"cutscene"),
]
def main():
    rom=load_rom()
    assert hashlib.sha1(rom).hexdigest()==ROM_SHA1,"unexpected ROM"
    os.makedirs(os.path.join(ROOT,"work","source"),exist_ok=True)
    total=0
    for name,a,b,engine in BLOCKS:
        recs=[];pos=a;n=0
        while pos<b:
            s,e=decode(rom,pos,4000)
            raw=rom[pos:e]
            recs.append({"id":"%s_%04d"%(name,n),"off":pos,"addr":"%06X"%off2pc(pos),"len":e-pos,
                         "engine":engine,"jp":s,"sha1":hashlib.sha1(raw).hexdigest()[:12],"refs":[]})
            pos=e;n+=1
        assert pos==b,(name,hex(pos))
        # pointer references: 16-bit LE address, searched in same bank and in code banks 80-82
        bystart={r["off"]&0x7fff|0x8000:r for r in recs}
        bank=a>>15
        # dialogue scripts live in bank $83 ($8000-$B107) and address text in both $83 and $84
        areas=[(0,0x18000),(0x18000,0x1B108)] if engine=="dialogue" else [(0,0x18000),(bank<<15,a)]
        for lo,hi in areas:
            for i in range(lo,hi-1):
                if (lo<=a<hi) and a<=i<b: continue   # skip the text itself
                v=rom[i]|rom[i+1]<<8
                r=bystart.get(v)
                if r is not None: r["refs"].append(i)
        if engine=="dialogue":
            # script B (bank $83) text command: FE ptr16 face flag ; mission table at $83:8587 (22 entries)
            mt=[rom[0x18587+2*i]|rom[0x18588+2*i]<<8 for i in range(22)]
            for r in recs:
                uses=[]
                for ref in r["refs"]:
                    if 0x18000<=ref<0x1B108 and rom[ref-1]==0xFE:
                        a16=(ref&0x7fff)|0x8000
                        m=max([i for i in range(22) if mt[i]<=a16] or [-1])
                        uses.append({"script_off":ref-1,"mission":m,"face":rom[ref+2],"flag":rom[ref+3]})
                r["uses"]=uses
        json.dump(recs,io.open(os.path.join(ROOT,"work","source",name+".json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
        nref=sum(1 for r in recs if r["refs"]); unk=sum(len(re.findall(r'\{[0-9A-F]{2,3}\}',r["jp"])) for r in recs)
        print("%s: %d strings, %d bytes, %d with pointer refs, %d undecoded tokens"%(name,len(recs),b-a,nref,unk))
        total+=len(recs)
    print("total",total)
main()
