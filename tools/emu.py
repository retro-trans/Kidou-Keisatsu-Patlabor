# -*- coding: utf-8 -*-
"""Headless Mesen 2 driver (test-runner mode, no window, no sound).
A scenario is a list of steps executed in order, one emulated frame at a time:
  ("wait", n)                      run n frames
  ("press", "a", hold, after)      hold button(s) (e.g. "a", "start", "down+b") for `hold` frames, then wait `after`
  ("shot", "name")                 save <out>/<name>.png
  ("dump", "name", memtype, start, length)   save raw memory to <out>/<name>.bin (memtype: snesWorkRam, snesVideoRam, snesMemory, snesCgRam, snesSpriteRam, snesSaveRam, snesPrgRom)
  ("save", "file.mss") / ("load", "file.mss")  savestate to/from work/emulator/states
  ("poke", memtype, addr, [bytes])  write memory
  ("chase", n, ex, ey)             up to n frames: hold the d-pad toward the unit whose x,y words are at WRAM ex,ey (player: $07C6/$07C8)
  ("lua", "code")                  run Lua code once
Only the project's own Mesen (work/emulator/mesen/Mesen.exe) is ever started; each run is a fresh process that exits by itself."""
import os,subprocess,sys,json
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
MESEN=os.path.join(ROOT,"work","emulator","mesen","Mesen.exe")
STATES=os.path.join(ROOT,"work","emulator","states")
ROM=os.path.join(ROOT,"Kidou Keisatsu Patlabor (Japan).sfc")
def lq(s): return '"'+s.replace("\\","/").replace('"','\\"')+'"'
def build_lua(steps,out,extra=""):
    L=[]
    L.append("local OUT=%s\nlocal STATES=%s"%(lq(out),lq(STATES)))
    L.append("local steps={")
    for s in steps:
        k=s[0]
        if k=="wait": L.append(' {k="wait",n=%d},'%s[1])
        elif k=="press":
            hold=s[2] if len(s)>2 else 4; after=s[3] if len(s)>3 else 20
            btn="{"+",".join('%s=true'%b for b in s[1].split("+"))+"}"
            L.append(' {k="press",b=%s,n=%d},'%(btn,hold)); L.append(' {k="wait",n=%d},'%after)
        elif k=="shot": L.append(' {k="shot",name=%s},'%lq(s[1]))
        elif k=="dump": L.append(' {k="dump",name=%s,mt=emu.memType.%s,a=%d,n=%d},'%(lq(s[1]),s[2],s[3],s[4]))
        elif k=="save": L.append(' {k="save",name=%s},'%lq(s[1]))
        elif k=="load": L.append(' {k="load",name=%s},'%lq(s[1]))
        elif k=="poke": L.append(' {k="poke",mt=emu.memType.%s,a=%d,v={%s}},'%(s[1],s[2],",".join(str(x) for x in s[3])))
        elif k=="chase": L.append(' {k="chase",n=%d,x=%d,y=%d},'%(s[1],s[2],s[3]))
        elif k=="lua": L.append(' {k="lua",f=function() %s end},'%s[1])
        else: raise ValueError(k)
    L.append("}")
    L.append(r'''
local i=1; local left=0; local held=nil; local pending=nil
local function wfile(p,data) local f=io.open(p,"wb"); f:write(data); f:close() end
local function rfile(p) local f=io.open(p,"rb"); local d=f:read("*a"); f:close(); return d end
local arm
local function advance()
  if pending then return end   -- wait until a requested savestate has been served
  while true do
    local s=steps[i]
    if s==nil then emu.stop(0); return end
    if s.k=="wait" then if left==0 then left=s.n end; left=left-1; held=nil; if left==0 then i=i+1 end; return
    elseif s.k=="press" then if left==0 then left=s.n end; left=left-1; held=s.b; if left==0 then i=i+1 end; return
    elseif s.k=="chase" then
      if left==0 then left=s.n end; left=left-1
      local W=emu.memType.snesWorkRam
      local dx=emu.read16(s.x,W)-emu.read16(0x7c6,W); local dy=emu.read16(s.y,W)-emu.read16(0x7c8,W)
      held={}
      if math.abs(dx)>math.abs(dy) then if dx>0 then held.right=true else held.left=true end else if dy>0 then held.down=true else held.up=true end end
      if left==0 then i=i+1 end; return
    elseif s.k=="shot" then wfile(OUT.."/"..s.name..".png",emu.takeScreenshot()); i=i+1
    elseif s.k=="dump" then
      local t={}; for a=s.a,s.a+s.n-1 do t[#t+1]=string.char(emu.read(a,s.mt)) end
      wfile(OUT.."/"..s.name..".bin",table.concat(t)); i=i+1
    elseif s.k=="poke" then for j,v in ipairs(s.v) do emu.write(s.a+j-1,v,s.mt) end; i=i+1
    elseif s.k=="lua" then s.f(); i=i+1
    elseif s.k=="save" or s.k=="load" then pending=s; i=i+1; arm(); return
    end
  end
end
emu.addEventCallback(function() advance() end, emu.eventType.endFrame)
emu.addEventCallback(function() if held then emu.setInput(held,0) end end, emu.eventType.inputPolled)
local refs={}
local function serve()
  if pending then
    local s=pending; pending=nil
    for _,r in ipairs(refs) do emu.removeMemoryCallback(r[1],emu.callbackType.exec,r[2],r[3]) end
    refs={}
    if s.k=="save" then wfile(STATES.."/"..s.name,emu.createSavestate()) else emu.loadSavestate(rfile(STATES.."/"..s.name)) end
  end
end
arm=function()   -- savestates are only allowed inside an exec callback; any bank will do
  for _,r in ipairs({{0x000000,0x3fffff},{0x800000,0xbfffff},{0x7e0000,0x7fffff}}) do refs[#refs+1]={emu.addMemoryCallback(serve,emu.callbackType.exec,r[1],r[2]),r[1],r[2]} end
end
''')
    L.append(extra)
    return "\n".join(L)
def run(steps,out,rom=None,extra="",timeout=600,name="scenario"):
    out=os.path.abspath(out); rom=os.path.abspath(rom) if rom else ROM
    os.makedirs(out,exist_ok=True); os.makedirs(STATES,exist_ok=True)
    lua=os.path.join(out,name+".lua")
    open(lua,"w").write(build_lua(steps,out,extra))
    log=open(os.path.join(out,name+".log"),"w")
    r=subprocess.run([MESEN,"--testrunner","--timeout=%d"%timeout,rom,lua],stdout=log,stderr=subprocess.STDOUT,timeout=timeout,cwd=os.path.dirname(MESEN))
    return r.returncode
if __name__=="__main__":
    # usage: emu.py out_dir scenario.json [rom]
    steps=[tuple(s) for s in json.load(open(sys.argv[2]))]
    print(run(steps,sys.argv[1],sys.argv[3] if len(sys.argv)>3 else None))
