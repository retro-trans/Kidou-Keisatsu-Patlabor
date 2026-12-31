"""Base label on the Tokyo map: "SV. II", bold yellow (the original reads SV.II, one dot). map_label.py vram.bin  -> work/ui/map_label.json
vram.bin = VRAM dump of a map screen of the ORIGINAL game. The original paints the label into the Mode 7 map (tiles 202-207), where the game stretches it
1.6 times. Here those tiles become plain water ("tiles") and the label is a 32x16 sprite ("sprite", two 16x16 parts, colours 1 black / 5 yellow of the date's
palette). "ypos" = sprite line for each map position: the map is drawn with a tilt, D(line) = (295 - line) / 256."""
import sys,os,json
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIRST=202
ART="""
.####..##...##.....####.####
##...#.##...##......##...##.
##.....##...##......##...##.
.####...##.##.......##...##.
....##..##.##.......##...##.
#...##..##.##.......##...##.
##..##...###..##....##...##.
.####....###..##...####.####""".split()
EDGE,INK=1,5                                    # colours of the date's palette: black, yellow
def sprite():
    ink={(x+1,y+1) for y,l in enumerate(ART) for x,c in enumerate(l) if c=='#'}; px={}
    for x,y in ink:
        for a in(-1,0,1):
            for b in(-1,0,1): px[x+a,y+b]=EDGE
    for q in ink: px[q]=INK
    assert all(0<=x<32 and 0<=y<16 for x,y in px)
    out=b""
    for r in range(2):
        for c in range(4):
            t=[[px.get((c*8+x,r*8+y),0) for x in range(8)] for y in range(8)]
            out+=b"".join(bytes(sum((t[y][x]>>p&1)<<(7-x) for x in range(8)) for p in(0,1)) for y in range(8))
            out+=b"".join(bytes(sum((t[y][x]>>p&1)<<(7-x) for x in range(8)) for p in(2,3)) for y in range(8))
    return out
def ypos():
    """index = 100 + (0x184 - map centre y); 255 = hidden (off the map window, lines 0-157)"""
    f=lambda l:(295-l)*(l-128)/256; src=f(104); T=[]
    for i in range(135):
        l=min(range(-20,212),key=lambda l:abs(f(l)-(src+i-100)))
        T.append(l-6 if 0<=l-6<=146 else 255)
    return T
def main(p):
    v=open(p,'rb').read(); t=v[1::2]; w=v[(44*128+57)*2]; water=t[w*64:w*64+64]      # plain water tile above the label
    json.dump({"first_tile":FIRST,"tiles":(water*6).hex(),"sprite":sprite().hex(),"ypos":ypos()},open(os.path.join(ROOT,"work","ui","map_label.json"),"w"))
if __name__=="__main__": main(sys.argv[1]); print(ypos())
