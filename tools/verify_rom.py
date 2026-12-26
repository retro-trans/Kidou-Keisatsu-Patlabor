"""Re-extract every string from a built ROM by following the redirects the game follows, compare by id with the translation, and list every
changed byte range of the original 12 Mbit. verify_rom.py rom"""
import sys,os,io,json,re
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import build,patlib,vwf
def main(p):
    rom=open(p,'rb').read(); org=patlib.load_rom(); rep={}; ref,_,_=build.build("0",rep); T=build.load_en(); bad=[]; n=0
    allowed=[]
    def text(o):
        e=o
        while rom[e]!=0xfb: e+=2 if rom[e]==0xf7 else 1
        return rom[o:e+1]
    for blk in("d83","d84","cAF"):
        for r in json.load(io.open(os.path.join(build.ROOT,"work","source",blk+".json"),encoding="utf-8")):
            if blk!="cAF":
                if r["jp"]=="{END}":
                    if rom[r["off"]]!=0xfb: bad.append((r["id"],"empty string changed"))
                    continue
                b=rom[r["off"]]; a=rom[r["off"]+1]|rom[r["off"]+2]<<8; want=build.enc_dialogue(T[r["id"]]); w=3
                if b>3 or a>0x7fff: bad.append((r["id"],"bad redirect")); continue
                o=(0x31+b)*0x8000+a
            else:
                a=rom[r["off"]]|rom[r["off"]+1]<<8; want=build.enc_cut(r["id"],T[r["id"]],r["jp"]) if r["id"] in T else build.enc_credit(r["jp"]); w=2
                if a>0x7fff: bad.append((r["id"],"bad redirect")); continue
                o=0x35*0x8000+a
            allowed.append((r["off"],r["off"]+w)); n+=1
            if text(o)!=want: bad.append((r["id"],"text differs"))
            miss={chr(c) for c in want if 0x20<=c<=0x7f and chr(c) not in vwf.GLYPHS}
            if miss: bad.append((r["id"],"no glyph",miss))
    named={"dialogue hook 1":(0xD28,0xD2C),"dialogue hook 2":(0xEDF,0xEE4),"cutscene hook":(0x142C7,0x142CB),"upload hook":(0x56A,0x56F),"map label hook":(0x13969,0x1396E),"sprite pass hook":(0x1345,0x1349),"title map entry":(0xF825,0xF82C),"font: 3 date glyphs":(0x30000,0x37F00),"header checksum":(0x7FDC,0x7FE0)}
    mark=bytearray(len(org))
    for a,b in allowed: mark[a:b]=b"\1"*(b-a)
    cnt={k:0 for k in named}; other=[]
    for i in range(len(org)):
        if rom[i]!=org[i] and not mark[i]:
            for k,(a,b) in named.items():
                if a<=i<b: cnt[k]+=1; break
            else: other.append(i)
    s=(sum(rom[:0x7FDC])+0x1fe+sum(rom[0x7FE0:]))&0xffff
    ck=rom[0x7FDE]|rom[0x7FDF]<<8
    print("size",len(rom),"strings compared",n,"problems",bad[:10]); print("changed bytes outside strings",cnt,"unexpected",other[:10])
    print("checksum %04X stored %04X complement ok %s"%(s,ck,(rom[0x7FDC]|rom[0x7FDD]<<8)^ck==0xffff))
    return not bad and not other and s==ck
if __name__=="__main__": ok=main(sys.argv[1]); print("OK" if ok else "FAILED"); sys.exit(0 if ok else 1)
