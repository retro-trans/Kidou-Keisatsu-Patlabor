# -*- coding: utf-8 -*-
"""Shared helpers: ROM access, LoROM mapping, text codec for Kidou Keisatsu Patlabor (SFC)."""
import json,io,os
HERE=os.path.dirname(os.path.abspath(__file__))
ROOT=os.path.dirname(HERE)
ROM_PATH=os.path.join(ROOT,"Kidou Keisatsu Patlabor (Japan).sfc")
ROM_SHA1="a2bd5fdad41f4687b882c52c040226da0dfcf10e"
def load_rom(): return open(ROM_PATH,'rb').read()
def pc2off(a): return (((a>>16)&0x7f)<<15)|(a&0x7fff)
def off2pc(o): return 0x800000|((o>>15)<<16)|0x8000|(o&0x7fff)
CHARMAP={int(k,16):v for k,v in json.load(io.open(os.path.join(HERE,"charmap.json"),encoding="utf-8")).items()}
PAGE={0xFF:0x000,0xFA:0x100,0xF9:0x200}
def decode(data,pos,maxlen=4000,stop=(0xFB,)):
    """Decode text at pos until a stop byte. Returns (string, end_pos_after_terminator)."""
    out=[];i=pos
    while i<len(data) and i-pos<maxlen:
        b=data[i]
        if b in PAGE:
            g=PAGE[b]+data[i+1]; out.append(CHARMAP.get(g,'{%03X}'%g)); i+=2
        elif b==0xFC: out.append('\\n'); i+=1
        elif b==0xFE: out.append('{FE}'); i+=1
        elif b==0xF8: out.append('{F8}'); i+=1
        elif b==0xF7: out.append('{F7:%02X}'%data[i+1]); i+=2
        elif b in stop: i+=1; out.append('{END}'); break
        elif 0x300+b in CHARMAP: out.append(CHARMAP[0x300+b]); i+=1
        else: out.append('{%02X}'%b); i+=1
    return ''.join(out),i
