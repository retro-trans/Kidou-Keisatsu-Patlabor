"""Preview the ending and staff roll: start a new game, then send the main loop to its end-of-game handler with case number n (21 = cleared).
ending.py rom n shots gap outdir"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import emu
rom,n,k,gap,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
ex='''local done=false
emu.addMemoryCallback(function() if ARM and not done then done=true; emu.write(0x1f19,%d,emu.memType.snesWorkRam); local s=emu.getState(); s["cpu.pc"]=0x8085; emu.setState(s) end end, emu.callbackType.exec,0x808049,0x808049)'''%n
st=[("wait",300),("press","start",8,120),("lua","ARM=true"),("press","start",8,120),("press","a",8,120)]
for i in range(9): st+=[("press","a",4,150)]
st=st[:4]+st[4:]
for i in range(k): st+=[("press","a",4,gap),("shot","s%03d"%i)]
print(emu.run(st,out,rom=rom,extra=ex,timeout=580))
