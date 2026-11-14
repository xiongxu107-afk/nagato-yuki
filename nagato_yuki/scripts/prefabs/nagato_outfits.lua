local GROUND_BANK = "armor_sweatervest"
local BODY_SYMBOLS = { "torso", "torso_pelvis", "arm_upper", "arm_lower", "arm_upper_skin", "skirt" }
local CLOAK_SYMBOLS = { "torso", "torso_pelvis", "arm_upper", "arm_lower", "arm_upper_skin", "skirt", "guitar_cape_front" }
local HEAD_SYMBOLS = { "headbase" }
local STAR_BOLT = "nagato_star_bolt"
local STAR_ORB = "nagato_star_orb"
local STAFF_EFFECTS = { STAR_BOLT, STAR_ORB, "electrocute_fx", "electrichitsparks", "electrichitsparks_electricimmune" }

local function HasOutfit(attacker, slot, prefab)
    local inventory = attacker ~= nil and attacker.components.inventory or nil
    local item = inventory ~= nil and inventory:GetEquippedItem(slot) or nil
    return item ~= nil and item.prefab == prefab
end

local function StaffDamage(_, attacker)
    return HasOutfit(attacker, EQUIPSLOTS.HEAD, "nagato_witch_hat") and 44 or 34
end

local function ChooseStaffProjectile(inst, attacker)
    inst.components.weapon:SetProjectile(
        HasOutfit(attacker, EQUIPSLOTS.BODY, "nagato_witch_cloak") and STAR_ORB or STAR_BOLT
    )
end

local function OnStaffHit(_, attacker, target)
    if target == nil or not target:IsValid() then return end
    local _, size = GetCombatFxSize(target)
    if size == "large" or target:HasAnyTag("largecreature", "largecreaturecorpse", "large") then
        SpawnElectricHitSparks(attacker, target, true)
    else
        -- The bishop forces the normal electrocute reaction without chain hits.
        target:PushEventImmediate("electrocute", { attacker = attacker, stimuli = "electric", numforks = 0 })
    end
end

