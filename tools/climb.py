"""Win a fight with normal controls: from a saved position try several random plays, keep the best, repeat. Health is only read ($186D own, $186F enemy).
climb.py rom slot rounds [frames] [ex ey]   -> states play_<slot>_best.mss, new text windows of the kept path in shots/play/climb_<slot>_NN/new.png"""
import sys,os,shutil
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import emu,monkey
from concurrent.futures import ThreadPoolExecutor
P='work/emulator/states/play_%s.mss'; S='work/emulator/shots/play/'
HP="local function w(a) return emu.read16(a,emu.memType.snesWorkRam) end local f=io.open(OUT..'/hp.txt','w'); f:write(w(0x186d)..' '..w(0x186f)); f:close()"
def job(a):
    rom,src,n,seed,ex,ey,tag=a; out=S+'%s_%d'%(tag,seed); os.makedirs(out,exist_ok=True)
    pre="local SEED,EX,EY,APCT,RPCT=%d,%s,%s,%s\n"%(seed,ex,ey,("78,3","72,8")[seed%2])
    emu.run([("load",'play_%s.mss'%src),("wait",3),("lua","BOTON=true"),("wait",n),("lua","BOTON=false"),("lua",HP),("save","play_%s_%d.mss"%(tag,seed)),("wait",2),("shot","end")],out,rom=rom,extra=pre+monkey.BOT,timeout=120)
    return tuple(int(x) for x in open(out+'/hp.txt').read().split())+(seed,)
def main(rom,slot,rounds,n=1500,ex="0x9f6",ey="0x9f8"):
    best=slot+'_best'; tag='t_'+slot; n=int(n)
    if not os.path.exists(P%best): shutil.copy(P%slot,P%best)
    base=len([d for d in os.listdir(S) if d.startswith('climb_%s_'%slot)])
    for r in range(int(rounds)):
        with ThreadPoolExecutor(6) as p: R=list(p.map(job,[(rom,best,n,(base+r)*100+i,ex,ey,tag) for i in range(6)]))
        alive=[x for x in R if x[0]>0] or R
        own,en,seed=max(alive,key=lambda x:x[0]-2*x[1]); print(r,sorted(R),'->',seed,flush=True)
        shutil.copy(P%('%s_%d'%(tag,seed)),P%best); d=S+'climb_%s_%02d'%(slot,base+r); os.makedirs(d,exist_ok=True)
        for f in os.listdir(S+'%s_%d'%(tag,seed)): shutil.copy(S+'%s_%d/%s'%(tag,seed,f),d)
        monkey.sheet(d,n)
        if en==0 or en>2000: print('enemy down'); break
if __name__=="__main__": main(*sys.argv[1:])
