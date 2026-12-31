-- Debug warp for Dengeki Gakuen RPG: Cross of Venus (NDS / CX9J).
-- Boots cold, waits for Main::main to initialize GameData (m_GD_SceneStack[0] == "Menu_Logo"),
-- then warps directly into any chapter, map, battle, menu, shop, library, novel, zukan, minigame or ending.
--
-- Usage:
--   python -X utf8 "$SKILL/scripts/emu.py" rom/dengeki.nds --out work/qa/warp \
--     --script tools/debug/warp.lua --var "SCENE='ch01'" --frames 900 --sheet
--
-- Options (--var NAME=1):
--   GOD=1   Keep party HP/EP topped up in GameData
--   NOENC=1 Disable random battles (m_GD_Debug_BattleSwitch = 0)
--   FAST=1  Fast message speed (m_GD_Message_Speed = 2) + max money/coins
--   PLAYER={c1,..,c8}  the player's name as keyboard codes, set at the warp (name plates: status, party, skills)
--
-- SCENE_FLAG / SCENE_VAL (passed by scene_states.py regen):
--   0x0001 = active GameData.scene_GetCurrentSystem() 16-bit string hash == SCENE_VAL
--   0x0002 = active system is Talk or Walk AND GameData.m_GD_chapterID == SCENE_VAL
--   0x0003 = active system is Walk AND GameData.m_GD_mapID == SCENE_VAL
--   0x0004 = Battle.pack active (GetRandomBattle interned in ISCRIPT string table)
--   0x0005 = active system is Walk (used by --sav-cases to prove a loaded save reached the field)
--   >= 0x02000000 = raw ARM9 RAM byte memory.readbyte(SCENE_FLAG) == SCENE_VAL

local function u32(a) return memory.readdword(a) end
local function u16(a) return memory.readword(a) end
local function u8(a) return memory.readbyte(a) end
local function w32(a, v) memory.writedword(a, v) end
local function w16(a, v) memory.writeword(a, v) end
local function w8(a, v) memory.writebyte(a, v) end

-- Fixed ARM9 static addresses for ISCRIPT VM tables (verified on CX9J):
local ADDR_GLOBAL_VAL = 0x020f3b10  -- Handle -> GlobalValue array (8-byte (type, val) slots)
local ADDR_OBJ_TABLE  = 0x027e0074  -- DTCM object handle table [obj_id * 4]
local ADDR_ARR_TABLE  = 0x020be26c  -- Array handle table [arr_id * 4]
local ADDR_ARR_LEN    = 0x020bea6c  -- Array length table [arr_id * 4]
local ADDR_STR_POOL   = 0x020bdc68  -- Handle -> StringPool
local ADDR_STR_BUCK   = 0x020c0504  -- String hash bucket handle table [bucket * 4]
local ADDR_STR_REF    = 0x020c1508  -- String hash bucket refcount handle table [bucket * 4]
local ADDR_STR_CAP    = 0x020c250c  -- String hash bucket capacity table [bucket * 4]

-- GameData field indices (Base has 1 field: 0=m_B_globalValue; GameData fields start at 1)
local GD_MAP_ID         = 1
local GD_AREA_ID        = 2
local GD_CHAPTER_ID     = 3
local GD_FLAGS          = 14
local GD_ITEM_FLAG      = 15
local GD_KITYOU_FLAG    = 16
local GD_CARD_ZUKAN     = 17
local GD_CHAR_ZUKAN     = 18
local GD_EVENT_ZUKAN    = 19
local GD_BOOK_ZUKAN     = 20
local GD_CLEAR_CHAPTER  = 21
local GD_SPECIAL_BOOK   = 28
local GD_PARTY_MONEY    = 32
local GD_PARTY_GOLD     = 33
local GD_PARTY_PP       = 37
local GD_PARTY_STATUS   = 38
local GD_MSG_SPEED      = 48
local GD_CUSTOM_KEY     = 43
local GD_SCENE_STACK    = 66
local GD_SCENE_SP       = 67
local GD_DEBUG_BATTLE   = 82

local function hptr(addr)
  local h = u32(addr)
  if h < 0x02000000 or h >= 0x02800000 then return 0 end
  local p = u32(h)
  if p < 0x02000000 or p >= 0x02800000 then return 0 end
  return p
end

local function str_hash(s)
  local sum = 0
  for i = 1, #s do sum = sum + string.byte(s, i) end
  return sum % 65536
