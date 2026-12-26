"""Clean ending: end of case 1's epilogue (states/play_c1ep.mss), case counter set to the last case, and the scene before that case ($8A) replaced
by the ending ($83). The screen memory is then the same kind as after a real mission. ending2.py rom shots gap outdir [first shot kept]"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import emu
rom,k,gap,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; first=int(sys.argv[5]) if len(sys.argv)>5 else 0
ex='''emu.addMemoryCallback(function() if emu.read(0x1f31,emu.memType.snesWorkRam)==0x8a then emu.write(0x1f31,0x83,emu.memType.snesWorkRam) end end, emu.callbackType.exec,0x82f157,0x82f157)'''
st=[("load","play_c1ep.mss"),("wait",5)]+[("press","a",4,45)]*14+[("press","a",4,14),("poke","snesWorkRam",0x1f19,[20])]
for i in range(k):
    st+=[("press","a",4,gap)]
    if i>=first: st.append(("shot","s%03d"%i))
print(emu.run(st,out,rom=rom,extra=ex,timeout=580))
