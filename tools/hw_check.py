"""Hardware assumptions. Original ROM: does anything (CPU or DMA) read banks $B0-$BF? Patched ROM: is the screen blanked at every hooked upload?
hw_check.py patched.sfc"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import emu
from concurrent.futures import ThreadPoolExecutor
MIR=r'''
local f=io.open(OUT.."/hw.txt","w"); local n=0
for _,t in ipairs({emu.callbackType.read,emu.callbackType.exec}) do emu.addMemoryCallback(function(a) n=n+1; if n<20 then f:write(string.format("B0-BF access %06X\n",a)); f:flush() end end,t,0xb08000,0xbfffff) end
for _,b in ipairs({0x00,0x80,0x81,0x82,0x83,0x84,0xae}) do for ch=0,7 do emu.addMemoryCallback(function(a,v) if v>=0xb0 and v<=0xbf then f:write(string.format("DMA bank %02X\n",v)); f:flush() end end,emu.callbackType.write,b*65536+0x4304+ch*16,b*65536+0x4304+ch*16) end end
'''
BLK=r'''
local f=io.open(OUT.."/hw.txt","w"); local n,bad=0,0
emu.addMemoryCallback(function() n=n+1; local s=emu.getState(); if not s["ppu.forcedBlank"] then bad=bad+1; f:write(string.format("not blanked X=%04X\n",s["cpu.x"])) end; f:write(""); f:flush(); if n%10==0 then f:write(n.." uploads\n") end end, emu.callbackType.exec,0x80856a,0x80856a)
'''
def job(a):
    rom,c,ex,tag=a; out='work/emulator/shots/hw_%s_%02d'%(tag,c)
    st=[("wait",300),("press","start",8,120),("press","start",8,120),("press","a",8,120),("poke","snesWorkRam",0x1f19,[c])]+[("press","a",4,40)]*200
    if c==99: st=[("wait",5000)]
    emu.run(st,out,rom=rom,extra=ex,timeout=1500); return tag,c,open(out+"/hw.txt").read().replace("\n","; ")[-200:]
if __name__=="__main__":
    J=[(None,c,MIR,"orig") for c in (0,3,7,12,17,20,99)]+[(sys.argv[1],c,BLK,"en") for c in (0,5,10,18,99)]
    with ThreadPoolExecutor(4) as ex:
        for r in ex.map(job,J): print(r)