local function MakeOutfit(name, slot, symbols, stats)
    stats = stats or {}
    local atlas = "images/inventoryimages/" .. name .. ".xml"
    local held = slot == EQUIPSLOTS.HANDS
    local cloak = name == "nagato_witch_cloak"
    local bank = held and "walking_stick" or GROUND_BANK
    local assets = {
        Asset("ANIM", "anim/" .. bank .. ".zip"),
        Asset("ANIM", "anim/" .. name .. ".zip"),
        Asset("ATLAS", atlas),
        Asset("IMAGE", "images/inventoryimages/" .. name .. ".tex"),
    }
    if held then
        table.insert(assets, Asset("ANIM", "anim/" .. name .. "_profile.zip"))
    elseif cloak then
        table.insert(assets, Asset("ANIM", "anim/" .. name .. "_motion.zip"))
    end

    local function OnEquip(inst, owner)
        if held then
            local build = owner._nagato_cape_profile and name .. "_profile" or name
            owner.AnimState:OverrideSymbol("swap_object", build, "swap_walking_stick")
            owner.AnimState:Show("ARM_carry")
            owner.AnimState:Hide("ARM_normal")
            owner._nagato_holding_staff:set(true)
        else
            for _, symbol in ipairs(symbols) do
                owner.AnimState:OverrideSymbol(symbol, name, symbol)
            end
            if cloak then
                owner._nagato_wearing_cloak:set(true)
            end
        end
        if stats.wear_time ~= nil then
            inst.components.fueled:StartConsuming()
        end
    end

    local function OnUnequip(inst, owner)
        if held then
            owner._nagato_holding_staff:set(false)
            owner.AnimState:ClearOverrideSymbol("swap_object")
            owner.AnimState:Hide("ARM_carry")
            owner.AnimState:Show("ARM_normal")
        else
            for _, symbol in ipairs(symbols) do
                owner.AnimState:ClearOverrideSymbol(symbol)
            end
            if cloak then
                owner._nagato_wearing_cloak:set(false)
                owner._nagato_cape_sway = nil
                owner._nagato_cape_sample = nil
            end
        end
        if stats.wear_time ~= nil then
            inst.components.fueled:StopConsuming()
        end
    end

    local function fn()
        local inst = CreateEntity()
        inst.entity:AddTransform()
        inst.entity:AddAnimState()
        inst.entity:AddNetwork()

        MakeInventoryPhysics(inst)
        inst.AnimState:SetBank(bank)
        inst.AnimState:SetBuild(name)
        inst.AnimState:PlayAnimation(held and "idle" or "anim")
        MakeInventoryFloatable(inst, "small", 0.08, 0.8)
        if stats.rain ~= nil then
            inst:AddTag("waterproofer")
        end
        if held then
            inst:AddTag("weapon")
            inst:AddTag("rangedweapon")
        end

        inst.entity:SetPristine()
        if not TheWorld.ismastersim then
            return inst
        end

        inst:AddComponent("inspectable")
        inst:AddComponent("inventoryitem")
        inst.components.inventoryitem.atlasname = atlas
        inst.components.inventoryitem.imagename = name

        inst:AddComponent("equippable")
        inst.components.equippable.equipslot = slot
        inst.components.equippable.restrictedtag = "nagato_outfit_user"
        inst.components.equippable:SetOnEquip(OnEquip)
        inst.components.equippable:SetOnUnequip(OnUnequip)
        inst.components.equippable.dapperness = stats.dapperness or 0
        inst.components.equippable.walkspeedmult = stats.walkspeed

        if held then
            inst:AddComponent("weapon")
            local weapon = inst.components.weapon
            weapon:SetDamage(StaffDamage)
            weapon:SetRange(8, 10)
            weapon:SetProjectile(STAR_BOLT)
            weapon:SetOnProjectileLaunch(ChooseStaffProjectile)
            weapon:SetOnAttack(OnStaffHit)
        end

        if stats.insulation ~= nil then
            inst:AddComponent("insulator")
            inst.components.insulator:SetInsulation(stats.insulation)
            if stats.summer then
                inst.components.insulator:SetSummer()
            end
        end
        if stats.rain ~= nil then
            inst:AddComponent("waterproofer")
            inst.components.waterproofer:SetEffectiveness(stats.rain)
        end
        if stats.absorption ~= nil then
            inst:AddComponent("armor")
            inst.components.armor:InitIndestructible(stats.absorption)
        end

        if stats.wear_time ~= nil then
            inst:AddComponent("fueled")
            inst.components.fueled.fueltype = FUELTYPE.USAGE
            inst.components.fueled:InitializeFuelLevel(stats.wear_time)
            inst.components.fueled:SetDepletedFn(inst.Remove)
            inst.components.equippable:SetOnEquipToModel(function(item)
                item.components.fueled:StopConsuming()
            end)
        end

        MakeHauntableLaunch(inst)
        return inst
    end

    return Prefab(name, fn, assets, held and STAFF_EFFECTS or nil)
end

return MakeOutfit("nagato_winter_coat", EQUIPSLOTS.BODY, BODY_SYMBOLS, {
        insulation = 120, dapperness = TUNING.DAPPERNESS_TINY, wear_time = TUNING.SWEATERVEST_PERISHTIME,
    }),
    MakeOutfit("nagato_witch_cloak", EQUIPSLOTS.BODY, CLOAK_SYMBOLS, {
        insulation = 60, summer = true, dapperness = TUNING.DAPPERNESS_MED,
    }),
    MakeOutfit("nagato_witch_hat", EQUIPSLOTS.HEAD, HEAD_SYMBOLS, {
        insulation = 30, summer = true, rain = 0.6, dapperness = TUNING.DAPPERNESS_MED,
    }),
    MakeOutfit("nagato_glasses", EQUIPSLOTS.HEAD, HEAD_SYMBOLS, {
        walkspeed = 1.1, absorption = 0.5,
    }),
    MakeOutfit("nagato_star_staff", EQUIPSLOTS.HANDS)


