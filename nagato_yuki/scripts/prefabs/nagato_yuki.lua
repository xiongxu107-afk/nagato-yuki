local MakePlayerCharacter = require("prefabs/player_common")

local BASE_DAMAGE = 0.9
local THRESHOLD_DAMAGE = 1.5
local THRESHOLD_DURATION = 60
local THRESHOLD_SPACE = "nagato_threshold_space"
local CAGE_ENLIGHTENMENT = 10
local CAGE_CAST_RANGE = 8
local WINTER_COAT = "nagato_winter_coat"
local GREEN_PARKA = "nagato_green_parka"
local WITCH_CLOAK = "nagato_witch_cloak"
local CAPE_MOTION = "nagato_witch_cloak_motion"
local CAPE_SWAY_LEVELS = 6
local CAPE_HAND_SYMBOLS = { "hand", "arm_lower", "arm_lower_cuff" }
local STAR_STAFF = "nagato_star_staff"

local assets = {
    Asset("ANIM", "anim/nagato_yuki.zip"),
    Asset("ANIM", "anim/ghost_nagato_yuki_build.zip"),
    Asset("ANIM", "anim/swap_books.zip"),
}

local function GetCapeSway(inst)
    local anim = inst.AnimState
    local x, _, z = inst.Transform:GetWorldPosition()
    local time = GetTime()
    local sample = inst._nagato_cape_sample
    if sample == nil then
        inst._nagato_cape_sample = { x = x, z = z, time = time, speed = 0, lift = 0 }
        return 0
    end

    local dx, dz, dt = x - sample.x, z - sample.z, time - sample.time
    sample.x, sample.z, sample.time = x, z, time
    local distance = math.sqrt(dx * dx + dz * dz)
    if dt <= 0 or dt >= .3 or distance >= 2 then
        sample.speed, sample.lift = 0, 0
        return 0
    end
    sample.speed = sample.speed + (distance / dt - sample.speed) * (1 - math.exp(-dt / .10))

    -- Use rendered movement so terrain slows and other modifiers are reflected
    -- on both the controlling player and peers watching them run.
    local target = 0
    if anim:IsCurrentAnimation("run_loop") or anim:IsCurrentAnimation("run_pre") then
        local pace = math.min(sample.speed / TUNING.WILSON_RUN_SPEED, 1)
        local stride = anim:GetCurrentAnimationFrame()
        local flutter = .86 + .14 * math.sin(stride * math.pi / 4)
        target = CAPE_SWAY_LEVELS * pace * flutter
    end
    local response = target > sample.lift and .09 or .15
    sample.lift = sample.lift + (target - sample.lift) * (1 - math.exp(-dt / response))
    return math.floor(sample.lift + .5)
end

local function UpdateCapeAppearance(inst, facing)
    local side = facing == FACING_LEFT or facing == FACING_RIGHT
    local wearing_cloak = inst._nagato_wearing_cloak:value()
    local has_staff = inst._nagato_holding_staff:value()
    local cover_hands = side and wearing_cloak
    local staff_profile = cover_hands and has_staff
    -- A listen host can also send AnimState changes based on its camera.
    -- Reapply the local view on remote clients while the cloak is equipped.
    local reapply = wearing_cloak and not TheWorld.ismastersim
    if wearing_cloak then
        local sway = GetCapeSway(inst)
        if reapply or sway ~= (inst._nagato_cape_sway or 0) then
            inst._nagato_cape_sway = sway
            if sway == 0 then
                inst.AnimState:OverrideSymbol("torso", WITCH_CLOAK, "torso")
            else
                inst.AnimState:OverrideSymbol("torso", CAPE_MOTION, "cape_sway_" .. sway)
            end
        end
    else
        inst._nagato_cape_sway = nil
        inst._nagato_cape_sample = nil
    end
    if reapply or cover_hands ~= (inst._nagato_cape_profile or false) then
        inst._nagato_cape_profile = cover_hands
        for _, symbol in ipairs(CAPE_HAND_SYMBOLS) do
            if cover_hands then
                inst.AnimState:HideSymbol(symbol)
            else
                inst.AnimState:ShowSymbol(symbol)
            end
        end
    end

    if reapply or staff_profile ~= (inst._nagato_staff_profile or false) then
        inst._nagato_staff_profile = staff_profile
        if has_staff then
            local build = staff_profile and STAR_STAFF .. "_profile" or STAR_STAFF
            inst.AnimState:OverrideSymbol("swap_object", build, "swap_walking_stick")
        end
    end
