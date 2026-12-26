"""Draw every cutscene string inside the running game and compare the screenshot with the builder's layout.
verify_cutscenes.py rom [parts]   (needs states/en_a.mss: a prologue cutscene line on screen, saved from this same build;
make_states.py boot makes it). Strings are shared out over [parts] emulators (default 4). Case titles and credits use a doubled font
and are only rendered to work/emulator/shots/vcut for viewing."""
import sys,os,json,io,re,glob
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import emu,build,vwf
from PIL import Image
OUT="work/emulator/shots/vcut"; PARTS=4
def mask(lines):
    S=set()
    for y,l in enumerate(lines):
        x=16 if y else 0             # the engine indents every line after the first
        for c in l:
            g,a=vwf.GLYPHS[c]
            for r in range(16):
                for b in range(16):
                    if g[r]>>(15-b)&1: S.add((x+b,y*18+r))
            x+=a
    return S
def main(rom):
    rep={}; build.build("0",rep)
    rows=json.load(io.open(os.path.join(build.ROOT,"work","source","cAF.json"),encoding="utf-8"))
    for f in glob.glob(OUT+"/*.png"): os.remove(f)
    lua=r'''
local W=emu.memType.snesWorkRam; local n=0; local st=0; local t=0; GO=false
local function nxt() n=n+1; t=0; if LIST[n]==nil then GO=false; emu.stop(0); return end; pending={k="load",name="cutstart.mss"}; st=1 end
-- "cutstart" is taken one frame before a string starts
emu.addMemoryCallback(function() if GO and st==1 and pending==nil then emu.write(0x1fa7,LIST[n][1]&255,W); emu.write(0x1fa8,LIST[n][1]>>8,W); st=2; t=0 end end,emu.callbackType.exec,0x82c2ab,0x82c2ab)
emu.addEventCallback(function() if not GO then return end
  if st==0 then nxt(); return end
  t=t+1
  if st==2 and emu.read(0x1fb6,W)==0 then st=3; t=0
  elseif st==3 and t>=45 then local f=io.open(OUT.."/"..LIST[n][2]..".png","wb"); f:write(emu.takeScreenshot()); f:close(); nxt()
  elseif t>500 then local f=io.open(OUT.."/timeout.txt","a"); f:write(LIST[n][2].." state "..st.."\n"); f:close(); nxt() end
end, emu.eventType.endFrame)
'''
    lua_first=r'''
local armed=true
emu.addMemoryCallback(function() if ARM and armed then armed=false; local f=io.open(STATES.."/cutstart.mss","wb"); f:write(emu.createSavestate()); f:close() end end,emu.callbackType.exec,0x82c2ab,0x82c2ab)
'''
    emu.run([("load","en_a.mss"),("wait",5),("lua","ARM=true"),("press","a",4,200)],OUT,rom=rom,extra=lua_first,name="arm")
    lua=lua.replace("pending={k=","setpending({k=").replace('"cutstart.mss"}','"cutstart.mss"})').replace("pending==nil","t>0")
    base=emu.build_lua
    if os.path.exists(OUT+"/timeout.txt"): os.remove(OUT+"/timeout.txt")
    def part(i):
        lst="local LIST={"+",".join("{%d,'%s'}"%(0x8000|(r["off"]&0x7fff),r["id"]) for r in rows[i::PARTS])+"}\n"
        return emu.run([("wait",10),("lua","GO=true"),("wait",9000000)],OUT,rom=rom,extra="setpending=function(p) pending=p; arm() end\n"+lst+lua,timeout=580,name="v%d"%i)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(PARTS) as ex: print("exit",list(ex.map(part,range(PARTS))))
    if os.path.exists(OUT+"/timeout.txt"): print("timeouts",len(open(OUT+"/timeout.txt").readlines()))
    ok=0; bad=[]
    for r in rows:
        k=r["id"]; p="%s/%s.png"%(OUT,k)
        if k not in rep or re.match(r"cAF_00(0\d|1\d|20)$",k): continue
        if not os.path.exists(p): bad.append((k,"no shot")); continue
        im=Image.open(p).convert("RGB"); px=im.load(); name=re.match(r"\{F7:(..)\}(.*?)\n",build.load_en()[k])
        L=rep[k][0]; L=([vwf.prep(name.group(2))] if name else [])+L
        ink={(x,y) for y in range(im.height) for x in range(im.width) if y>=274 and max(px[x,y])>60}
        if im.height>300: ink={(x,y//2) for x,y in ink}
        e=mask(L)
        if not ink or not e: 
            if e: bad.append((k,"blank")); 
            continue
        # window origin is constant; find it from the first row, then reuse
        best=min(((len(e^{(x-ox,y-oy) for x,y in ink}),ox,oy) for ox in ([main.o[0]] if main.o else range(40,140)) for oy in ([main.o[1]] if main.o else range(135,155))))
        if main.o is None: main.o=best[1:]; print("origin",best)
        if best[0]: bad.append((k,best[0]))
        else: ok+=1
    print("rows ok",ok,"bad",len(bad),bad[:40])
main.o=None
if __name__=="__main__":
    if len(sys.argv)>2: PARTS=int(sys.argv[2])
    main(sys.argv[1])
