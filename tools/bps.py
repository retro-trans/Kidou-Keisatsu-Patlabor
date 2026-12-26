"""BPS patches without outside tools. bps.py make original patched out.bps | bps.py apply original patch out"""
import sys,zlib
def num(n):
    o=bytearray()
    while True:
        x=n&0x7f; n>>=7
        if n==0: o.append(0x80|x); return bytes(o)
        o.append(x); n-=1
def make(s,t):
    out=bytearray(b"BPS1"+num(len(s))+num(len(t))+num(0)); i=0
    def eq(i): return i<len(s) and s[i]==t[i]
    while i<len(t):
        j=i
        if eq(i):
            while j<len(t) and eq(j): j+=1
            out+=num((j-i-1)<<2)
        else:
            if i and t[i]==t[i-1]:                      # run: target copy from the previous byte
                while j<len(t) and t[j]==t[i-1] and not eq(j): j+=1
                if j-i>=8:
                    d=(i-1)-make.rel; out+=num((j-i-1)<<2|3)+num(abs(d)<<1|(d<0)); make.rel=i-1+(j-i); i=j; continue
                j=i
            while j<len(t):
                if eq(j) and all(eq(j+k) for k in range(min(4,len(t)-j))): break
                if j>i and j+8<=len(t) and t[j:j+8]==bytes([t[j-1]])*8 and not eq(j): break
                j+=1
            out+=num((j-i-1)<<2|1)+t[i:j]
        i=j
    out+=zlib.crc32(s).to_bytes(4,"little")+zlib.crc32(t).to_bytes(4,"little"); return bytes(out)+zlib.crc32(out).to_bytes(4,"little")
def apply(s,p):
    assert p[:4]==b"BPS1" and zlib.crc32(p[:-4])==int.from_bytes(p[-4:],"little"),"damaged patch"
    assert zlib.crc32(s)==int.from_bytes(p[-12:-8],"little"),"wrong original ROM"
    k=4
    def rd():
        nonlocal k
        n=0; sh=1
        while True:
            x=p[k]; k+=1; n+=(x&0x7f)*sh
            if x&0x80: return n
            sh<<=7; n+=sh
    rd(); size=rd(); meta=rd(); k+=meta; t=bytearray(); sr=tr=0
    while k<len(p)-12:
        c=rd(); m=c&3; n=(c>>2)+1
        if m==0: t+=s[len(t):len(t)+n]
        elif m==1: t+=p[k:k+n]; k+=n
        else:
            d=rd(); d=-(d>>1) if d&1 else d>>1
            if m==2: sr+=d; t+=s[sr:sr+n]; sr+=n
            else:
                tr+=d
                for _ in range(n): t.append(t[tr]); tr+=1
    assert len(t)==size and zlib.crc32(t)==int.from_bytes(p[-8:-4],"little"),"result differs"
    return bytes(t)
if __name__=="__main__":
    a=[open(x,'rb').read() for x in sys.argv[2:4]]; make.rel=0
    r=make(*a) if sys.argv[1]=="make" else apply(*a); open(sys.argv[4],'wb').write(r); print(sys.argv[4],len(r))
