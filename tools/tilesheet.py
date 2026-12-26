"""Render raw SNES tiles: tilesheet.py in.bin out.png [bpp] [start] [len] [cols] [scale] [cgram.bin] [pal]"""
import sys
from PIL import Image,ImageDraw
def tile(d,o,bpp):
    out=[]
    for y in range(8):
        pl=[d[o+y*2],d[o+y*2+1]] if bpp>1 else [d[o+y]]
        if bpp==4: pl+= [d[o+16+y*2],d[o+17+y*2]]
        out.append([sum(((p>>(7-x))&1)<<k for k,p in enumerate(pl)) for x in range(8)])
    return out
def sheet(d,out,bpp=4,start=0,ln=None,cols=16,scale=2,cg=None,pal=0):
    ln=ln or len(d)-start; ts=bpp*8; n=ln//ts
    if cg:
        P=[]
        for i in range(16):
            c=cg[(pal*16+i)*2]|cg[(pal*16+i)*2+1]<<8; P.append(((c&31)*8,(c>>5&31)*8,(c>>10&31)*8))
    else: P=[(i*255//((1<<bpp)-1),)*3 for i in range(1<<bpp)]
    im=Image.new("RGB",(cols*8,(n+cols-1)//cols*8))
    for t in range(n):
        T=tile(d,start+t*ts,bpp)
        for y in range(8):
            for x in range(8): im.putpixel(((t%cols)*8+x,(t//cols)*8+y),P[T[y][x]])
    im.resize((im.width*scale,im.height*scale),0).save(out)
if __name__=="__main__":
    a=sys.argv; g=lambda i,df:int(a[i],0) if len(a)>i else df
    d=open(a[1],"rb").read()
    sheet(d,a[2],g(3,4),g(4,0),g(5,0) or None,g(6,16),g(7,2),open(a[8],"rb").read() if len(a)>8 else None,g(9,0))
