"""Scene preview: start a new game but replace the prologue ($82) by scene n (hex). scene.py rom n shots gap outdir [nopress]
Scene number = $1F31, read by the player routine $82:F157. $82 prologue, $83 ending + staff roll, $84-$88 attract, $89/$8A before the last two cases."""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import emu
def scene(rom,n,k,gap,out,press=True):
    ex='''local d=false
emu.addMemoryCallback(function() if not d and emu.read(0x1f31,emu.memType.snesWorkRam)==0x82 then d=true; emu.write(0x1f31,%d,emu.memType.snesWorkRam) end end, emu.callbackType.exec,0x82f157,0x82f157)'''%n
    st=[("wait",300),("press","start",8,120),("press","start",8,120),("press","a",8,120)]
    for i in range(k): st+=[("press","a",4,gap) if press else ("wait",gap),("shot","s%03d"%i)]
    return emu.run(st,out,rom=rom,extra=ex,timeout=580)
if __name__=="__main__":
    print(scene(sys.argv[1],int(sys.argv[2],16),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5],len(sys.argv)<7))
