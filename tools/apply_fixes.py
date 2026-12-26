"""Apply reviewed rows (id|text) to work/translation/en/raw. apply_fixes.py fix.txt [--write]   (dry run without --write)"""
import sys,io,os,re,glob
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','work','translation','en','raw')
F=dict(l.rstrip('\n').split('|',1) for l in io.open(sys.argv[1],encoding='utf-8') if re.match(r'\w+_\d{4}\|',l)); used=set()
codes=lambda s:re.findall(r'\{(?:FD|F7:..)\}',s)
for p in sorted(glob.glob(R+'/*.txt')):
    L=io.open(p,encoding='utf-8').read().split('\n'); ch=0
    for i,l in enumerate(L):
        k,_,v=l.partition('|')
        if k in F:
            used.add(k); n=F[k]
            if codes(n)!=codes(v) or v.count('\\n')!=n.count('\\n') or not n.isascii(): print('CHECK CODES',k)
            if n!=v: print('%s\n  - %s\n  + %s'%(k,v,n)); L[i]=k+'|'+n; ch+=1
    if ch and '--write' in sys.argv: io.open(p,'w',encoding='utf-8',newline='\n').write('\n'.join(L))
print('fixes',len(F),'unmatched',sorted(set(F)-used))
