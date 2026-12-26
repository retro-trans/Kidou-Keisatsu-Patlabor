"""Variable-width fonts: parse, measure, wrap, and pack for the ROM.
Glyph = 16 rows of a 16-bit word (bit 15 = leftmost). Advance = ink width + 2. Ellipsis dots are tightened by the encoder glyph '\x7f'.
Two faces share one table: codes $20-$7F = work/font/vwf.txt (dialogue and cutscenes), $80-$DF = work/font/title.txt, a narrow face for
text the engine doubles in width (case titles). big() converts a string to the second face."""
import io,os
HERE=os.path.dirname(os.path.abspath(__file__)); SRC=os.path.join(os.path.dirname(HERE),"work","font","vwf.txt")
SPACE=6; GAP=2
TITLE=os.path.join(os.path.dirname(SRC),"title.txt")
def load(SRC=SRC,GAP=GAP,SPACE=SPACE,DOTS=0b1110011100111000):
    G={" ":([0]*16,SPACE)}; cur=None
    for l in io.open(SRC,encoding="utf-8"):
        l=l.rstrip("\r\n")
        if l.startswith("# ") : continue
        if l.startswith("@") and len(l)>3 and l[2]==" ":
            cur=l[1]; r=int(l[3:]); G[cur]=([0]*16,0); continue
        if not l: continue
        assert set(l)<=set(".#"),l
        rows,w=G[cur]; rows[r]=int(l.replace(".","0").replace("#","1").ljust(16,"0"),2); r+=1
        G[cur]=(rows,max(w,len(l)+GAP))
    G["_"]=([0]*16,8); G["`"]=([0]*16,1)   # blank spacers used to centre titles
    G["\x7f"]=([0]*10+[DOTS]*2+[0]*4,15)   # ellipsis, one glyph
    return G
GLYPHS=load()
def big(s): return "".join(c if c=="\n" else chr(ord(c)+0x60) for c in s)
GLYPHS.update({big(c):v for c,v in load(TITLE,2,5,0b1100011000110000).items()})
assert all(len("{:016b}".format(m).rstrip("0"))<=13 for m in (__import__("functools").reduce(int.__or__,g[0]) for g in GLYPHS.values())),"glyph wider than 13 columns"
def prep(s): return s.replace("...","\x7f")
def width(s): return max(0,sum(GLYPHS[c][1] for c in s)-GAP) if s else 0
def wrap(s,maxw):
    """Greedy wrap of already prepared text; explicit \n kept. Returns lines."""
    out=[]
    for para in s.split("\n"):
        line=""
        for w in para.split(" "):
            t=w if not line else line+" "+w
            if width(t)<=maxw or not line: line=t
            else: out.append(line); line=w
        out.append(line)
    return out
def render(lines,scale=2,bg=(0,0,90),w=288,rows=None):
    from PIL import Image
    im=Image.new("RGB",(w,16*(rows or len(lines))),bg)
    for y,l in enumerate(lines):
        x=0
        for c in l:
            g,a=GLYPHS[c]
            for r in range(16):
                for b in range(16):
                    if g[r]>>(15-b)&1 and x+b<w: im.putpixel((x+b,y*16+r),(248,248,248))
            x+=a
    return im.resize((w*scale,im.height*2*scale),0)
if __name__=="__main__":
    import sys
    t=prep("The quick brown fox jumps over the lazy dog! \"Jackdaws love my big sphinx of quartz.\" What's (that)?\nHAMBURGEFONTSIV 0123456789 50% & more; Officer Ohta: *pant* ... no way, Kumagami. We're in Den-en-chofu. ~ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    L=wrap(t,288); print(len(L)); render(L).save(sys.argv[1])
