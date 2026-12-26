"""Play the opening of every case (A pressed about once a second), keep a few screenshots, and record any foreign write to the renderer's
three RAM bytes. tour_all.py rom [first last]"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import emu
from concurrent.futures import ThreadPoolExecutor
W=r'''
local wf=io.open(OUT.."/ram.txt","w"); local seen={}
for _,b in ipairs({0x7e,0x00,0x80,0x81,0x82,0x83,0x84,0x85,0x86,0xae,0xaf,0xb0}) do
 emu.addMemoryCallback(function(a,v) local s=emu.getState(); local k=string.format("%02X:%04X",s["cpu.k"],s["cpu.pc"]); if s["cpu.k"]~=0xb0 and not seen[k] then seen[k]=true; wf:write(string.format("%s writes %06X=%02X\n",k,a,v)); wf:flush() end end, emu.callbackType.write,b*65536+0x1c15,b*65536+0x1c17) end
'''
def one(rom,c):
    out='work/emulator/shots/all_%02d'%c; st=[("load","en_a.mss"),("wait",5),("poke","snesWorkRam",0x1f19,[c])]
    for i in range(170):
        st+=[("press","a",4,40)]
        if i>=52 and i%7==0: st+=[("shot","t%03d"%i)]
    r=emu.run(st,out,rom=rom,extra=W,timeout=580); return c,r,open(out+"/ram.txt").read()
if __name__=="__main__":
    a,b=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (0,20)
    with ThreadPoolExecutor(4) as ex:
        for x in ex.map(lambda c:one(sys.argv[1],c),range(a,b+1)): print(x)
