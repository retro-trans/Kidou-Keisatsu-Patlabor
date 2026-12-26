"""Step-by-step play with normal controls (no pokes). The game position is kept in states/play_<slot>.mss between calls.
play.py rom slot|new:slot out "tokens" [cols] [width]
Tokens: a b x y l r up down left right start select = tap (4 frames, then 45); a*N = N taps with a shot after each; a@N = one tap then N frames;
a%N = hold N frames; chaseNN[,ex,ey] = walk toward an enemy for NN frames; wNN = wait NN frames; s = shot; =name = also keep a named state; name+name = buttons together."""
import sys,os,re,glob
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import emu
from PIL import Image
def main(rom,slot,out,toks,cols=6,width=256):
    out='work/emulator/shots/play/'+out; os.makedirs(out,exist_ok=True)
    n=[0]; names=[]
    def shot():
        k='s%03d'%n[0]; n[0]+=1; names.append(k); return ("shot",k)
    if slot.startswith('new:'): slot=slot[4:]; st=[("wait",300)]
    else: st=[("load","play_%s.mss"%slot),("wait",3)]
    for t in toks.split():
        if t=='s': st.append(shot())
        elif t[0]=='=': st+=[("save","play_%s.mss"%t[1:]),("wait",2)]
        elif re.fullmatch(r'w\d+',t): st.append(("wait",int(t[1:])))
        elif '*' in t:
            b,c=t.split('*')
            for _ in range(int(c)): st+=[("press",b,4,45),shot()]
        elif t.startswith('chase'):
            q=t[5:].split(','); st.append(("chase",int(q[0]),int(q[1],16) if len(q)>1 else 0x9f6,int(q[2],16) if len(q)>2 else 0x9f8))
        elif '%' in t:
            b,c=t.split('%'); st.append(("press",b,int(c),6))
        elif '@' in t:
            b,c=t.split('@'); st.append(("press",b,4,int(c)))
        else: st.append(("press",t,4,45))
    st+=[shot(),("save","play_%s.mss"%slot),("wait",2)]
    r=emu.run(st,out,rom=rom,timeout=580); w=int(width); h=w*7//8; cols=int(cols)
    o=Image.new("RGB",(cols*w,((len(names)+cols-1)//cols)*h))
    for k,f in enumerate(names): o.paste(Image.open(out+'/'+f+'.png').convert("RGB").resize((w,h)),((k%cols)*w,(k//cols)*h))
    o.save(out+"/grid.png"); print(r,len(names),out+"/grid.png")
main(*sys.argv[1:])