end

local function read_str(val)
  local spool = hptr(ADDR_STR_POOL)
  if spool == 0 then return nil, 0 end
  local b = math.floor(val / 65536)
  local idx = val % 65536
  if b < 1 or b > 1024 then return nil, 0 end
  local bptr = hptr(ADDR_STR_BUCK + b * 4)
  if bptr == 0 then return nil, 0 end
  local off = u32(bptr + idx * 4)
  if off == 0 then return nil, 0 end
  local hdr = spool + 12 + off
  local blen = u16(hdr)
  local h16 = u16(hdr + 2)
  local t = {}
  for i = 0, math.min(blen, 64) - 1 do
    local c = u8(hdr + 4 + i)
    if c == 0 then break end
    t[#t + 1] = string.char(c)
  end
  return table.concat(t), h16
end

local function find_str_id(s)
  local spool = hptr(ADDR_STR_POOL)
  if spool == 0 then return nil end
  local sum = str_hash(s)
  local b = (sum % 1024) + 1
  local cap = u32(ADDR_STR_CAP + b * 4)
  if cap == 0 then return nil end
  local bptr = hptr(ADDR_STR_BUCK + b * 4)
  if bptr == 0 then return nil end
  for i = 0, cap - 1 do
    local off = u32(bptr + i * 4)
    if off ~= 0 then
      local hdr = spool + 12 + off
      if u16(hdr) == #s then
        local eq = true
        for k = 1, #s do
          if u8(hdr + 4 + k - 1) ~= string.byte(s, k) then eq = false; break end
        end
        if eq then return b * 65536 + i end
      end
    end
  end
  return nil
end

local function intern_str(s)
  local spool = hptr(ADDR_STR_POOL)
  if spool == 0 then return nil, "no spool" end
  local sum = str_hash(s)
  local b = (sum % 1024) + 1
  local cap = u32(ADDR_STR_CAP + b * 4)
  if cap == 0 then return nil, "empty bucket " .. b end
  local bptr = hptr(ADDR_STR_BUCK + b * 4)
  local refptr = hptr(ADDR_STR_REF + b * 4)
  if bptr == 0 or refptr == 0 then return nil, "null bucket ptr" end
  local free_idx = nil
  for i = 0, cap - 1 do
    local off = u32(bptr + i * 4)
    if off == 0 then
      if not free_idx then free_idx = i end
    else
      local hdr = spool + 12 + off
      if u16(hdr) == #s then
        local eq = true
        for k = 1, #s do
          if u8(hdr + 4 + k - 1) ~= string.byte(s, k) then eq = false; break end
        end
        if eq then return b * 65536 + i, "existing" end
      end
    end
  end
  if not free_idx then return nil, "bucket full" end
  local off = u32(spool + 4)
  local ch = u32(spool + 8 + off)
  if (ch % 2) ~= 0 then return nil, string.format("spool busy 0x%x", off) end
  local next_off = math.floor(ch / 256)
  local need = math.floor((#s + 1 + 4 + 4 + 3) / 4) * 4
  local new_free = off + need
  w32(spool + 8 + new_free, next_off * 256)
  w32(spool + 8 + off, new_free * 256 + 0x15)
  w32(spool + 4, new_free)
  local hdr = spool + 12 + off
  w16(hdr, #s)
  w16(hdr + 2, sum)
  for k = 1, #s do w8(hdr + 4 + k - 1, string.byte(s, k)) end
  w8(hdr + 4 + #s, 0)
  w32(bptr + free_idx * 4, off)
  w32(refptr + free_idx * 4, 10)
  return b * 65536 + free_idx, "interned"
end

local function get_gd_fields()
  local gv = hptr(ADDR_GLOBAL_VAL)
  if gv == 0 then return 0 end
  if u32(gv + 2 * 8) ~= 3 then return 0 end
  local gd_id = u32(gv + 2 * 8 + 4)
  local gd = hptr(ADDR_OBJ_TABLE + gd_id * 4)
  if gd == 0 then return 0 end
  return hptr(gd + 0x54)
end

local function gd_int(fields, idx)
  return u32(fields + idx * 8 + 4)
end

local function set_gd_int(fields, idx, val)
  w32(fields + idx * 8, 0)
  w32(fields + idx * 8 + 4, val)
end

local function fill_gd_arr(fields, idx, val)
  if u32(fields + idx * 8) ~= 2 then return end
  local aid = u32(fields + idx * 8 + 4)
  local aptr = hptr(ADDR_ARR_TABLE + aid * 4)
  local alen = u32(ADDR_ARR_LEN + aid * 4)
  if aptr == 0 or alen == 0 or alen > 256 then return end
  for i = 0, alen - 1 do
    w32(aptr + i * 8, 0)
    w32(aptr + i * 8 + 4, val)
  end
end

local function set_gd_flag_bit(fields, bit)
  if u32(fields + GD_FLAGS * 8) ~= 2 then return end
  local aid = u32(fields + GD_FLAGS * 8 + 4)
  local aptr = hptr(ADDR_ARR_TABLE + aid * 4)
  local alen = u32(ADDR_ARR_LEN + aid * 4)
  local wi = math.floor(bit / 32)
  if aptr == 0 or wi >= alen then return end
  local cur = u32(aptr + wi * 8 + 4)
  local mask = 2 ^ (bit % 32)
  if math.floor(cur / mask) % 2 == 0 then
    w32(aptr + wi * 8 + 4, cur + mask)
  end
end

-- Instant RAM unlock of all Zukan, Bookshelf, Short Novels, Items, Money, Coins (0 frames!)
local function unlock_all(fields)
  fill_gd_arr(fields, GD_ITEM_FLAG, 5)
  fill_gd_arr(fields, GD_KITYOU_FLAG, 0xFFFFFFFF)
  fill_gd_arr(fields, GD_CARD_ZUKAN, 0xFFFFFFFF)
  fill_gd_arr(fields, GD_CHAR_ZUKAN, 0xFFFFFFFF)
  fill_gd_arr(fields, GD_EVENT_ZUKAN, 0xFFFFFFFF)
  set_gd_int(fields, GD_BOOK_ZUKAN, 0xFFFFFFFF)
  set_gd_int(fields, GD_CLEAR_CHAPTER, 16)
  set_gd_int(fields, GD_SPECIAL_BOOK, 3)
  set_gd_int(fields, GD_PARTY_MONEY, 50000)
  set_gd_int(fields, GD_PARTY_GOLD, 5000)
  for _, bit in ipairs({2045, 2046, 2047, 2102, 2103, 2104, 2105, 2106,
                        2117, 2118, 2119, 2120, 2121, 2122, 2123, 2124}) do
    set_gd_flag_bit(fields, bit)
  end
end

local function get_scene_info(fields)
  local sp = gd_int(fields, GD_SCENE_SP)
  if sp < 1 or sp > 16 then return nil, 0, nil end
  local stack_id = gd_int(fields, GD_SCENE_STACK)
  local sarr = hptr(ADDR_ARR_TABLE + stack_id * 4)
  if sarr == 0 then return nil, 0, nil end
  local top = (sp - 1) * 4
  local s_sys, h_sys = read_str(u32(sarr + (top + 0) * 8 + 4))
  local s_ev = read_str(u32(sarr + (top + 1) * 8 + 4))
  return s_sys, h_sys, s_ev, sarr, top
end

local function set_scene_stack(fields, sys_name, ev_name, ev_int)
  local stack_id = gd_int(fields, GD_SCENE_STACK)
  local sarr = hptr(ADDR_ARR_TABLE + stack_id * 4)
  if sarr == 0 then return false, "no stack" end
  local sid, h1 = intern_str(sys_name)
  if not sid then return false, "sys " .. tostring(h1) end
  w32(sarr + 0, 1); w32(sarr + 4, sid)
  if ev_int ~= nil then
    w32(sarr + 8, 0); w32(sarr + 12, ev_int)
  else
    local eid, h2 = intern_str(ev_name or sys_name)
    if not eid then return false, "ev " .. tostring(h2) end
    w32(sarr + 8, 1); w32(sarr + 12, eid)
  end
  set_gd_int(fields, GD_SCENE_SP, 1)
  return true
end

local function bump_str_ref(val, delta)
  local b = math.floor(val / 65536)
  local idx = val % 65536
  if b < 1 or b > 1024 then return end
  local refptr = hptr(ADDR_STR_REF + b * 4)
  if refptr == 0 then return end
  w32(refptr + idx * 4, u32(refptr + idx * 4) + (delta or 10))
end

local function has_live_obj_hash(want_h16)
  for id = 1, 511 do
    local obj = hptr(ADDR_OBJ_TABLE + id * 4)
    if obj ~= 0 and u32(obj) == 0x020ab430 then
      local cid = u32(obj + 0x0c)
      local _, h16 = read_str(cid)
      if h16 == want_h16 then return true end
    end
  end
  return false
end

local function set_scene_hop(fields, target_sys, target_ev, cur_sys, cur_ev)
  local stack_id = gd_int(fields, GD_SCENE_STACK)
  local sarr = hptr(ADDR_ARR_TABLE + stack_id * 4)
  if sarr == 0 then return false, "no stack" end
  local tsid, e1 = intern_str(target_sys)
  if not tsid then return false, "tsys " .. tostring(e1) end
  local teid, e2 = intern_str(target_ev or target_sys)
  if not teid then return false, "tev " .. tostring(e2) end
  local csid = find_str_id(cur_sys)
  local ceid = find_str_id(cur_ev or cur_sys)
  if not csid or not ceid then return false, "cur not found" end
  -- Keep strings pinned across packClose so Main::main can open the target pack cleanly
  bump_str_ref(tsid, 10)
  bump_str_ref(teid, 10)
  bump_str_ref(csid, 10)
  bump_str_ref(ceid, 10)
  -- slot 0 = target, slot 1 = current, SP = 2 -> exiting current calls scene_Return() -> Main runs target!
  w32(sarr + 0, 1); w32(sarr + 4, tsid)
  w32(sarr + 8, 1); w32(sarr + 12, teid)
  w32(sarr + 32, 1); w32(sarr + 36, csid)
  w32(sarr + 40, 1); w32(sarr + 44, ceid)
  set_gd_int(fields, GD_SCENE_SP, 2)
  return true
end
local function tap(key, times, gap)
  times = times or 1
  gap = gap or 10
  for _ = 1, times do
    L.press(key, 4)
    L.press("-", gap)
  end
end

local function wait(frames)
  L.press("-", frames)
end

-- Navigate DebugMenu (starts at page 0, row 0) once Main_Debug.pack is loaded
local function queue_debug_pick(page, row)
  wait(140)
  if page > 0 then tap("right", page, 10) end
  if row > 0 then tap("down", row, 10) end
  tap("a", 1, 30)
end

local function queue_chapter(page, row)
  queue_debug_pick(0, 3) -- ChapterSelectStart
  wait(40)
  if page <= 8 then
    if page > 0 then tap("right", page, 10) end
  else
    tap("left", 17 - page, 10)
  end
  if row > 0 then tap("down", row, 10) end
  tap("a", 1, 30)
end

local function queue_map(page, row)
  queue_debug_pick(0, 2) -- MAPSelectStart
  wait(40)
  if page > 0 then tap("right", page, 10) end
  if row > 0 then tap("down", row, 10) end
  tap("a", 1, 30)
end

-- PROJECT 2: Scene table
local SCENES = {
  -- === Title, boot, config, save/load, flow screens ===
  title          = { boot = "Menu_Title" },
  title_menu     = { boot = "Menu_Title", queue = function() wait(90); tap("a", 1, 40) end },
  name_entry     = { boot = "Menu_Title", queue = function() wait(90); tap("a", 1, 70); tap("a", 1, 40) end },
  load_screen    = { boot = "Menu_Title", queue = function() wait(90); tap("a", 1, 70); tap("down", 1, 16); tap("a", 1, 40) end },
  env_config     = { boot = "Menu_Title", queue = function() wait(90); tap("a", 1, 70); tap("down", 2, 16); tap("a", 1, 40) end },
  key_config     = { boot = "Menu_Title", queue = function() wait(90); tap("a", 1, 70); tap("down", 2, 16); tap("a", 1, 70); tap("down", 5, 14); tap("right", 1, 16); tap("a", 1, 40) end },
  gameover       = { boot = "Menu_GameOver" },
  to_be_continue = { boot = "Menu_ToBeContinue" },
  levelup        = { boot = "Menu_Levelup", setup = function(f) set_gd_int(f, GD_PARTY_PP, 10) end },
  ending         = { boot = "DebugMenu", queue = function() queue_debug_pick(1, 0) end },
  debug_menu     = { boot = "DebugMenu" },

  -- === Pause menu & every submenu (from school map with full unlocks) ===
  pause_menu     = { boot = "DebugMenu", setup = unlock_all, queue = function() queue_map(0, 0); wait(160); tap("x", 1, 40) end },
  menu_item      = { boot = "DebugMenu", setup = unlock_all, queue = function() queue_map(0, 0); wait(160); tap("x", 1, 60); tap("a", 1, 40) end },
  menu_formation = { boot = "DebugMenu", setup = unlock_all, queue = function() queue_map(0, 0); wait(160); tap("x", 1, 60); tap("down", 1, 16); tap("a", 1, 40) end },
  menu_waza      = { boot = "DebugMenu", setup = unlock_all, queue = function() queue_map(0, 0); wait(160); tap("x", 1, 60); tap("down", 2, 16); tap("a", 1, 45); tap("a", 1, 40) end },
  menu_status    = { boot = "DebugMenu", setup = unlock_all, queue = function() queue_map(0, 0); wait(160); tap("x", 1, 60); tap("down", 3, 16); tap("a", 1, 45); tap("a", 1, 40) end },
  menu_option    = { boot = "Menu_Option", setup = unlock_all },
  save_screen    = { boot = "DebugMenu", setup = unlock_all, queue = function() queue_map(0, 0); wait(160); tap("x", 1, 60); tap("right", 1, 16); tap("down", 1, 16); tap("a", 1, 40) end },
  card_menu      = { boot = "DebugMenu", setup = unlock_all, queue = function() queue_debug_pick(2, 3) end },

  -- === School hub: Library, Bookshelf, Short Novels, Tutorials, Shops, Casino, Minigames ===
  library        = { boot = "DebugMenu", setup = unlock_all, queue = function() queue_debug_pick(1, 2) end },
  bookshelf      = { boot = "DebugMenu", setup = unlock_all, queue = function() queue_debug_pick(1, 2); wait(120); tap("down", 1, 16); tap("a", 1, 40) end },
  tanpen_select  = { boot = "Menu_EnvSetting", setup = unlock_all, hop_slot0_intern = "Gakuen_TanpenSelect", queue = function() wait(90); tap("b", 1, 40) end },
  novel_reader   = { boot = "Gakuen_Tanpen", ev_int = 0, setup = unlock_all },
  novel_menu     = { boot = "Gakuen_Tanpen", ev_int = 0, setup = unlock_all, queue = function() wait(150); tap("right", 1, 40) end },
  tutorials      = { boot = "DebugMenu", setup = unlock_all, queue = function() queue_debug_pick(1, 2); wait(120); tap("a", 1, 60); tap("down", 1, 16); tap("a", 1, 90); tap("a", 1, 40) end },
  tutorials_dir  = { boot = "Gakuen_Tutorial", setup = unlock_all },
  shop_item      = { boot = "DebugMenu", setup = unlock_all, queue = function() queue_debug_pick(3, 0) end },
  shop_card      = { boot = "DebugMenu", setup = unlock_all, queue = function() queue_debug_pick(3, 1) end },
  casino         = { boot = "DebugMenu", setup = unlock_all, queue = function() queue_debug_pick(2, 4) end },
  minigame_1     = { boot = "DebugMenu", setup = unlock_all, queue = function() queue_debug_pick(2, 0) end },
  minigame_2     = { boot = "DebugMenu", setup = unlock_all, queue = function() queue_debug_pick(2, 1) end },
  minigame_3     = { boot = "DebugMenu", setup = unlock_all, queue = function() queue_debug_pick(2, 2) end },

  -- === All 4 Zukan screens (unlocked + opening an entry!) ===
  zukan_book     = { boot = "DebugMenu", setup = unlock_all, queue = function() queue_debug_pick(1, 2); wait(120); tap("down", 2, 16); tap("a", 1, 60); tap("a", 1, 100); tap("a", 1, 40) end },
  zukan_char     = { boot = "DebugMenu", setup = unlock_all, queue = function() queue_debug_pick(1, 2); wait(120); tap("down", 2, 16); tap("a", 1, 60); tap("down", 1, 16); tap("a", 1, 100); tap("a", 1, 40) end },
  zukan_card     = { boot = "DebugMenu", setup = unlock_all, queue = function() queue_debug_pick(1, 2); wait(120); tap("down", 2, 16); tap("a", 1, 60); tap("down", 2, 16); tap("a", 1, 100); tap("a", 1, 40) end },
  zukan_event    = { boot = "DebugMenu", setup = unlock_all, queue = function() queue_debug_pick(1, 2); wait(120); tap("down", 2, 16); tap("a", 1, 60); tap("down", 3, 16); tap("a", 1, 100); tap("a", 1, 40) end },

  -- === Battles ===
  battle_select  = { boot = "DebugMenu", queue = function() queue_debug_pick(0, 4) end },
  battle_normal  = { boot = "DebugMenu", queue = function() queue_debug_pick(0, 4); wait(45); tap("start", 1, 40) end },
  battle_boss    = { boot = "DebugMenu", queue = function() queue_debug_pick(0, 4); wait(45); tap("down", 2, 10); tap("right", 3, 10); tap("start", 1, 40) end },

  -- === Maps (field) ===
  map_school     = { boot = "DebugMenu", queue = function() queue_map(0, 0) end },
  map_ch01       = { boot = "DebugMenu", queue = function() queue_map(0, 1) end },
  map_ch07       = { boot = "DebugMenu", queue = function() queue_map(1, 2) end },
  movie_viewer   = { boot = "DebugMenu", queue = function() queue_debug_pick(1, 1) end },

  -- === All 16 Main Chapters + 3 S-Chapters ===
  ch01           = { boot = "DebugMenu", queue = function() queue_chapter(0, 0) end },
  ch02           = { boot = "DebugMenu", queue = function() queue_chapter(1, 0) end },
  ch03           = { boot = "DebugMenu", queue = function() queue_chapter(2, 0) end },
  ch04           = { boot = "DebugMenu", queue = function() queue_chapter(3, 0) end },
  ch05           = { boot = "DebugMenu", queue = function() queue_chapter(4, 0) end },
  ch06           = { boot = "DebugMenu", queue = function() queue_chapter(5, 0) end },
  ch07           = { boot = "DebugMenu", queue = function() queue_chapter(6, 0) end },
  ch08           = { boot = "DebugMenu", queue = function() queue_chapter(7, 0) end },
  ch09           = { boot = "DebugMenu", queue = function() queue_chapter(8, 0) end },
  ch10           = { boot = "DebugMenu", queue = function() queue_chapter(9, 0) end },
  ch11           = { boot = "DebugMenu", queue = function() queue_chapter(10, 0) end },
  ch12           = { boot = "DebugMenu", queue = function() queue_chapter(11, 0) end },
  ch13           = { boot = "DebugMenu", queue = function() queue_chapter(12, 0) end },
  ch14           = { boot = "DebugMenu", queue = function() queue_chapter(13, 0) end },
  ch15           = { boot = "DebugMenu", queue = function() queue_chapter(14, 0) end },
  ch16           = { boot = "DebugMenu", queue = function() queue_chapter(15, 0) end },
  ch_s1_spice    = { boot = "DebugMenu", queue = function() queue_chapter(16, 0) end },
  ch_s2_baccano  = { boot = "DebugMenu", queue = function() queue_chapter(16, 1) end },
  ch_s3_inukami  = { boot = "DebugMenu", queue = function() queue_chapter(16, 2) end },
}

-- PROJECT 4: Opt-in cheats
local function cheats(fields)
  if fields == 0 then return end
  if NOENC then set_gd_int(fields, GD_DEBUG_BATTLE, 0) end
  if FAST then
    set_gd_int(fields, GD_MSG_SPEED, 2)
    set_gd_int(fields, GD_PARTY_MONEY, 999999)
    set_gd_int(fields, GD_PARTY_GOLD, 99999)
  end
  if GOD then
    local st_id = gd_int(fields, GD_PARTY_STATUS)
    local st_arr = hptr(ADDR_ARR_TABLE + st_id * 4)
    local st_len = u32(ADDR_ARR_LEN + st_id * 4)
    if st_arr ~= 0 and st_len > 0 and st_len <= 16 then
      for i = 0, st_len - 1 do
        if u32(st_arr + i * 8) == 3 then
          local ch_obj = hptr(ADDR_OBJ_TABLE + u32(st_arr + i * 8 + 4) * 4)
          if ch_obj ~= 0 then
            local cf = hptr(ch_obj + 0x54)
            if cf ~= 0 then
              local mhp = u32(cf + 4 * 8 + 4)
              local mep = u32(cf + 5 * 8 + 4)
              if mhp > 0 and mhp < 100000 then w32(cf + 2 * 8 + 4, mhp) end
              if mep > 0 and mep < 100000 then w32(cf + 3 * 8 + 4, mep) end
            end
          end
        end
      end
    end
  end
end

local function check_flag(fields)
  if not SCENE_FLAG then return false end
  if SCENE_FLAG >= 0x02000000 then
    return u8(SCENE_FLAG) == SCENE_VAL
  end
  if SCENE_FLAG == 0x0004 then
    return find_str_id("GetRandomBattle") ~= nil
  end
  if fields == 0 then return false end
  local sys, h16 = get_scene_info(fields)
  if not sys then return false end
  if SCENE_FLAG == 0x0001 then
    return h16 == SCENE_VAL
  elseif SCENE_FLAG == 0x0002 then
    return (sys == "Talk" or sys == "Walk") and gd_int(fields, GD_CHAPTER_ID) == SCENE_VAL
  elseif SCENE_FLAG == 0x0003 then
    return sys == "Walk" and gd_int(fields, GD_MAP_ID) == SCENE_VAL
  elseif SCENE_FLAG == 0x0005 then
    return sys == "Walk"
  elseif SCENE_FLAG == 0x0006 then
    return sys == "Menu_EnvSetting" and gd_int(fields, GD_CUSTOM_KEY) == SCENE_VAL
  elseif SCENE_FLAG == 0x0007 then
    return has_live_obj_hash(SCENE_VAL)
  end
  return false
end

local warped = SCENE == nil or SCENE == ""
local queued = warped
local hopped = warped
if not warped and not SCENES[SCENE] then error("warp.lua: no scene " .. tostring(SCENE)) end
local last = nil

L.on_frame(function(n)
  local fields = get_gd_fields()
  cheats(fields)
  if not warped and fields ~= 0 then
    local sys = get_scene_info(fields)
    if sys == "Menu_Logo" then
      local sc = SCENES[SCENE]
      if sc.setup then sc.setup(fields) end
      if PARTY then
        set_gd_int(fields, 36, 0x7ff)
      end
      if PLAYER then
        local aid = gd_int(fields, 27) -- m_GD_PlayerNameCode
        local aptr = hptr(ADDR_ARR_TABLE + aid * 4)
        if aptr == 0 or u32(ADDR_ARR_LEN + aid * 4) < #PLAYER then error("warp.lua: no name array") end
        for i, code in ipairs(PLAYER) do set_gd_int(aptr, i - 1, code) end
      end
      local ok, err = set_scene_stack(fields, sc.boot, sc.ev or sc.boot, sc.ev_int)
      if not ok then error("warp.lua: set_scene_stack(" .. sc.boot .. ") failed: " .. tostring(err)) end
      if not sc.queue then queued = true end
      if not sc.hop_slot0 and not sc.hop_tanpen and not sc.hop_slot0_intern then hopped = true end
      warped = true
      L.log("WARP " .. SCENE .. " -> " .. sc.boot .. " frame " .. n)
    end
  end
  if warped and not queued then
    local sc = SCENES[SCENE]
    local ready = true
    if sc.boot == "DebugMenu" then
      ready = find_str_id("ChapterSelectStart") ~= nil
    elseif sc.boot == "Menu_Title" then
      ready = find_str_id("Menu_EnvSetting") ~= nil
    end
    if ready then
      sc.queue()
      queued = true
      L.log("QUEUE " .. SCENE .. " frame " .. n)
    end
  end
  -- Optional extensions follow the scene's normal input queue.
  if warped and queued and EXTRA then
    for count, key in EXTRA:gmatch("(%d+)%s+([%w%-]+)") do
      L.press(key, tonumber(count))
    end
    EXTRA = nil
  end
  -- Chapter 7 password door helper: once on Map007_00 (after MAPSelectStart), set flags 700, 750, 753
  -- so Map007_01::Initialize registers PASSWORD at (8, 22), then teleport to (9, 22) facing left.
  if CH7_DOOR and fields ~= 0 then
    local sys = get_scene_info(fields)
    if sys == "Walk" and gd_int(fields, GD_MAP_ID) == 7 and gd_int(fields, GD_AREA_ID) == 0 and not ch7_flags_set then
      set_gd_flag_bit(fields, 700)
      set_gd_flag_bit(fields, 750)
      set_gd_flag_bit(fields, 753)
      ch7_flags_set = true
      L.log("CH7_FLAGS_SET frame " .. n)
    end
    if sys == "Walk" and gd_int(fields, GD_MAP_ID) == 7 and gd_int(fields, GD_AREA_ID) == 1 and not ch7_teleported then
      set_gd_int(fields, 4, 8)
      set_gd_int(fields, 5, 22)
      set_gd_int(fields, 6, 1)
      set_gd_int(fields, 7, 8*16)
      set_gd_int(fields, 8, 22*16)
      ch7_teleported = true
      L.log("CH7_DOOR_TELEPORT frame " .. n)
    end
  end
  -- Ten-byte CardStatus records observed before/after buying two cards.
  if CARDS and n == 200 then
    local ids = GROW and {1, 301, 302, 303, 304, 305, 306, 307, 308} or {201, 301, 1, 2, 3, 4, 5}
    for i, id in ipairs(ids) do
      local p = 0x020c3f44 + (i-1)*10
      w16(p, id)
      w16(p+4, 0x401)
    end
  end
  -- Map000_04 tests 2044/2047 for Youko. Flag 490 skips her introduction.
  if YOUKO and n == 470 then
    for _, bit in ipairs({2044, 2047, 490}) do set_gd_flag_bit(fields, bit) end
  end
  if YOUKO and n > 600 and gd_int(fields,4)==36 and gd_int(fields,5)==36 then
    set_gd_int(fields,4,48)
    set_gd_int(fields,5,20)
    set_gd_int(fields,6,0)
    set_gd_int(fields,7,48*16)
    set_gd_int(fields,8,20*16)
  end
  if warped and queued and not hopped and fields ~= 0 then
    local sc = SCENES[SCENE]
    if sc.hop_slot0_intern then
      if find_str_id("Menu_EnvSetting") ~= nil then
        local ok, err = set_scene_hop(fields, sc.hop_slot0_intern, sc.hop_slot0_intern, sc.boot, sc.boot)
        if not ok and n % 100 == 0 then L.log("HOP_WAIT " .. err) end
        if ok then
          hopped = true
          L.log("HOP_INTERN " .. sc.hop_slot0_intern .. " frame " .. n)
        end
      end
    elseif sc.hop_tanpen then
      local tsid = find_str_id("Gakuen_TanpenSelect")
      local csid = find_str_id("Gakuen_Tanpen")
      if tsid and csid then
        local stack_id = gd_int(fields, GD_SCENE_STACK)
        local sarr = hptr(ADDR_ARR_TABLE + stack_id * 4)
        if sarr ~= 0 then
          bump_str_ref(tsid, 10)
          bump_str_ref(csid, 10)
          w32(sarr + 0, 1); w32(sarr + 4, tsid)
          w32(sarr + 8, 1); w32(sarr + 12, tsid)
          w32(sarr + 32, 1); w32(sarr + 36, csid)
          w32(sarr + 40, 0); w32(sarr + 44, 0)
          set_gd_int(fields, GD_SCENE_SP, 2)
          hopped = true
          L.log("HOP_TANPEN Gakuen_TanpenSelect frame " .. n)
        end
      end
    elseif sc.hop_slot0 then
      local tsid = find_str_id(sc.hop_slot0)
      if tsid and gd_int(fields, GD_SCENE_SP) >= 2 then
        local stack_id = gd_int(fields, GD_SCENE_STACK)
        local sarr = hptr(ADDR_ARR_TABLE + stack_id * 4)
        if sarr ~= 0 then
          local teid = find_str_id(sc.hop_ev or sc.hop_slot0) or tsid
          bump_str_ref(tsid, 10)
          bump_str_ref(teid, 10)
          w32(sarr + 0, 1); w32(sarr + 4, tsid)
          w32(sarr + 8, 1); w32(sarr + 12, teid)
          if sc.hop_after then sc.hop_after() end
          hopped = true
          L.log("HOP_SLOT0 " .. sc.hop_slot0 .. " frame " .. n)
        end
      end
    end
  end
  if SCENE_FLAG then
    local ok = warped and check_flag(fields)
    if ok ~= last then
      local sys = fields ~= 0 and (get_scene_info(fields) or "-") or "-"
      L.log((ok and "SCENE_OK " or "SCENE_FAIL ") .. (SCENE or "-") .. " frame " .. n .. " sys=" .. sys)
      last = ok
    end
  end
end)

-- Force a drop at the start of the three-slot results loop (--debugger).
if DROP then
  L.on_exec(0x0207629c, function()
    local battle = u32(0x020f80ac)
    if battle >= 0x02000000 and battle < 0x023fff00 then
      w16(battle + 0x3c, DROP)
      L.log("DROP " .. DROP)
    end
  end)
end