end

local function common_postinit(inst)
    inst.AnimState:SetScale(1.08, 1.08, 1.08)
    inst.MiniMapEntity:SetIcon("nagato_yuki.tex")
    inst:AddTag("nagato_outfit_user")
    inst:AddTag("reader")
    inst:AddTag("bookbuilder")
    inst._threshold_active = net_bool(inst.GUID, "nagato.threshold_active")
    inst._nagato_wearing_cloak = net_bool(inst.GUID, "nagato.wearing_cloak")
    inst._nagato_holding_staff = net_bool(inst.GUID, "nagato.holding_staff")
    inst.UpdateCapeAppearance = UpdateCapeAppearance
    if not TheNet:IsDedicated() then
        inst:DoPeriodicTask(2 * FRAMES, function(player)
            local inventory = player.replica.inventory
            local body = inventory ~= nil and inventory:GetEquippedItem(EQUIPSLOTS.BODY) or nil
            if body ~= nil and body.prefab == GREEN_PARKA then
                local hat = inventory:GetEquippedItem(EQUIPSLOTS.HEAD)
                local base = hat ~= nil and hat.prefab == "nagato_parka_hood" and "torso_hood_up" or "torso"
                local running = player.AnimState:IsCurrentAnimation("run_loop")
                local symbol = running and base .. "_flutter_" .. (math.floor(GetTime() * 7) % 3 + 1) or base
                player.AnimState:OverrideSymbol("torso", GREEN_PARKA, symbol)
            end
        end)
    end
    if not TheNet:IsDedicated() then
        -- The rendered facing depends on this viewer's camera.
        inst:DoPeriodicTask(2 * FRAMES, function(player)
            player:UpdateCapeAppearance(player.AnimState:GetCurrentFacing())
        end)
    end
end

local function UpdateSkirtFacing(inst)
    local facing = inst.AnimState:GetCurrentFacing()
    local profile = facing == FACING_LEFT or facing == FACING_RIGHT
    local garment = inst.components.inventory:GetEquippedItem(EQUIPSLOTS.BODY)
    local wearing_parka = garment ~= nil and garment.prefab == GREEN_PARKA
    if inst._nagato_profile == profile and inst._nagato_body_item == garment then
        return
    end
    inst._nagato_profile = profile
    inst._nagato_body_item = garment

    local symbol = profile and "skirt_profile" or "skirt"
    if wearing_parka then
        inst.AnimState:OverrideSymbol("skirt", GREEN_PARKA, "skirt")
    elseif garment ~= nil and garment.prefab == WITCH_CLOAK then
        inst.AnimState:OverrideSymbol("skirt", WITCH_CLOAK, "skirt")
    elseif garment ~= nil and garment.prefab == WINTER_COAT then
        inst.AnimState:OverrideSymbol("skirt", WINTER_COAT, symbol)
    elseif profile then
        inst.AnimState:OverrideSymbol("skirt", "nagato_yuki", symbol)
    else
        inst.AnimState:ClearOverrideSymbol("skirt")
    end
end

local function SetThresholdSpace(inst, enabled)
    inst._threshold_active:set(enabled)
    inst._nagato_threshold_warned = nil
    local modifiers = inst.components.combat.externaldamagemultipliers
    if enabled then
        modifiers:SetModifier(inst, THRESHOLD_DAMAGE / BASE_DAMAGE, THRESHOLD_SPACE)
    else
        modifiers:RemoveModifier(inst, THRESHOLD_SPACE)
    end
    inst.components.sanity:EnableLunacy(enabled, THRESHOLD_SPACE)
end

