"""Build the English ROM: build.py <version> [out.sfc]
Reads work/translation/en/raw/*.txt, work/translation/en/ui_buttons.json, work/font/*.txt, asm/vwf.asm and the clean ROM. Never writes to the source ROM."""
import sys,os,io,json,glob,re,hashlib
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE); sys.path.insert(0,HERE)
import patlib,vwf
from asm65816 import assemble
EN=os.path.join(ROOT,"work","translation","en")
DLGW,DLGL=288,3; CUTW,CUTL=256,4; TITLEW=256
PEN,TBK,CPN=0x7E1C15,0x7E1C16,0x7E1C17
def load_en():
    T={}
    for f in sorted(glob.glob(os.path.join(EN,"raw","*.txt"))):
        for n,l in enumerate(io.open(f,encoding="utf-8"),1):
            l=l.rstrip("\r\n")
            if not l: continue
            k,v=l.split("|",1); k=k if k.startswith("cAF") else "d"+k
            if k in T: raise SystemExit("duplicate id %s in %s:%d"%(k,f,n))
            T[k]=v.replace("\\n","\n")
    return T
def tidy(s): return vwf.prep(s.replace("{FE}"," ").strip())
def paginate(text,maxw,maxl):
    """Split one page of text into as many windows as it needs, breaking at sentence ends when possible."""
    L=vwf.wrap(text,maxw)
    if len(L)<=maxl: return [L]
    head=""                                   # keep a "Name:" label with the first page only
    toks=re.findall(r"\S+|\n",text); n=len(toks); INF=1e9
    best=[INF]*(n+1); prev=[0]*(n+1); best[0]=0
    def join(a,b):
        out=""
        for t in toks[a:b]: out+=("\n" if t=="\n" else ("" if not out or out.endswith("\n") else " ")+t)
        return out.strip("\n")
    for b in range(1,n+1):
        for a in range(b-1,-1,-1):
            pg=vwf.wrap(join(a,b),maxw)
            if len(pg)>maxl: break
            if best[a]>=INF: continue
            t=toks[b-1]; end=0
            if b<n:
                if re.search(r"[.!?\x7f][\"')]*$",t) and not re.search(r"\b(Ms|Mr|Mrs|Dr)\.$",t): end=0
                elif re.search(r"[,;:-]$",t): end=6
                else: end=14
                if t.endswith(":") and b<=2: end=60
            c=best[a]+10+end+(4 if len(pg)==1 and n>6 else 0)
            if c<best[b]: best[b]=c; prev[b]=a
    if best[n]>=INF: raise ValueError("cannot fit: "+text)
    cuts=[n]
    while cuts[-1]: cuts.append(prev[cuts[-1]])
    cuts.reverse()
    return [vwf.wrap(join(a,b),maxw) for a,b in zip(cuts,cuts[1:])]
def enc(line):
    for c in line:
        if c not in vwf.GLYPHS: raise ValueError("no glyph for %r in %r"%(c,line))
    return line.encode("latin-1")
def enc_dialogue(v,report=None,key=None):
    pages=[]
    for pg in v.split("{FD}"): pages+=paginate(tidy(pg),DLGW,DLGL)
    first=v.split("\n")[0]
    if "\n" in v and not first.endswith(":") and len(pages[0])!=v.split("{FD}")[0].count("\n")+1:   # player choices: one line each
        raise ValueError("choice wraps: %s %s"%(key,pages))
    if report is not None: report[key]=pages
    return b"\xfd".join(b"\xfc".join(enc(l) for l in pg) for pg in pages)+b"\xfb"
