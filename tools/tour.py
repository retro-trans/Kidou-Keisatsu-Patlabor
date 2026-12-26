"""Play the opening of a case by poking the case number: tour.py rom case [presses] [every]
Starts from work/emulator/states/en_a.mss (prologue cutscene). Shots go to work/emulator/shots/tour_<case>."""
import sys,os,shutil
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import emu
def tour(rom,case,presses=110,every=3,start=54):
    out='work/emulator/shots/tour_%02d'%case; shutil.rmtree(out,ignore_errors=True)
    steps=[("load","en_a.mss"),("wait",5),("poke","snesWorkRam",0x1f19,[case])]
    for i in range(presses):
        steps+=[("press","a",4,45)]
        if i>=start and i%every==0: steps+=[("shot","t%03d"%i)]
    steps+=[("save","case%02d.mss"%case)]
    return emu.run(steps,out,rom=rom,timeout=580),out
if __name__=="__main__":
    print(tour(sys.argv[1],int(sys.argv[2]),*[int(x) for x in sys.argv[3:]]))
