"""Title logo: the game's own English PATLABOR logo (Mode 7 tiles $80-$D5) + the drop shadow and subtitle style of the Japanese one.
title_logo.py   reads work/analysis/title_m7.bin (Mode 7 tile sheet dumped from the running game) and writes
work/ui/title_logo.json (22x10 map + tile pixels) and a preview png. Palette indices keep their roles, so the game's fades still work."""
import os,json
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
W,H=22,10
FONT={ # 8x10, 2-pixel strokes
'M':["##....##","###..###","########","########","##.##.##","##....##","##....##","##....##","##....##","##....##"],
'O':[".#####.","#######","##...##","##...##","##...##","##...##","##...##","##...##","#######",".#####."],
'B':["######.","#######","##...##","##...##","######.","######.","##...##","##...##","#######","######."],
'I':["##"]*10,
'L':["##...."]*8+["######","######"],
'E':["######","######","##....","##....","#####.","#####.","##....","##....","######","######"],
'P':["######.","#######","##...##","##...##","#######","######.","##.....","##.....","##.....","##....."],
'C':[".#####.","#######","##...##","##.....","##.....","##.....","##.....","##...##","#######",".#####."]}
def make():
    S=open(R+'/work/analysis/title_m7.bin','rb').read()      # 256 tiles x 64 palette indices
    M=[list(range(0x80,0x90))+list(range(0xc0,0xc6)),list(range(0x90,0xa0))+list(range(0xd0,0xd6)),
       list(range(0xa0,0xb0))+list(range(0xc6,0xcb))+[0],list(range(0xb0,0xc0))+list(range(0xcb,0xd0))+[0]]
    img=[[0]*(W*8) for _ in range(H*8)]; Y0=32; ink=set()
    for r in range(4):
        for c in range(22):
            t=M[r][c]
            for y in range(8):
                for x in range(8):
                    v=S[t*64+y*8+x] if t else 0
                    if v: ink.add((c*8+x,Y0+r*8+y)); img[Y0+r*8+y][c*8+x]=v
    sh={(x+k,y+min(k,4)) for x,y in ink for k in range(1,6)}
    sh={p for p in sh-ink if 0<=p[0]<W*8 and 0<=p[1]<H*8}
    edge={(x,y) for x,y in sh if any((x+dx,y+dy) not in sh and (x+dx,y+dy) not in ink for dx,dy in((1,0),(0,1)))}
    for x,y in sh: img[y][x]=10 if (x,y) in edge else 9
    t="MOBILE POLICE"; w=sum(6 if c==' ' else len(FONT[c][0])+2 for c in t)-2; x=(W*8-w)//2; y0=10; tx=set()
    for c in t:
        if c==' ': x+=6; continue
        for r in range(10):
            for q,ch in enumerate(FONT[c][r]):
                if ch=='#': tx.add((x+q+(9-r)//3,y0+r))
        x+=len(FONT[c][0])+2
    for px,py in {(x+dx,y+dy) for x,y in tx for dx in(-1,0,1) for dy in(-1,0,1)}-tx: img[py][px]=93
    for px,py in tx: img[py][px]=94
    tiles={bytes(64):0}; mp=[]; out=[]
    for r in range(H):
        for c in range(W):
            b=bytes(img[r*8+y][c*8+x] for y in range(8) for x in range(8))
            if b not in tiles: tiles[b]=len(tiles); out.append(b)
            mp.append(tiles[b])
    assert len(out)<=0x7f,len(out)
    return img,bytes(mp),b"".join(out)
if __name__=="__main__":
    from PIL import Image
    img,mp,ti=make(); print("tiles",len(ti)//64)
    json.dump(dict(width=W,height=H,map=mp.hex(),tiles=ti.hex()),open(R+'/work/ui/title_logo.json','w'))
    C=open(R+'/work/emulator/shots/title/cg.bin','rb').read(); im=Image.new('RGB',(W*8,H*8))
    for y in range(H*8):
        for x in range(W*8):
            i=img[y][x]; w=C[i*2]|C[i*2+1]<<8; im.putpixel((x,y),((w&31)*8,(w>>5&31)*8,(w>>10&31)*8))
    im.resize((W*32,H*32),0).save(R+'/work/ui/title_logo.png')
