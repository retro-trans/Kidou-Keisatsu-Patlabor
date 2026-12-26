"""Dump a ROM range as a tile sheet (1bpp / 2bpp planar / 4bpp planar) for eyeballing fonts.
usage: gfxdump.py ROM start len bpp out.png [tiles_per_row] [tile_w] [tile_h] [scale]"""
import sys
from PIL import Image
def main():
    rom=open(sys.argv[1],'rb').read()
    start=int(sys.argv[2],0); ln=int(sys.argv[3],0); bpp=int(sys.argv[4]); out=sys.argv[5]
    tpr=int(sys.argv[6]) if len(sys.argv)>6 else 32
    tw=int(sys.argv[7]) if len(sys.argv)>7 else 8
    th=int(sys.argv[8]) if len(sys.argv)>8 else 8
    sc=int(sys.argv[9]) if len(sys.argv)>9 else 2
    data=rom[start:start+ln]
    if bpp==1: tsz=(tw//8)*th
    else: tsz=8*bpp  # planar 8x8
    n=len(data)//tsz
    rows=(n+tpr-1)//tpr
    img=Image.new('L',(tpr*tw,rows*th),0)
    px=img.load()
    for t in range(n):
        b=data[t*tsz:(t+1)*tsz]
        ox=(t%tpr)*tw; oy=(t//tpr)*th
        for y in range(th):
            for x in range(tw):
                if bpp==1:
                    v=(b[y*(tw//8)+x//8]>>(7-x%8))&1; v*=255
                else:
                    v=0
                    for p in range(bpp):
                        byte=b[(p//2)*16+y*2+(p&1)]
                        v|=((byte>>(7-x))&1)<<p
                    v=v*255//((1<<bpp)-1)
                px[ox+x,oy+y]=v
    img=img.resize((img.width*sc,img.height*sc),Image.NEAREST)
    img.save(out)
main()