def spacer(px): return "_"*(px//8)+"`"*(px%8)
def enc_cut(key,v,jp,report=None):
    out=b""; lines=[]
    if re.match(r"cAF_00(0\d|1\d|20)$",key):            # case titles: centre each line
        for l in v.split("\n"):
            t=vwf.big(vwf.prep(l)); w=vwf.width(t); assert w<=TITLEW,(key,w); lines.append(spacer((TITLEW-w)//2)+t)
        body=b"\xfc".join(enc(l) for l in lines)
    else:
        m=re.match(r"\{F7:(..)\}(.*?)\n\{F7:01\}(.*)$",v,re.S)
        if m: 
            body=b"\xf7"+bytes([int(m.group(1),16)])+enc(vwf.prep(m.group(2)))+b"\xfc\xf7\x01"
            lines=vwf.wrap(tidy(m.group(3)),CUTW); mx=CUTL-1
        else: body=b""; lines=vwf.wrap((spacer(16) if v.startswith("{FE}") else "")+tidy(v),CUTW); mx=CUTL   # continuation rows start one cell in
        if len(lines)>mx: raise ValueError("%s needs %d lines (max %d): %s"%(key,len(lines),mx,v))
        body+=b"\xfc".join(enc(l) for l in lines)
    if report is not None: report[key]=[lines]
    return body+b"\xfb"
HINT={"Special techniques":"More than five","are hidden":"special techniques","more than 5":"are hidden"}   # the game's own broken English, one phrase per row
def enc_credit(jp):
    """Staff roll and other rows that are already English keep their wording; {FE} was a full-cell space (indent) or a word space.
    Headings (indent 0) and names (indent 9) stay left-aligned; deeper rows one step further right; the rest keep their original centre."""
    ls=jp.replace("{END}","").split("\\n"); out=[]
    for l in ls:
        m=re.match(r"((?:\{FE\})*)(.*)$",l); ind=len(m.group(1))//4; t=m.group(2).replace("{FE}"," "); t2=vwf.prep(HINT.get(t,t))
        if len(ls)>1 or 0<ind<9: pad=max(0,(ind*32+len(t)*16-vwf.width(t2))//2-(4 if ind else 0)) if t else 0
        else: pad=0 if ind==0 else 64 if ind==9 else 88
        if pad+vwf.width(t2)>256 and not t.startswith("PRESENTED"): raise ValueError("staff roll row too long: "+t)   # the next row starts after 16 cells; the last row has time to finish
        out.append((spacer(pad)+t2) or spacer(16))   # a row with no cell would swallow the line break
    return "\xfc".join(out).encode("latin-1")+b"\xfb"
def short_face():
    """title.txt capitals are 10 rows tall; drop two repeated rows so buttons keep the height of the dialogue font."""
    F={}
    for c in map(chr,range(0x20,0x7f)):
        if vwf.big(c) not in vwf.GLYPHS: continue
        g,a=vwf.GLYPHS[vwf.big(c)]; g=list(g)
        for lo,hi in ((5,10),(2,4)):
            r=next((r for r in range(hi,lo-1,-1) if g[r]==g[r-1]),next((r for r in range(hi,lo-1,-1) if g[r]==g[r+1]),hi))
            del g[r]; g.insert(0,0)
        F[c]=(g,a)
    return F
def button_tiles():
    mid=short_face()
    B=json.load(io.open(os.path.join(EN,"ui_buttons.json"),encoding="utf-8")); thin=vwf.load(os.path.join(ROOT,"work","font","button.txt"),1,3)
    def draw(txt,x0=None):
        G=[[3]*64 for _ in range(16)]
        for x in range(64): G[0][x]=1; G[14][x]=2; G[15][x]=0
        for y in range(15): G[y][0]=1; G[y][63]=2
        G[14][0]=1
        W=lambda F:sum(F[c][1] for c in txt)-2
        F=vwf.GLYPHS if W(vwf.GLYPHS)<=59 and x0 is None else mid if W(mid)<=60 else thin; bold=F is not thin
        w=sum(F[c][1] for c in txt)-(2 if bold else 1)
        assert w<=60 and F is not thin,(txt,w)
        x=1+(62-w)//2 if x0 is None else x0; ink=set()
        for c in txt:
            g,a=F[c]
            if x0 is not None and c in "123": x=50   # the digit must sit inside the last cell
            for r in range(16):
                for b in range(16):
                    if g[r]>>(15-b)&1: ink.add((x+b,r))
            x+=a
        for (a,r) in ink:
            if (a+1,r) not in ink and a+1<63: G[r][a+1]=2
        for (a,r) in ink: G[r][a]=1
        return G
    def pack(slots,rows,base):
        o=bytearray(rows*0x200)
        for k,t in slots:
            G=draw(t); j=k-base
            for h in range(2):
                for i in range(8):
                    p=((j%2)*8+(j//2)*32+h*16+i)*16
                    for y in range(8):
                        r=G[h*8+y][i*8:i*8+8]
                        o[p+y*2]=sum((c&1)<<(7-q) for q,c in enumerate(r)); o[p+y*2+1]=sum((c>>1)<<(7-q) for q,c in enumerate(r))
        return bytes(o)
    it=[(int(k),v["en"]) for k,v in B.items() if k.isdigit()]
    hq=[(int(k[1:]),v["en"]) for k,v in B.items() if k[0]=="h"]
    u3=bytearray(pack([x for x in hq if x[0]!=5],4,0))
    def put(slot,cell,G,cx):                       # copy one 16x16 cell of a drawn button
        for h in range(2):
            for i in range(2):
                p=((slot%2)*8+(slot//2)*32+h*16+cell*2+i)*16
                for y in range(8):
                    r=G[h*8+y][cx+i*8:cx+i*8+8]
                    u3[p+y*2]=sum((c&1)<<(7-q) for q,c in enumerate(r)); u3[p+y*2+1]=sum((c>>1)<<(7-q) for q,c in enumerate(r))
    for n in "123":
        G=draw("Case "+n,x0=9)
        if n=="1":
            for c in range(4): put(5,c,G,c*16)
        else: put(6,int(n)-2,G,48)
    return pack([x for x in it if x[0]<32],13,0),pack([x for x in it if x[0]>=32],2,32),bytes(u3)
def shifted_font():
    codes=[chr(c) for c in range(0x20,0xe0)]; blobs=[]
    for off in range(-12,16):
        b=bytearray()
        for c in codes:
            g=vwf.GLYPHS.get(c,([0]*16,0))[0]
            rows=[((r<<-off) if off<0 else (r>>off))&0xffff for r in g]
            for h in (0,8):
                b+=bytes(rows[h+y]>>8 for y in range(8))+bytes(rows[h+y]&255 for y in range(8))
        blobs.append(bytes(b))
    widths=bytes(vwf.GLYPHS.get(c,(0,0))[1] for c in codes)
    return blobs,widths
def build(version,report=None):
    rom=bytearray(patlib.load_rom()); assert hashlib.sha1(rom).hexdigest()==patlib.ROM_SHA1,"unexpected source ROM"
    rom+=b"\xff"*(0x200000-len(rom)); T=load_en(); stats={}
    def put(addr,data,old=None):
        o=patlib.pc2off(addr)
        if old is not None: assert bytes(rom[o:o+len(old)])==old,"hook site differs at %06X"%addr
        assert (o&0x7fff)+len(data)<=0x8000,"bank overflow at %06X +%X"%(addr,len(data)); rom[o:o+len(data)]=data
    # --- font: bank $B0 code, $B8-$BD shifted glyphs
    blobs,widths=shifted_font(); tab=b""
    for i,b in enumerate(blobs):
        a=((0xB8+i//5)<<16)|(0x8000+(i%5)*len(b)); put(a,b); tab+=a.to_bytes(3,"little")
    # --- dialogue text: banks $B1-$B4 (index 0-3)
    cur=[0x8001]*4; miss=[]
    src={n:json.load(io.open(os.path.join(ROOT,"work","source",n+".json"),encoding="utf-8")) for n in("d83","d84","cAF")}
    for blk,banks in (("d83",(0,1)),("d84",(2,3))):
        bi=0
        for r in src[blk]:
            if r["jp"]=="{END}": continue
            if r["id"] not in T: miss.append(r["id"]); continue
            e=enc_dialogue(T[r["id"]],report,r["id"])
            if cur[banks[bi]]+len(e)>0x10000: bi+=1
            b=banks[bi]; a=cur[b]; put(((0xB1+b)<<16)|a,e); cur[b]+=len(e)
            assert r["len"]>=3; rom[r["off"]:r["off"]+3]=bytes([b])+(a&0x7fff).to_bytes(2,"little")
    # --- cutscene text: bank $B5
    a=0x8001
    for r in src["cAF"]:
        if r["id"] in T: e=enc_cut(r["id"],T[r["id"]],r["jp"],report)
        elif re.search(r"[^\x00-\x7f]",r["jp"]): miss.append(r["id"]); continue
        else: e=enc_credit(r["jp"])
        put(0xB50000|a,e); rom[r["off"]:r["off"]+2]=(a&0x7fff).to_bytes(2,"little"); a+=len(e)
    if miss: raise SystemExit("untranslated: %s"%miss)
    # --- file screen date: it still uses the original 16x16 font, so the year/month/day kanji cells become ". . (blank)"
    def glyph(g,rows):
        o=0x30000+(g>>3)*0x100+(g&7)*0x10
        for h in (0,1):
            rom[o+h*0x80:o+h*0x80+8]=bytes(r>>8 for r in rows[h*8:h*8+8]); rom[o+h*0x80+8:o+h*0x80+16]=bytes(r&255 for r in rows[h*8:h*8+8])
    dot=[0]*12+[0x6000]*2+[0]*2
    assert bytes(rom[patlib.pc2off(0x81F28A):][:15])==bytes.fromhex("a3a1a1a2ffc2fefef988fefefeff6b")
    glyph(0x0C2,dot); glyph(0x288,dot); glyph(0x06B,[0]*16)
    # --- buttons: bank $B6
    u1,u2,u3=button_tiles(); put(0xB68000,u1+u2+u3)
    # --- title logo: bank $B7 = 22x10 tile map + Mode 7 tiles; the map list entry {w,h,vram,source} is redirected to it
    lg=json.load(open(os.path.join(ROOT,"work","ui","title_logo.json"))); lm=bytes.fromhex(lg["map"]); lt=bytes.fromhex(lg["tiles"])
    sd=[bytes.fromhex(h) for _,h in json.load(open(os.path.join(ROOT,"work","ui","sound_logo.json")))]
    ml=json.load(open(os.path.join(ROOT,"work","ui","map_label.json"))); mt=bytes.fromhex(ml["tiles"]); assert len(mt)==0x180; mt+=bytes.fromhex(ml["sprite"]); assert len(mt)==0x280
    put(0xB78000,lm+lt+b"".join(sd)+mt); s1=0x8000+len(lm+lt); assert bytes(rom[patlib.pc2off(0x81ECB1):][:7])==bytes.fromhex("0028000000207e")
    o=patlib.pc2off(0x81F825); assert bytes(rom[o:o+7])==bytes.fromhex("130aa60104607f")
    rom[o:o+7]=bytes([lg["width"],lg["height"],0xa5,0x01,0x00,0x80,0xb7])
    syms=dict(LBLSRC=0x8000+len(lm+lt+b"".join(sd)),LBLBANK=0xB7,LBLVRAM=ml["first_tile"]*64,MAPFLAG=0x7E1C18,SNDSRC0=s1,SNDSRC1=s1+0x20,SNDSRC2=s1+0x160,SNDSRC3=s1+0x2a0,LOGOLEN=len(lt),LOGOSRC=0x8000+len(lm),LOGOBANK=0xB7,PEN=PEN,TBK=TBK,CPN=CPN,TEXTBANK=0xB1,CUTBANK=0xB5,UILEN=len(u1),UISRC=0x8000,UIBANK=0xB6,UILEN2=len(u2),UISRC2=0x8000+len(u1),UILEN3=len(u3),UISRC3=0x8000+len(u1+u2))
    src_asm=open(os.path.join(ROOT,"asm","vwf.asm")).read()
    code,sy=assemble(src_asm+"\n.db "+",".join(str(x) for x in tab)+"\nwidths:\n.db "+",".join(str(x) for x in widths)+"\nlbl_y:\n.db "+",".join(str(x) for x in ml["ypos"]),0xB08000,syms)
    put(0xB08000,code)
    tag=("PATLABOR EN %s"%version).encode(); put(0xB0FFE0,tag)
    jml=lambda l:b"\x5c"+sy[l].to_bytes(3,"little"); jsl=lambda l:b"\x22"+sy[l].to_bytes(3,"little")
    put(0x808D28,jml("dlg_loop"),bytes.fromhex("B90000A2")); put(0x808EDF,jml("dlg_post")+b"\xea",bytes.fromhex("AC1818E220"))
    put(0x82C2C7,jml("cut_loop"),bytes.fromhex("A000E020")); put(0x80856A,jsl("ui_dma")+b"\xea",bytes.fromhex("A9018D0B42")); put(0x809345,jml("spr_end"),bytes.fromhex("A54F2057")); put(0x82B969,jsl("map_dma")+b"\xea",bytes.fromhex("A9018D0B42"))
    # --- header checksum (ROM size byte already says 16 Mbit)
    h=0x7FDC; rom[h:h+4]=b"\xff\xff\x00\x00"; s=sum(rom)&0xffff; rom[h:h+4]=(s^0xffff).to_bytes(2,"little")+s.to_bytes(2,"little")
    stats=dict(code=len(code),dialogue=[c-0x8001 for c in cur],cutscene=a-0x8001)
    return bytes(rom),stats,sy
if __name__=="__main__":
    ver=sys.argv[1]; out=sys.argv[2] if len(sys.argv)>2 else os.path.join(ROOT,"work","output","Patlabor_EN_%s.sfc"%ver)
    rep={}; rom,st,sy=build(ver,rep); os.makedirs(os.path.dirname(out),exist_ok=True); open(out,"wb").write(rom)
    pages=sum(len(v) for k,v in rep.items() if k[0]=="d")
    print(out,hashlib.sha1(rom).hexdigest(),st,"dialogue pages",pages)
