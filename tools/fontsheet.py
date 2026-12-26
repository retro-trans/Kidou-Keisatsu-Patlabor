"""Render the 16x16 font (stored as 16-tile-wide 8x8 1bpp sheet: 8 glyphs per 256-byte block)
with glyph index labels. usage: fontsheet.py ROM start first_glyph count out.png [per_row] [scale]"""
import sys
from PIL import Image, ImageDraw
def glyph(rom,base,g):
    blk=base+(g//8)*256; c=(g%8)*2
    rows=[]
    for y in range(16):
        t=(y//8)*16+c
        l=rom[blk+t*8+(y%8)]; r=rom[blk+(t+1)*8+(y%8)]
        rows.append((l<<8)|r)
    return rows
if __name__=='__main__':
    rom=open(sys.argv[1],'rb').read()
    base=int(sys.argv[2],0); first=int(sys.argv[3],0); n=int(sys.argv[4],0); out=sys.argv[5]
    per=int(sys.argv[6]) if len(sys.argv)>6 else 16
    sc=int(sys.argv[7]) if len(sys.argv)>7 else 2
    cw=16*sc+6; ch=16*sc+12
    rows=(n+per-1)//per
    img=Image.new('RGB',(per*cw+30,rows*ch),(40,40,60)); d=ImageDraw.Draw(img)
    for i in range(n):
        g=first+i; gr=glyph(rom,base,g)
        ox=30+(i%per)*cw; oy=(i//per)*ch
        if i%per==0: d.text((1,oy+10),"%03X"%g,fill=(255,255,0))
        for y in range(16):
            for x in range(16):
                if (gr[y]>>(15-x))&1:
                    d.rectangle([ox+x*sc,oy+y*sc,ox+x*sc+sc-1,oy+y*sc+sc-1],fill=(255,255,255))
    img.save(out)
