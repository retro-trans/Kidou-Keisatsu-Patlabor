-- log first hits of chosen CPU addresses: set WATCH={...} before
local f=io.open(OUT.."/watch.txt","w"); local c={}
local fr=0; emu.addEventCallback(function() fr=fr+1 end, emu.eventType.endFrame)
for _,a in ipairs(WATCH) do emu.addMemoryCallback(function(x) c[a]=(c[a] or 0)+1; if c[a]<=4 then local s=emu.getState(); f:write(string.format("%d %06X a%04X x%04X y%04X db%02X sp%04X\n",fr,a,s["cpu.a"],s["cpu.x"],s["cpu.y"],s["cpu.dbr"],s["cpu.sp"])); f:flush() end end, emu.callbackType.exec,a,a) end
