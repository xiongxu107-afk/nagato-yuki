local G = GLOBAL
local GetMultiplier = G.require("nagato_flower_tea_book_boost").GetMultiplier
local TUNING = G.TUNING

local function Overlay(base, values)
    return G.setmetatable(values, { __index = base })
end

local function WithOverrides(fn, overrides, ...)
    local original = G.getfenv(fn)
    G.setfenv(fn, Overlay(original, overrides))
    local ok, success, reason = G.pcall(fn, ...)
    G.setfenv(fn, original)
    if not ok then
        G.error(success, 0)
    end
    return success, reason
end

local function RoundedCount(count, multiplier)
    return math.floor(count * multiplier + .5)
end

-- Run the native read callback once. Its sanity cost, durability and FX still
-- come from the book component, and the overrides are local to this read.
local function ScaleTuning(key, as_count)
    return function(onread, book, reader, multiplier)
        local value = as_count and RoundedCount(TUNING[key], multiplier) or TUNING[key] * multiplier
        return WithOverrides(onread, { TUNING = Overlay(TUNING, { [key] = value }) }, book, reader)
    end
end

local function ScaleSearchRange(onread, book, reader, multiplier)
    local sim = G.TheSim
    return WithOverrides(onread, {
        TheSim = {
            FindEntities = function(_, x, y, z, radius, ...)
                return sim:FindEntities(x, y, z, radius * multiplier, ...)
            end,
        },
    }, book, reader)
end

local function ReadBirdBook(onread, book, reader, multiplier)
    local sim, nearby = G.TheSim, 0
    return WithOverrides(onread, {
        TheSim = {
            FindEntities = function(_, ...)
                local birds = sim:FindEntities(...)
                nearby = #birds
                return birds
            end,
        },
        math = Overlay(math, {
            random = function(min, max)
                if min == nil then
                    return math.random()
                end
                local count = math.random(min, max)
                if not G.TheWorld.state.islunarhailing then
                    local native_bonus = nearby <= 10 and 10 or 0
                    -- Keep the native local population bound, even with the boost.
                    return math.min(RoundedCount(count + native_bonus, multiplier), 40 - nearby) - native_bonus
                end
                return RoundedCount(count, multiplier)
            end,
        }),
    }, book, reader)
end

local TENTACLE_BLOCKERS = { "INLIMBO", "FX" }

-- These two native spells hardcode the summon count inside the callback.
local function ReadTentacleBook(_, book, reader, multiplier)
    local center = reader:GetPosition()
    local positions = {}
    local map = G.TheWorld.Map
    for i = 1, RoundedCount(3, multiplier) do
        local offset = G.FindValidPositionByFan(math.random() * G.TWOPI, math.random(3, 8), 12, function(offset)
            local pos = center + offset
            return #G.TheSim:FindEntities(pos.x, 0, pos.z, 1, nil, TENTACLE_BLOCKERS) == 0
                and map:IsPassableAtPoint(pos:Get())
                and map:IsDeployPointClear(pos, nil, 1)
        end)
        if offset ~= nil then
            positions[#positions + 1] = center + offset
        end
    end
    if #positions == 0 then
        return false, "NOTENTACLEGROUND"
    end

    reader:StartThread(function()
        for _, pos in ipairs(positions) do
            local tentacle = G.SpawnPrefab("tentacle")
            tentacle.Transform:SetPosition(pos.x, 0, pos.z)
            tentacle.sg:GoToState("attack_pre")
            G.SpawnPrefab("splash_ocean").Transform:SetPosition(pos.x, 0, pos.z)
            G.ShakeAllCameras(G.CAMERASHAKE.FULL, .2, .02, .25, reader, 40)
            G.Sleep(.33)
        end
    end)
    return true
end

local function ReadLightningBook(_, book, reader, multiplier)
    local world = G.TheWorld
    if world.net == nil or world.net.components.weather == nil then
        return false
    end
    local center = reader:GetPosition()
    local last_strike = RoundedCount(17, multiplier) - 1
    reader:StartThread(function()
        for i = 0, last_strike do
            local radius = math.random(3, 15)
            local angle = i * 4 * G.PI / last_strike
            local pos = center + G.Vector3(radius * math.cos(angle), 0, radius * math.sin(angle))
            world:PushEvent("ms_sendlightningstrike", pos)
            G.Sleep(.3 + math.random() * .2)
        end
    end)
    return true
end

local function ReadWebBook(onread, book, reader, multiplier)
    local spawn = G.SpawnPrefab
    return WithOverrides(onread, {
        SpawnPrefab = function(name, ...)
            if name ~= "book_web_ground" then
                return spawn(name, ...)
            end
            local web_factory = G.Prefabs[name].fn
            local env = G.getfenv(web_factory)
            G.setfenv(web_factory, Overlay(env, {
                TUNING = Overlay(TUNING, { BOOK_WEB_GROUND_DURATION = TUNING.BOOK_WEB_GROUND_DURATION * multiplier }),
            }))
            local ok, web = G.pcall(spawn, name, ...)
            G.setfenv(web_factory, env)
            if not ok then
                G.error(web, 0)
            end
            return web
        end,
    }, book, reader)
end

local function ReadRainBook(onread, book, reader, multiplier)
    return WithOverrides(onread, { TILE_SCALE = G.TILE_SCALE * multiplier }, book, reader)
end

local boosts = {
    book_tentacles = ReadTentacleBook,
    book_birds = ReadBirdBook,
    book_brimstone = ReadLightningBook,
    book_sleep = ScaleSearchRange,
    book_gardening = ScaleSearchRange,
    book_horticulture = ScaleTuning("BOOK_GARDENING_MAX_TARGETS", true),
    book_horticulture_upgraded = ScaleTuning("BOOK_GARDENING_UPGRADED_MAX_TARGETS", true),
    book_silviculture = ScaleSearchRange,
    book_fish = ScaleTuning("BOOK_FISH_AMOUNT", true),
    book_fire = ScaleTuning("BOOK_FIRE_RADIUS"),
    book_web = ReadWebBook,
    book_temperature = ScaleTuning("BOOK_TEMPERATURE_RADIUS"),
    book_light = ScaleTuning("TOTAL_DAY_TIME"),
    book_light_upgraded = ScaleTuning("TOTAL_DAY_TIME"),
    book_rain = ReadRainBook,
    book_bees = ScaleTuning("BOOK_BEES_AMOUNT", true),
    book_research_station = ScaleTuning("BOOK_RESEARCH_STATION_RADIUS"),
}

for prefab, boost in pairs(boosts) do
    AddPrefabPostInit(prefab, function(inst)
        local book = inst.components.book
        if book == nil or book.onread == nil then
            return
        end
        local onread = book.onread
        book:SetOnRead(function(item, reader)
            local multiplier = GetMultiplier(reader)
            if multiplier == 1 then
                return onread(item, reader)
            end
            return boost(onread, item, reader, multiplier)
        end)
    end)
end
