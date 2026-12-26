"""Dump a bit-packed 1bpp font. usage: fontdump.py ROM start count w h bytes_per_glyph out.png [per_row] [scale] [rowbytes]"""
import sys
from PIL import Image
rom=open(sys.argv[1],'rb').read()
start=int(sys.argv[2],0); n=int(sys.argv[3],0); w=int(sys.argv[4]); h=int(sys.argv[5]); bpg=int(sys.argv[6]); out=sys.argv[7]
per=int(sys.argv[8]) if len(sys.argv)>8 else 32
sc=int(sys.argv[9]) if len(sys.argv)>9 else 2
rb=int(sys.argv[10]) if len(sys.argv)>10 else 0  # 0 = fully bit packed
rows=(n+per-1)//per
img=Image.new('L',(per*(w+1),rows*(h+1)),64); px=img.load()
for g in range(n):
    b=rom[start+g*bpg:start+(g+1)*bpg]
    for y in range(h):
        for x in range(w):
            bit=(y*rb*8+x) if rb else (y*w+x)
            if bit//8<len(b) and (b[bit//8]>>(7-bit%8))&1: px[(g%per)*(w+1)+x,(g//per)*(h+1)+y]=255
            else: px[(g%per)*(w+1)+x,(g//per)*(h+1)+y]=0
img.resize((img.width*sc,img.height*sc),Image.NEAREST).save(out)
