"""Remake the savestates the check scripts start from (after a change of the renderer's RAM). Needs states/en_a.mss = a prologue line on screen,
about 55 A presses before the first case title. make_states.py rom [boot]. "boot" first remakes en_a.mss itself from power-on; do this for every new build, because a state saved in
mid-line holds a text address of the build it came from."""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import emu
R=sys.argv[1]
if "boot" in sys.argv:
    print(emu.run([("wait",240),("press","start",6,120),("press","start",6,120),("press","a",6,200),("press","a",4,60),("press","a",4,90),("wait",5)]+[("press","a",4,45)]*154+[("shot","en_a"),("save","en_a.mss"),("wait",2)],'work/emulator/shots/st',rom=R,timeout=100))
def one(a):
    n,c,k=a
    return n,emu.run([("load","en_a.mss"),("wait",5),("poke","snesWorkRam",0x1f19,[c])]+[("press","a",4,45)]*k+[("wait",110),("shot",n),("save",n+".mss"),("wait",2)],'work/emulator/shots/st',rom=R,timeout=300,name=n)
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(2) as ex: print(list(ex.map(one,(("talk",5,70),("hq",5,58)))))
