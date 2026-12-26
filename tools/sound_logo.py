"""Sound Room logo: English version drawn into the 4bpp tiles of the small Japanese logo (BG1 rows 20-24).
Writes work/ui/sound_logo.json = [[first tile, bytes], ...]; needs work/analysis/sound_tiles.bin (tiles $00-$FF dumped from the game)."""
import os,json
from title_logo import FONT
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
F=dict(FONT)
F['A']=["..###..",".#####.","##...##","##...##","##...##","#######","#######","##...##","##...##","##...##"]
F['T']=["#######","#######"]+["..###.."]*8
F['R']=["######.","#######","##...##","##...##","#######","######.","##.##..","##..##.","##...##","##...##"]
F['L']=["##....."]*8+["#######","#######"]
S5={'M':["#...#","##.##","#.#.#","#...#","#...#"],'O':[".###.","#...#","#...#","#...#",".###."],'B':["####.","#...#","####.","#...#","####."],
'I':["#"]*5,'L':["#...","#...","#...","#...","####"],'E':["####","#...","###.","#...","####"],'P':["####.","#...#","####.","#....","#...."],'C':[".####","#....","#....","#....",".####"]}
MAIN,DARK=None,None
def make(main,dark,bg):
    W,H=80,40; img=[[bg]*W for _ in range(H)]          # origin = tile column 11, row 20
    t="MOBILE POLICE"; w=sum(4 if c==' ' else len(S5[c][0])+1 for c in t)-1; x=(W-w)//2
    for c in t:
        if c==' ': x+=4; continue
        for y,r in enumerate(S5[c]):
            for q,ch in enumerate(r):
                if ch=='#': img[9+y][x+q]=main
        x+=len(S5[c][0])+1
    ink=set(); x=1
    for c in "PATLABOR":
        for y in range(14):
            for q,ch in enumerate(F[c][y*10//14]):
                if ch=='#': ink.add((x+q+(13-y)//4,17+y))
        x+=9
    for px,py in ink:
        for k in (1,2): 
            if px+k<W and (px+k,py+(k+1)//2) not in ink: img[py+(k+1)//2][px+k]=dark
    for px,py in ink: img[py][px]=main
    cells={}
    rows=[(20,12,list(range(0xa9,0xaf))),(21,11,list(range(0xaf,0xb9))),(22,11,list(range(0xb9,0xc3))),(23,11,[0x36,0x26,0x2f,0x37,0x38,0x39,0x3a,0x3b,0x3c,0x3d]),(24,10,[0x3e,0x3f]+list(range(0x27,0x2f)))]
    for r,c0,ids in rows:
        for i,t in enumerate(ids):
            c=c0+i-11; g=[[img[(r-20)*8+y][c*8+q] if c>=0 else bg for q in range(8)] for y in range(8)]
            b=bytearray(32)
            for y in range(8):
                for p in range(4): b[(p>>1)*16+y*2+(p&1)]=sum((g[y][q]>>p&1)<<(7-q) for q in range(8))
            cells[t]=bytes(b)
    return img,cells
if __name__=="__main__":
    import sys
    from collections import Counter
    D=open(R+'/work/analysis/sound_tiles.bin','rb').read(); cnt=Counter()
    for t in list(range(0xa9,0xc3))+list(range(0x26,0x30))+list(range(0x36,0x40)):
        for y in range(8):
            for q in range(8): cnt[sum((D[t*32+(p>>1)*16+y*2+(p&1)]>>(7-q)&1)<<p for p in range(4))]+=1
    print(cnt.most_common())
    if len(sys.argv)>1:
        img,c=make(*map(int,sys.argv[1:4]))
        json.dump([[0x10,bytes(32).hex()]]+[[a,b"".join(c[t] for t in range(a,b+1)).hex()] for a,b in ((0x26,0x2f),(0x36,0x3f),(0xa9,0xc2))],open(R+'/work/ui/sound_logo.json','w'))
