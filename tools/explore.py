import sys
sys.path.insert(0,'tools')
import emu
R='work/output/Patlabor_EN_0.1.0.sfc'
st=[("load","hq.mss"),("wait",90),("shot","0"),("press","right",4,30),("press","right",4,30),("press","a",4,60),("press","a",4,120),("shot","1"),("lua","emu.reset()"),("wait",400),("press","start",8,120),("press","start",8,120),("press","down",8,40),("press","a",8,200),("shot","3"),("press","a",8,400),("shot","4"),("press","a",8,200),("shot","5"),("press","a",8,200),("shot","6")]
print(emu.run(st,'work/emulator/shots/save2',rom=R,timeout=300))
