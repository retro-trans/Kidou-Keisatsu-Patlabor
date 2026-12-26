"""Random play with normal controls: walks to the enemy, picks random menu entries, advances dialogue.
monkey.py rom start_slot frames seed[,seed...] [ex ey]   -> shots/play/monkey_<slot>_<seed>/new.png (each new text window once), end state play_m<seed>.mss"""
import sys,os,glob,hashlib,shutil
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import emu
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
BOT=r'''
local W=emu.memType.snesWorkRam; math.randomseed(SEED)
local fr,hold,btn,shots=0,0,nil,0; BOTON=false
emu.addEventCallback(function()
  if not BOTON then return end
  fr=fr+1
  if fr%45==0 then shots=shots+1; local f=io.open(string.format("%s/m%04d.png",OUT,shots),"wb"); f:write(emu.takeScreenshot()); f:close() end
  if hold>0 then hold=hold-1; return end
  btn={}
  local r=math.random(100)
  if r<=38 then
    local dx=emu.read16(EX,W)-emu.read16(0x7c6,W); local dy=emu.read16(EY,W)-emu.read16(0x7c8,W)
    if math.abs(dx)>math.abs(dy) then btn[dx>0 and "right" or "left"]=true else btn[dy>0 and "down" or "up"]=true end
    hold=24
  elseif r<=APCT then btn.a=true; hold=3
  elseif r<=APCT+RPCT then btn.right=true; hold=3
  elseif r<=APCT+RPCT+3 then btn.left=true; hold=3
  elseif r<=APCT+RPCT+5 then btn.down=true; hold=3
  elseif r<=APCT+RPCT+6 then btn.b=true; hold=3
  else hold=20 end
end, emu.eventType.endFrame)
emu.addEventCallback(function() if BOTON and btn then emu.setInput(btn,0) end end, emu.eventType.inputPolled)
'''
def sheet(out,n):
    seen=set(); keep=[]
    for i in range(1,n//45+1):
        im=Image.open(out+'/m%04d.png'%i).convert("RGB"); w,h=im.size
        c=im.crop((w*50//256,h*165//224,w*205//256,h)); q=c.convert("L").point(lambda v:255 if v>170 else 0); k=hashlib.md5(q.tobytes()).hexdigest()
        if k not in seen and q.getbbox(): seen.add(k); keep.append((i,im))
    keep.append(("end",Image.open(out+'/end.png').convert("RGB")))
    C=7; o=Image.new("RGB",(C*220,((len(keep)+C-1)//C)*192))
    for j,(i,im) in enumerate(keep): o.paste(im.resize((220,192)),(j%C*220,j//C*192))
    o.save(out+'/new.png'); return [i for i,_ in keep]
def job(a):
    rom,slot,n,seed,ex,ey=a; out='work/emulator/shots/play/monkey_%s_%d'%(slot,seed); os.makedirs(out,exist_ok=True)
    pre="local SEED,EX,EY,APCT,RPCT=%d,%s,%s,%s\n"%(seed,ex,ey,"78,3" if seed>=100 else "70,10")   # seeds from 100 up mostly take the first entry
    emu.run([("load","play_%s.mss"%slot),("wait",3),("lua","BOTON=true"),("wait",n),("lua","BOTON=false"),("save","play_m%d.mss"%seed),("wait",2),("shot","end")],out,rom=rom,extra=pre+BOT,timeout=300)
    k=sheet(out,n); return seed,len(k),k
if __name__=="__main__":
    v=sys.argv; ex,ey=(v[5],v[6]) if len(v)>6 else ("0x9f6","0x9f8")
    with ThreadPoolExecutor(4) as p:
        for r in p.map(job,[(v[1],v[2],int(v[3]),int(s),ex,ey) for s in v[4].split(',')]): print(r)
