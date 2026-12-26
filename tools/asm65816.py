"""Tiny two-pass 65816 assembler for the patch code. Syntax: 'label:', '.m8/.m16/.x8/.x16' register width hints,
'.db 1,2', '.dw a', '.dl a' and normal mnemonics. Operand size is chosen by digit count ($12 dp, $1234 abs, $123456 long);
labels are 24-bit: use 'JMP/JSR/BRA label' (near), 'JSL/JML label' (long), 'LDA.l label,X' (long). SEP/REP update widths."""
import re,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from dis65816 import MODES
OPS={(mn,md):op for op,(mn,md) in MODES.items()}
def assemble(src,org,syms=None):
    syms=dict(syms or {}); 
    for final in (False,True):
        out=bytearray(); m=x=1
        def val(t):
            t=t.strip()
            mm=re.match(r'^(.+?)([+-])(\$?[0-9A-Fa-f]+)$',t)
            if mm and not t.startswith('-') : 
                a=val(mm.group(1)); b=val(mm.group(3)); return a+b if mm.group(2)=='+' else a-b
            if t.startswith('<'): return val(t[1:])&0xff
            if t.startswith('>'): return (val(t[1:])>>8)&0xff
            if t.startswith('^'): return val(t[1:])>>16
            if t.startswith('$'): return int(t[1:],16)
            if re.match(r'^-?\d+$',t): return int(t)
            if t in syms: return syms[t]
            if final: raise KeyError(t)
            return org
        for ln in src.split('\n'):
            s=ln.split(';')[0].strip()
            if not s: continue
            if s.endswith(':'): syms[s[:-1]]=org+len(out); continue
            if s in('.m8','.m16'): m=int(s=='.m8'); continue
            if s in('.x8','.x16'): x=int(s=='.x8'); continue
            if s[:3] in('.db','.dw','.dl'):
                n={'b':1,'w':2,'l':3}[s[2]]
                for t in s[3:].split(','): out+=(val(t)&((1<<8*n)-1)).to_bytes(n,'little')
                continue
            p=s.split(None,1); mn=p[0].upper(); a=p[1].replace(' ','') if len(p)>1 else ''; force=None
            if mn.endswith('.L'): force='l'; mn=mn[:-2]
            if mn.endswith('.W'): force='w'; mn=mn[:-2]
            pc=org+len(out)
            def emit(md,v=0,n=0): out.append(OPS[(mn,md)]); out.extend((v&((1<<8*n)-1)).to_bytes(n,'little'))
            if a=='': emit('imp' if (mn,'imp') in OPS else 'acc'); continue
            if a=='A': emit('acc'); continue
            if a[0]=='#':
                v=val(a[1:])
                if (mn,'immM') in OPS: emit('immM',v,1 if m else 2)
                elif (mn,'immX') in OPS: emit('immX',v,1 if x else 2)
                else:
                    emit('imm8',v,1)
                    if mn=='SEP': m|=v>>5&1; x|=v>>4&1
                    if mn=='REP': m&=~(v>>5)&1; x&=~(v>>4)&1
                continue
            if (mn,'rel') in OPS:
                d=val(a)-(pc+2)
                if final and not -128<=d<=127: raise ValueError('branch range '+ln)
                emit('rel',d,1); continue
            if (mn,'rell') in OPS: emit('rell',val(a)-(pc+3),2); continue
            if mn in('JSL','JML') and a[0]!='[': emit('long',val(a),3); continue
            idx=''
            if a.endswith(',X') : idx='x'; a=a[:-2]
            elif a.endswith(',Y') : idx='y'; a=a[:-2]
            elif a.endswith(',S') : idx='s'; a=a[:-2]
            if a[0]=='[': 
                v=val(a[1:-1]); emit('dpily' if idx=='y' else 'dpil',v,1); continue
            if a[0]=='(':
                if a.endswith(',X)'): v=val(a[1:-3]); emit('absxi' if mn in('JMP','JSR') else 'dpxi',v,2 if mn in('JMP','JSR') else 1); continue
                v=val(a[1:-1]); 
                if mn=='JMP': emit('absi',v,2)
                else: emit('dpiy' if idx=='y' else 'dpi',v,1)
                continue
            v=val(a); islab=not a.startswith('$')
            size='l' if force=='l' or (a.startswith('$') and len(a)==7) else 'w' if force=='w' or islab or len(a)>3 else 'd'
            if idx=='s': emit('sr',v,1); continue
            md={'d':'dp','w':'abs','l':'long'}[size]+idx
            emit(md,v,{'d':1,'w':2,'l':3}[size])
    return bytes(out),syms
