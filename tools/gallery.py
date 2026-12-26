"""Raw screenshot runs for the screen gallery. gallery.py rom job[,job...] ; output in work/emulator/shots/gallery/<job>
Jobs: boot attract hq hangar sound save end caseNN (NN = 0-based case number). Cases other than the first and the ending are reached with a debug jump."""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import emu
from concurrent.futures import ThreadPoolExecutor
n=[0]
def P(b,w=50): return ("press",b,4,w)
def seq(toks,pre='s'):
    out=[];k=0
    for t in toks.split():
        if t[0]=='w': out.append(("wait",int(t[1:])))
        else:
            b,_,w=t.partition('@'); out.append(P(b,int(w or 60)))
        out.append(("shot","%s%03d"%(pre,k))); k+=1
    return out
def job(rom,j):
    out='work/emulator/shots/gallery/'+j; ex=""
    if j=='boot': st=seq(' '.join(['w45']*14)+' start@60 w60 start@120 down@40 a@120 b@60')
    elif j.startswith('attract'):
        k=int(j[7:] or 0); st=[("wait",300+k*3000)]+seq(' '.join(['w75']*40))
    elif j=='hq': st=[("load","hq.mss"),("wait",30)]+seq('w5 right right a right right b left left a right')
    elif j=='hangar': st=[("load","hq.mss"),("wait",30)]+seq('right a@60 w60 w60 w60 a w60 w60 right a w60 w60 a w60 b w60 b w60')
    elif j=='sound': st=[("load","hq.mss"),("wait",30)]+seq('a right a@160 right right a down right a down')
    elif j=='save': st=[("load","hq.mss"),("wait",30)]+seq('right right a a@120')+[("lua","emu.reset()"),("wait",400)]+seq('start@120 start@120 down a@200 a@400 a a','r')
    elif j.startswith('case'):
        st=[("load","en_a.mss"),("wait",5),("poke","snesWorkRam",0x1f19,[int(j[4:])])]
        for i in range(190):
            st+=[("press","a",4,40)]
            if i>=50: st+=[("shot","t%03d"%i)]
        st+=[("save","gal_%s.mss"%j),("wait",2)]
    return j,emu.run(st,out,rom=rom,extra=ex,timeout=580)
if __name__=="__main__":
    with ThreadPoolExecutor(6) as x:
        for r in x.map(lambda j:job(sys.argv[1],j),sys.argv[2].split(',')): print(r,flush=True)
