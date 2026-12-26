-- boot the game, take screenshots at intervals, exit
local out = os.getenv("PAT_OUT") or "."
local frame = 0
local shots = {300, 600, 900, 1200, 1800}
emu.addEventCallback(function()
  frame = frame + 1
  for _, f in ipairs(shots) do
    if frame == f then
      local png = emu.takeScreenshot()
      local fh = io.open(out .. "/boot_" .. f .. ".png", "wb")
      fh:write(png); fh:close()
    end
  end
  if frame > 1810 then emu.stop(0) end
end, emu.eventType.endFrame)
