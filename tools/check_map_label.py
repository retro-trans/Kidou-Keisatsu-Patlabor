"""Follow the sortie map in each case and save a picture every 6 frames while the base label is on screen and the map moves or zooms.
check_map_label.py <rom> <case index>...   -> work/emulator/shots/lbl_<n>/ and one line per case"""
import sys,os,glob; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import emu
from concurrent.futures import ThreadPoolExecutor as T
EX=r'''
local W=emu.memType.snesWorkRam; local n=0; local fr=0; local seen=0; local log=io.open(OUT.."/log.txt","w"); local last=""; local hold=0
emu.addEventCallback(function() fr=fr+1
 if emu.read(0x1c18,W)~=0x5a or emu.read(0x57d,W)~=0x80 or emu.read16(0x57e,W)~=0 then return end
 local cx,cy,z=emu.read16(0x586,W),emu.read16(0x588,W),emu.read16(0x29b6,W)
 if cx==0 and cy==0 then return end
 local on=0; for i=0,127 do local t=emu.read(i*4+2,emu.memType.snesSpriteRam); local y=emu.read(i*4+1,emu.memType.snesSpriteRam); local a=emu.read(i*4+3,emu.memType.snesSpriteRam); if (t==0x30 or t==0x32) and a==0x21 and y<224 then on=on+1 end end
 local k=string.format("cx=%04X cy=%04X z=%04X label=%d",cx,cy,z,on); if k~=last then log:write(fr.." "..k.."\n"); log:flush(); last=k; hold=12 end
 if hold>0 and n<60 and not(cx==0x1c4 and cy==0x184 and z==0xaa) then hold=hold-1; if fr%6==0 then n=n+1; local f=io.open(string.format("%s/f%03d.png",OUT,n),"wb"); f:write(emu.takeScreenshot()); f:close() end end
end,emu.eventType.endFrame)
'''
def one(c):
    O='work/emulator/shots/lbl_%02d'%c; os.makedirs(O,exist_ok=True)
    for p in glob.glob(O+'/f*.png'): os.remove(p)
    try: r=emu.run([("load","en_a.mss"),("wait",5),("poke","snesWorkRam",0x1f19,[c])]+[("press","a",4,40)]*150,O,rom=ROM,extra=EX,timeout=110)
    except Exception as e: r=type(e).__name__
    L=open(O+'/log.txt').read().split('\n')[:-1]
    return c,r,len(L),L[:1],L[-1:],len(glob.glob(O+'/f*.png')),sorted({l.split('label=')[1] for l in L})
if __name__=="__main__":
    ROM=sys.argv[1]
    with T(5) as x:
        for r in x.map(one,[int(a) for a in sys.argv[2:]]): print(r,flush=True)
