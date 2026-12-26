"""Several branches from saved positions, each with many shots: gal_tokens.py rom name=state:tokens ...  (tokens as play.py plus fN,M = M shots every N frames)"""
import sys,os,re,glob
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import emu
from PIL import Image,ImageDraw
from concurrent.futures import ThreadPoolExecutor
def one(rom,a):
    name,rest=a.split('=',1); state,toks=rest.split(':',1); out='work/emulator/shots/gallery/'+name; st=[("load",state+".mss"),("wait",3)]; k=0
    def s():
        nonlocal k; k+=1; return ("shot","s%03d"%(k-1))
    for t in toks.split():
        if t=='s': st.append(s())
        elif t[0]=='=': st+=[("save",t[1:]+".mss"),("wait",2)]
        elif re.fullmatch(r'w\d+',t): st.append(("wait",int(t[1:])))
        elif re.fullmatch(r'f\d+,\d+',t):
            g,m=t[1:].split(',')
            for _ in range(int(m)): st+=[("wait",int(g)),s()]
        elif t.startswith('chase'):
            q=t[5:].split(','); st.append(("chase",int(q[0]),int(q[1],16) if len(q)>1 else 0x9f6,int(q[2],16) if len(q)>2 else 0x9f8))
        elif '%' in t: b,c=t.split('%'); st.append(("press",b,int(c),6))
        elif '@' in t: b,c=t.split('@'); st.append(("press",b,4,int(c)))
        else: st.append(("press",t,4,45))
    r=emu.run(st,out,rom=rom,timeout=300); return name,r,k
def sheet(names,png,w=128,cols=12):
    h=w*7//8; rows=[]
    for n in names:
        fs=sorted(glob.glob('work/emulator/shots/gallery/%s/[st]*.png'%n)); rows+=[(n,fs[i:i+cols]) for i in range(0,len(fs),cols)]
    o=Image.new('RGB',(cols*w,len(rows)*(h+12)),(60,0,0)); d=ImageDraw.Draw(o)
    for y,(n,fs) in enumerate(rows):
        for x,f in enumerate(fs): o.paste(Image.open(f).convert('RGB').resize((w,h)),(x*w,y*(h+12))); d.text((x*w+2,y*(h+12)+h),(n+' ' if x==0 else '')+os.path.basename(f)[:-4],fill='white')
    o.save(png); print(png,o.size)
if __name__=="__main__":
    A=sys.argv[2:]
    with ThreadPoolExecutor(5) as x: print(list(x.map(lambda a:one(sys.argv[1],a),A)))
    sheet([a.split('=')[0] for a in A],os.environ.get('SHEET','work/emulator/shots/gallery/sheet.png'))
