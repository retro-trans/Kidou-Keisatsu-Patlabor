"""Find low-WRAM bytes that nothing touches: plays all 21 cases + menus on the patched ROM and logs every CPU access to $0000-$1FFF
through every bank mirror, except those of the renderer itself (bank $B0). ram_audit.py rom"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import emu
from concurrent.futures import ThreadPoolExecutor
A=r'''
local U={}
local function f(a) U[a&0x1fff]=true end
local own=false
for _,b in ipairs({0x7e,0x00,0x80,0x81,0x82,0x83,0x84,0x85,0x86,0x87,0xae,0xaf}) do
  emu.addMemoryCallback(f, emu.callbackType.write,b*65536+0x0100,b*65536+0x1fff)
  emu.addMemoryCallback(f, emu.callbackType.read,b*65536+0x0100,b*65536+0x1fff) end
local C={}
emu.addMemoryCallback(function() U={} end, emu.callbackType.exec,0x808026,0x808026)   -- forget the boot-time clear
local n=0
emu.addEventCallback(function() n=n+1; if n%500==0 then local o=io.open(OUT.."/used.txt","w"); for a=0,0x1fff do o:write(U[a] and "1" or "0") end; o:close() end end, emu.eventType.endFrame)
'''
def job(rom,c):
    out='work/emulator/shots/audit_%02d'%c
    if c<21: st=[("load","en_a.mss"),("wait",5),("poke","snesWorkRam",0x1f19,[c])]+[("press","a",4,40)]*230
    elif c==21: st=[("wait",300),("press","start",8,120),("press","start",8,120),("press","down",4,30)]+[("press","a",4,60)]*8+[("wait",3600)]
    elif c==22: st=[("load","hq.mss"),("wait",30)]+[("press",b,4,60) for b in "a right a a right a b b right a right a b right a a b a b".split()]*4
    else: st=[("wait",5000)]
    return c,emu.run(st+[("wait",501)],out,rom=rom,extra=A,timeout=2400)
if __name__=="__main__":
    with ThreadPoolExecutor(6) as ex: print(list(ex.map(lambda c:job(sys.argv[1],c),range(24))))
    used=[False]*0x2000
    for c in range(24):
        s=open('work/emulator/shots/audit_%02d/used.txt'%c).read()
        used=[u or x=='1' for u,x in zip(used,s)]
    runs=[]; i=0x100
    while i<0x2000:
        if not used[i]:
            j=i
            while j<0x2000 and not used[j]: j+=1
            if j-i>=3: runs.append((hex(i),hex(j-1),j-i))
            i=j
        else: i+=1
    print(runs)
