"""Write side-by-side review sheets (Japanese + English in scene order) to work/translation/en/review (local only, git-ignored).
review_sheet.py"""
import os,re,io,glob
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','work')
E={}
for p in glob.glob(R+'/translation/en/raw/*.txt'):
    for l in io.open(p,encoding='utf-8'):
        if '|' in l: k,v=l.rstrip('\n').split('|',1); E[k]=v
seen=set(); n=0
for p in sorted(glob.glob(R+'/source/scenes/*.txt')):
    o=[]
    for l in io.open(p,encoding='utf-8'):
        l=l.rstrip('\n'); m=re.search(r'\b((?:83|84|cAF)_\d{4})\b',l)
        if not m or l.startswith('#'): o.append(l); continue
        k=m.group(1); rep=k in seen or '(repeat)' in l
        o.append(l); o.append('    EN> '+('(same as above) ' if rep else '')+E.get(k,'<kept>')); seen.add(k); n+=1
    io.open(R+'/translation/en/review/'+os.path.basename(p),'w',encoding='utf-8',newline='\n').write('\n'.join(o)+'\n')
print('rows',n,'unique',len(seen),'english ids not on a sheet',sorted(set(E)-seen)[:20])
