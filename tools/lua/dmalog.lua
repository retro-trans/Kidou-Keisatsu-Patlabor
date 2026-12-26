-- log every DMA to VRAM: frame, pc, vram byte address, source, size
local M=emu.memType.snesMemory
local fr=0; local lf=io.open(OUT.."/dma.txt","w"); local vma=0
emu.addEventCallback(function() fr=fr+1 end, emu.eventType.endFrame)
local function onw(f,lo,hi) for _,bk in ipairs({0,0x80,0x81,0x82,0x83,0x84}) do emu.addMemoryCallback(f,emu.callbackType.write,bk*65536+lo,bk*65536+hi) end end
onw(function(a,v) if a%2==0 then vma=(vma&0xff00)|v else vma=(vma&0xff)|(v<<8) end end,0x2116,0x2117)
local function b(a) return emu.read(a,M) end
onw(function(a,v)
  local s=emu.getState()
  for ch=0,7 do if (v>>ch)&1==1 then
    local r=0x4300+ch*16
    lf:write(string.format("%d pc%02X%04X ch%d bbad%02X vram%04X src%02X%04X len%04X\n",fr,s["cpu.k"],s["cpu.pc"],ch,b(r+1),(vma*2)&0xffff,b(r+4),b(r+3)*256+b(r+2),b(r+6)*256+b(r+5)))
  end end
  lf:flush()
end,0x420B,0x420B)
