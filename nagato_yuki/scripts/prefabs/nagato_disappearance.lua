local book_boost = require("nagato_flower_tea_book_boost")
local BOOK = "nagato_disappearance"
local BOOKMARK = "nagato_bookmark"
local BOOK_SWAP = "nagato_disappearance_swap"

local function OnRead(inst, reader)
    local sanity = reader.components.sanity
    if sanity == nil then
        return false
    end
    sanity:DoDelta(33 * book_boost.GetMultiplier(reader))
    return true
end

local function MakePaperItem(name, bank, animation, configure)
    local atlas = "images/inventoryimages/" .. name .. ".xml"
    local assets = {
        Asset("ANIM", "anim/" .. bank .. ".zip"),
        Asset("ANIM", "anim/" .. name .. ".zip"),
        Asset("ATLAS", atlas),
        Asset("IMAGE", "images/inventoryimages/" .. name .. ".tex"),
    }
    local function fn()
        local inst = CreateEntity()
        inst.entity:AddTransform()
        inst.entity:AddAnimState()
        inst.entity:AddNetwork()

        MakeInventoryPhysics(inst)
        inst.AnimState:SetBank(bank)
        inst.AnimState:SetBuild(name)
        inst.AnimState:PlayAnimation(animation)
        MakeInventoryFloatable(inst, "med", nil, 0.75)
        if name == BOOK then
            inst:AddTag("book")
            inst:AddTag("bookcabinet_item")
        end
        inst.pickupsound = "paper"
        inst.entity:SetPristine()

        if not TheWorld.ismastersim then
            return inst
        end

        inst:AddComponent("inspectable")
        inst:AddComponent("inventoryitem")
        inst.components.inventoryitem.atlasname = atlas
        inst.components.inventoryitem.imagename = name
        MakeSmallBurnable(inst, TUNING.MED_BURNTIME)
        MakeSmallPropagator(inst)
        MakeHauntableLaunch(inst)
        configure(inst)
        return inst
    end

    local prefabs = name == BOOKMARK and { "wortox_portal_jumpin_fx", "wortox_portal_jumpout_fx" } or nil
    return Prefab(name, fn, assets, prefabs)
end

local function MakeReadable(inst)
    inst.swap_build = BOOK_SWAP
    inst.swap_prefix = "book_sleep"
    inst:AddComponent("book")
    inst.components.book:SetOnRead(OnRead)
    inst:AddComponent("finiteuses")
    inst.components.finiteuses:SetMaxUses(5)
    inst.components.finiteuses:SetUses(5)
    inst.components.finiteuses:SetOnFinished(inst.Remove)
end

local function OnBookmarkEquip(_, owner)
    owner.AnimState:OverrideSymbol("swap_object", BOOKMARK, "papyrus")
    owner.AnimState:Show("ARM_carry")
    owner.AnimState:Hide("ARM_normal")
end

local function OnBookmarkUnequip(_, owner)
    owner.AnimState:ClearOverrideSymbol("swap_object")
    owner.AnimState:Hide("ARM_carry")
    owner.AnimState:Show("ARM_normal")
end

local function MakeBookmark(inst)
    inst:AddComponent("stackable")
    inst.components.stackable.maxsize = 40
    inst:AddComponent("equippable")
    inst.components.equippable.equipslot = EQUIPSLOTS.HANDS
    inst.components.equippable.equipstack = true
    inst.components.equippable:SetOnEquip(OnBookmarkEquip)
    inst.components.equippable:SetOnUnequip(OnBookmarkUnequip)
end

return MakePaperItem(BOOK, "books", "book_sleep", MakeReadable),
    MakePaperItem(BOOKMARK, "papyrus", "idle", MakeBookmark)
