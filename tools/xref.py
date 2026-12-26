"""Find absolute-address operand references (any 3-byte opcode + addr) in ROM. usage: xref.py ROM addr16hex [more...]"""
import sys
sys.path.insert(0,'tools')
from dis65816 import MODES,off2pc
rom=open(sys.argv[1],'rb').read()
for a in sys.argv[2:]:
    v=int(a,16); lo=v&0xff; hi=v>>8
    out=[]
    for i in range(1,len(rom)-1):
        if rom[i]==lo and rom[i+1]==hi:
            op=rom[i-1]; mn,mode=MODES[op]
            if mode in('abs','absx','absy','immX','immM') and mn not in('BRK',):
                out.append('%06X %s %s'%(off2pc(i-1),mn,mode))
    print(a,len(out)); print('  '+'\n  '.join(out[:60]))
