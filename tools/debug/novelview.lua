-- Novel page coverage viewer for Dengeki Gakuen RPG: Cross of Venus (NDS / CX9J).
-- Hooks the English novel renderer (0x02043d08, r4 = NUL-terminated ASCII page string),
-- renders all supplied novel pages into the real page buffer, logs "TEXT <hex_id>",
-- and optionally shoots sample pages.
--
-- MUST be run with --debugger on DeSmuME.
-- Usage:
--   python -X utf8 tools/skill.py emu.py build/dengeki_en.nds --out work/qa/cover/novel_all \
--     --script tools/debug/warp.lua --script tools/debug/novelview.lua \
--     --var "SCENE='novel_reader'" --var "NOVEL_TSV='work/qa/novel_strings.tsv'" \
--     --frames 20000 --debugger

local function u32(a) return memory.readdword(a) end
local function w8(a, v) memory.writebyte(a, v) end

local PC_NOVEL_DRAW = 0x02043d08
local SCRATCH_ADDR  = 0x023F8000  -- high unused main RAM near 4MB top

local function from_hex(hex)
  local out = {}
  for pair in hex:gmatch("%x%x") do
    out[#out + 1] = string.char(tonumber(pair, 16))
  end
  return table.concat(out)
end

local items = {}
do
  local f = io.open(NOVEL_TSV, "r")
  if not f and ROOT then f = io.open(ROOT .. NOVEL_TSV, "r") end
  assert(f, "novelview.lua: cannot open " .. tostring(NOVEL_TSV))
  local idx = 0
  for line in f:lines() do
    line = line:gsub("\r$", "")
    if line ~= "" and line:sub(1, 1) ~= "#" then
      local id, hid, hex = line:match("^([^\t]+)\t(%x+)\t(%x+)$")
      if id and hid and hex then
        idx = idx + 1
        if (not FROM or idx >= FROM) and (not TO or idx <= TO) then
          items[#items + 1] = { id = id, hid = hid, bytes = from_hex(hex) }
        end
      end
    end
  end
  f:close()
  assert(#items > 0, "novelview.lua: no novel pages")
end

local cur = 1
local finished = false
local state_saved = false
local wait_after_draw = 0
local idle = 0

L.on_exec(PC_NOVEL_DRAW, function()
  if finished or cur > #items then return end
  local item = items[cur]
  local n = math.min(#item.bytes, 1020)
  for i = 1, n do w8(SCRATCH_ADDR + i - 1, string.byte(item.bytes, i)) end
  w8(SCRATCH_ADDR + n, 0)
  memory.setregister("arm9.r4", SCRATCH_ADDR)
  L.log("TEXT " .. item.hid)
  cur = cur + 1
  idle = 0
  wait_after_draw = 4
  if cur > #items then
    finished = true
    L.log("NOVELVIEW_DONE count=" .. #items)
  end
end)

L.on_frame(function(n)
  if finished then
    if wait_after_draw > 0 then
      wait_after_draw = wait_after_draw - 1
    else
      L.stop()
    end
    return
  end
  if not state_saved and cur > 1 and L.save_state then
    L.save_state("novel_loop.dst")
    state_saved = true
  end
  if cur > 1 then
    idle = idle + 1
    if idle == 8 then
      L.press("down", 4)
      L.press("-", 10)
    elseif idle >= 40 and state_saved and L.load_state then
      idle = 0
      L.load_state("novel_loop.dst")
    end
  end
end)
