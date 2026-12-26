-- sample CPU state every frame, keep the last 30 (OUT/pc.txt)
local L={}
emu.addEventCallback(function() local s=emu.getState(); L[#L+1]=string.format("%02X%04X a%04X x%04X y%04X sp%04X db%02X ps%s",s["cpu.k"],s["cpu.pc"],s["cpu.a"],s["cpu.x"],s["cpu.y"],s["cpu.sp"],s["cpu.dbr"],tostring(s["cpu.ps"])); if #L>30 then table.remove(L,1) end end, emu.eventType.endFrame)
FLUSHPC=function() local f=io.open(OUT.."/pc.txt","w"); f:write(table.concat(L,"\n")); f:close() end
