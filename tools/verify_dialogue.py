"""Render every dialogue string inside the running game and compare the tiles in VRAM with the builder's layout.
verify_dialogue.py rom   (needs states/talk.mss: any mission dialogue window waiting for a button)"""
import sys,os,json,io
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import emu,build,vwf
def cells(lines):
    """list of (cell index, 32 bytes) for one page, same cell walk as asm/vwf.asm"""
    out={}
    for r,l in enumerate(lines):
        rows=[0]*16; x=0
        for c in l:
            g,a=vwf.GLYPHS[c]
            for y in range(16): rows[y]|=(g[y]<<(400-16))>>x
            x+=a
        n=(x-2+15)//16 if l else 0
        for c in range(n):
            w=[(v>>(400-16-16*c))&0xffff for v in rows]
            out[r*18+c]=w
    return out
def main(rom):
    rep={}; build.build("0",rep); src=[]
    for n,b in(("d83",0),("d84",1)):
        for r in json.load(io.open(os.path.join(build.ROOT,"work","source",n+".json"),encoding="utf-8")):
            if r["id"] in rep: src.append((r["id"],0x8000|(r["off"]&0x7fff),b))
    out="work/emulator/shots/verify"
    lua="local LIST={"+",".join("{%d,%d}"%(a,b) for _,a,b in src)+"}\n"+r'''
local W=emu.memType.snesWorkRam; local V=emu.memType.snesVideoRam
local f=nil; local n=0; local st=0; local t=0; local page=0; local go=false
STARTV=function() f=io.open(OUT.."/pages.bin","wb"); go=true end
local function w8(a,v) emu.write(a,v,W) end
local ended=false
local function start() n=n+1; page=0; ended=false; if LIST[n]==nil then f:close(); go=false; emu.stop(0); return end
  w8(0x181b,0);w8(0x181c,0);w8(0x180f,0); w8(0x1818,LIST[n][1]&255); w8(0x1819,LIST[n][1]>>8); w8(0x181f,0x40|LIST[n][2]); st=1; t=0 end
-- hide the end flag from the mission script: turn it into a page wait so the window stays open
emu.addMemoryCallback(function() if go then local fl=emu.read(0x181f,W); if (fl&0x20)~=0 then ended=true; w8(0x181f,(fl&0xdf)|4) end end end, emu.callbackType.exec,0x808f0d,0x808f0d)
emu.addEventCallback(function()
  if not go then return end
  if st==0 then start(); return end
  t=t+1; local fl=emu.read(0x181f,W)
  if st==1 and (fl&4)~=0 then st=2; t=0
  elseif st==2 and t>=3 then
    local s={}; for a=0x8c00,0x99ff do s[#s+1]=string.char(emu.read(a,V)) end
    f:write(string.pack("<HHH",n,page,emu.read(0x181b,W)),table.concat(s))
    w8(0x181d,1); w8(0x181f,fl|0x10); st=3; t=0
  elseif st==3 and (fl&4)==0 then if ended then start() else page=page+1; st=1; t=0 end
  elseif t>400 then f:write(string.pack("<HHH",n,0xFFFF,fl),string.rep("\0",0xE00)); st=0 end
end, emu.eventType.endFrame)
'''
    steps=[("load","talk.mss"),("wait",5),("lua","STARTV()"),("wait",2000000)]
    print("exit",run(steps,out,rom,lua))
    d=open(out+"/pages.bin","rb").read(); rs=6+0xE00; got={}
    for o in range(0,len(d),rs):
        n=d[o]|d[o+1]<<8; p=d[o+2]|d[o+3]<<8; got[(n-1,p)]=(d[o+4]|d[o+5]<<8,d[o+6:o+rs])
    bad=[]; ok=0
    for i,(k,_,_) in enumerate(src):
        for p,l in enumerate(rep[k]):
            g=got.get((i,p))
            if not g: bad.append((k,p,"missing page")); continue
            e=cells(l); v=g[1]; err=0
            for c,w in e.items():
                top=(c>>3)*0x200+(c&7)*0x20
                for y in range(16):
                    b=top+(0x100 if y>7 else 0)+(y&7)*2
                    if v[b]<<8|v[b+16]!=w[y]: err+=1
            if err: bad.append((k,p,"%d rows differ"%err))
            else: ok+=1
        if (i,len(rep[k])) in got: bad.append((k,len(rep[k]),"extra page"))
        if (i,0xFFFF) in got: bad.append((k,-1,"timeout"))
    print("pages ok",ok,"bad",len(bad)); print(bad[:40])
    return bad
def run(steps,out,rom,lua): return emu.run(steps,out,rom=rom,extra=lua,timeout=1500,name="v")
if __name__=="__main__": sys.exit(1 if main(sys.argv[1]) else 0)
