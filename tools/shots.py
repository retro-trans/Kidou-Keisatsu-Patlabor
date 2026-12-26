"""Tile every PNG named in a scenario folder into <dir>/grid.png: shots.py dir [cols] [scale-width]"""
import sys,glob,os
from PIL import Image
d=sys.argv[1]; cols=int(sys.argv[2]) if len(sys.argv)>2 else 4; w=int(sys.argv[3]) if len(sys.argv)>3 else 256
fs=sorted(f for f in glob.glob(d+"/*.png") if not f.endswith("grid.png"))
h=w*7//8
o=Image.new("RGB",(cols*w,((len(fs)+cols-1)//cols)*h))
for k,f in enumerate(fs): o.paste(Image.open(f).convert("RGB").resize((w,h)),((k%cols)*w,(k//cols)*h))
o.save(d+"/grid.png"); print(len(fs))
