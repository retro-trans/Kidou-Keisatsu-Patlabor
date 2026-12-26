"""Copy the chosen raw shots into work/ui/screens_0.1.0 with readable names (1024x896) and write contact sheets.
Each line of tools/gallery_list.txt: section|label|shot path under work/emulator/shots (without .png)"""
import os,sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
O='work/ui/screens_0.1.0'; W='work/emulator/shots/'
def main():
    L=[l.rstrip('\n').split('|') for l in open('tools/gallery_list.txt',encoding='utf-8') if l.strip() and l[0]!='#']
    miss=[l for l in L if not os.path.exists(W+l[2]+'.png')]
    if miss: print('MISSING',miss); return
    os.makedirs(O,exist_ok=True); sec={}; items=[]
    for s,n,p in L: sec.setdefault(s,[]).append((n,p))
    for s,v in sec.items():
        for i,(n,p) in enumerate(v,1): items.append((s,'%s_%02d_%s.png'%(s,i,n.replace(' ','-')),p))
    old=set(f for f in os.listdir(O) if f.endswith('.png'))
    def put(x): im=Image.open(W+x[2]+'.png').convert('RGB'); im.resize((1024,896),0).save(O+"/"+x[1]); return im.resize((256,224),Image.LANCZOS if im.width>256 else 0)
    with ThreadPoolExecutor(6) as ex: ims=list(ex.map(put,items))
    new=set(x[1] for x in items)
    groups=[]
    for s in sec:
        g='06-cases-03-to-21' if s.startswith('06-') else s
        if g not in groups: groups.append(g)
    for s in groups:
        q=[(x,i) for x,i in zip(items,ims) if x[0]==s or (s.startswith('06-') and x[0].startswith('06-'))]; o=Image.new('RGB',(6*262,-(-len(q)//6)*246),(24,24,24)); d=ImageDraw.Draw(o)
        for k,(x,i) in enumerate(q): X,Y=k%6*262+3,k//6*246+3; o.paste(i,(X,Y)); d.text((X,Y+226),x[1][:-4],fill='white')
        new.add('_sheet_%s.png'%s); o.save(O+'/_sheet_%s.png'%s)
    for f in old-new: os.remove(O+'/'+f)
    print(len(items),'screens;',{s:len(v) for s,v in sec.items()})
main()