local function ClearThresholdSpace(inst)
    if inst._threshold_overload ~= nil then
        inst._threshold_overload:Cancel()
        inst._threshold_overload = nil
    end
    inst.components.timer:StopTimer(THRESHOLD_SPACE)
    SetThresholdSpace(inst, false)
end

local function OverloadThresholdSpace(inst)
    ClearThresholdSpace(inst)
    local health = inst.components.health
    health:DoDelta(-health.currenthealth * 0.5, false, THRESHOLD_SPACE, true, nil, true)
    inst.components.talker:Say(GetString(inst, "ANNOUNCE_NAGATO_THRESHOLD_OVERLOAD"))
    if health:IsDead() or inst:HasTag("playerghost") then
        return
    end

    local shock = SpawnPrefab("shock_fx")
    local x, y, z = inst.Transform:GetWorldPosition()
    local angle = inst.Transform:GetRotation() * DEGREES
    shock.Transform:SetPosition(x + math.cos(angle), y, z - math.sin(angle))
    inst.sg:GoToState("knockback", { knocker = shock, radius = 2, strengthmult = .8 })
    shock.entity:SetParent(inst.entity)
    shock.entity:AddFollower()
    shock.Follower:FollowSymbol(inst.GUID, "torso", 0, 0, 0)

    local function OnKnockbackEnd(player, data)
        if data.statename == "knockback" then
            return
        end
        player:RemoveEventCallback("newstate", OnKnockbackEnd)
        if shock:IsValid() then
            shock:Remove()
        end
        if data.statename == "knockback_pst" then
            player:DoTaskInTime(0, function(landed)
                if not landed.components.health:IsDead() and landed.sg.currentstate.name == "knockback_pst" then
                    landed.sg:GoToState("electrocute", { duration = TUNING.ELECTROCUTE_SHORT_DURATION })
                end
            end)
        end
    end
    inst:ListenForEvent("newstate", OnKnockbackEnd)
end

local function CheckThresholdOverload(inst)
    local sanity = inst.components.sanity
    local capacity = sanity.max - sanity.max * sanity:GetPenaltyPercent()
    if inst._threshold_active:value() and sanity.current >= capacity * .85
        and not inst._nagato_threshold_warned then
        inst._nagato_threshold_warned = true
        inst.components.talker:Say(GetString(inst, "ANNOUNCE_NAGATO_THRESHOLD_WARNING"))
    end
    if inst._threshold_active:value() and inst._threshold_overload == nil and sanity.current >= capacity then
        -- Let the current sanity delta finish before changing its mode.
        inst._threshold_overload = inst:DoTaskInTime(0, function(player)
            player._threshold_overload = nil
            OverloadThresholdSpace(player)
        end)
    end
end

local function ActivateThresholdSpace(inst)
    local sanity = inst.components.sanity
    local cost = sanity.max * 0.5
    if sanity.current < cost or sanity.ignore or sanity.redirect ~= nil then
        inst.components.talker:Say(GetString(inst, "ANNOUNCE_NAGATO_THRESHOLD_LOW"))
        return
    end

    sanity:DoDelta(-cost)
    inst.components.timer:StartTimer(THRESHOLD_SPACE, THRESHOLD_DURATION)
    SetThresholdSpace(inst, true)
    CheckThresholdOverload(inst)
    inst.components.talker:Say(GetString(inst, "ANNOUNCE_NAGATO_THRESHOLD_START"))
end

local function CastShadowCage(inst, x, z)
    local sanity = inst.components.sanity
    if inst._threshold_overload ~= nil or sanity.ignore or sanity.redirect ~= nil then
        return
    end

    local map = TheWorld.Map
    if type(x) ~= "number" or type(z) ~= "number"
        or not (inst:GetDistanceSqToPoint(x, 0, z) <= CAGE_CAST_RANGE * CAGE_CAST_RANGE)
        or not map:IsPassableAtPoint(x, 0, z, true)
        or map:IsGroundTargetBlocked(Vector3(x, 0, z)) then
        inst.components.talker:Say(GetString(inst, "ANNOUNCE_NAGATO_CAGE_INVALID"))
        return
    end

    local spell = SpawnPrefab("shadow_pillar_spell")
    if spell == nil then
        return
    end
    spell.caster = inst
    local platform = map:GetPlatformAtPoint(x, z)
    if platform ~= nil then
        spell.entity:SetParent(platform.entity)
        spell.Transform:SetPosition(platform.entity:WorldToLocalSpace(x, 0, z))
    else
        spell.Transform:SetPosition(x, 0, z)
    end
    sanity:DoDelta(CAGE_ENLIGHTENMENT)
