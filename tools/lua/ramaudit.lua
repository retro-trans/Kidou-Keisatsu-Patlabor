-- which low-WRAM bytes are ever read or written through any bank (OUT/ram.txt)
local R,W={}, {}
local function reg(b,hi) local base=b*65536
  emu.addMemoryCallback(function(a) W[a&0x1fff]=true end, emu.callbackType.write,base+0x1000,base+0x1fff)
  emu.addMemoryCallback(function(a) R[a&0x1fff]=true end, emu.callbackType.read,base+0x1000,base+0x1fff) end
for b=0,0x3f do reg(b); reg(b+0x80) end
reg(0x7e)
local n=0
emu.addEventCallback(function() n=n+1; if n%100==0 then local f=io.open(OUT.."/ram.txt","w"); for a=0,0x1FFF do f:write((W[a] and "W" or ".")..(R[a] and "R" or ".").."\n") end; f:close() end end, emu.eventType.endFrame)