end

local function UseThresholdKey(inst, request_cage, x, z)
    local active = inst._threshold_active:value()
    if request_cage ~= active or inst:HasTag("playerghost") or inst.components.health:IsDead() then
        return
    end
    -- An old packet from either side of a transition must not become a different action.
    if active then
        CastShadowCage(inst, x, z)
    else
        ActivateThresholdSpace(inst)
    end
end

local function OnThresholdTimerDone(inst, data)
    if data.name == THRESHOLD_SPACE then
        if inst._threshold_overload ~= nil then
            OverloadThresholdSpace(inst)
        else
            ClearThresholdSpace(inst)
            inst.components.talker:Say(GetString(inst, "ANNOUNCE_NAGATO_THRESHOLD_END"))
        end
    end
end

local function CancelThresholdSpace(inst)
    local timer = inst.components.timer
    if timer:TimerExists(THRESHOLD_SPACE) then
        ClearThresholdSpace(inst)
    end
end

local function RestoreThresholdSpace(inst)
    -- The player timer component restores the remaining duration before OnLoad.
    if inst.components.timer:TimerExists(THRESHOLD_SPACE) then
        if inst:HasTag("playerghost") or inst.components.health:IsDead() then
            CancelThresholdSpace(inst)
        else
            SetThresholdSpace(inst, true)
            CheckThresholdOverload(inst)
        end
    end
end

local function master_postinit(inst)
    inst.soundsname = "willow"
    inst.components.health:SetMaxHealth(TUNING.NAGATO_YUKI_HEALTH)
    inst.components.hunger:SetMax(TUNING.NAGATO_YUKI_HUNGER)
    inst.components.sanity:SetMax(TUNING.NAGATO_YUKI_SANITY)
    inst.components.combat.damagemultiplier = BASE_DAMAGE
    inst:AddComponent("reader")
    inst:DoPeriodicTask(2 * FRAMES, UpdateSkirtFacing)
    inst:DoPeriodicTask(3, function(player)
        if player._threshold_active:value() and not player:HasTag("playerghost") then
            local fx = SpawnPrefab("book_fx")
            if fx ~= nil then
                fx.Transform:SetPosition(player.Transform:GetWorldPosition())
                fx.AnimState:SetMultColour(.65, .45, 1, .3)
                fx.Transform:SetScale(.6, .6, .6)
            end
        end
    end)
    inst.UseThresholdKey = UseThresholdKey
    inst.OnLoad = RestoreThresholdSpace
    inst:ListenForEvent("timerdone", OnThresholdTimerDone)
    inst:ListenForEvent("sanitydelta", CheckThresholdOverload)
    local function WeatherLine(player, key)
        if not player:HasTag("playerghost") and not player.components.health:IsDead()
            and GetTime() > (player._nagato_weather_after or 0) then
            player._nagato_weather_after = GetTime() + 120
            player.components.talker:Say(GetString(player, key))
        end
    end
    inst:WatchWorldState("issnowing", function(player, value)
        if value then WeatherLine(player, "ANNOUNCE_NAGATO_SNOW") end
    end)
    inst:WatchWorldState("israining", function(player, value)
        if value then WeatherLine(player, "ANNOUNCE_NAGATO_RAIN") end
    end)
    inst:ListenForEvent("death", CancelThresholdSpace)
    inst:ListenForEvent("ms_becameghost", CancelThresholdSpace)
end

return MakePlayerCharacter("nagato_yuki", { "shadow_pillar_spell", "shock_fx" }, assets, common_postinit, master_postinit)

