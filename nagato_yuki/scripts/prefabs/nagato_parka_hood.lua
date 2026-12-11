local BUILD = "nagato_green_parka"

local function OnEquip(inst, owner)
    local inventory = owner.components.inventory
    local coat = inventory ~= nil and inventory:GetEquippedItem(EQUIPSLOTS.BODY) or nil
    if coat == nil or coat.prefab ~= BUILD then
        inst:DoTaskInTime(0, inst.Remove)
        return
    end
    owner.AnimState:OverrideSymbol("headbase", BUILD, "headbase")
    owner.AnimState:OverrideSymbol("headbase_hat", BUILD, "headbase_hat")
    owner.AnimState:OverrideSymbol("torso", BUILD, "torso_hood_up")
end

local function OnUnequip(inst, owner)
    owner.AnimState:ClearOverrideSymbol("headbase")
    owner.AnimState:ClearOverrideSymbol("headbase_hat")
    local inventory = owner.components.inventory
    local coat = inventory ~= nil and inventory:GetEquippedItem(EQUIPSLOTS.BODY) or nil
    if coat ~= nil and coat.prefab == BUILD then
        owner.AnimState:OverrideSymbol("torso", BUILD, "torso")
    end
    inst:DoTaskInTime(0, inst.Remove)
end

local function fn()
    local inst = CreateEntity()
    inst.entity:AddTransform()
    inst.entity:AddAnimState()
    inst.entity:AddNetwork()
    MakeInventoryPhysics(inst)
    inst.AnimState:SetBank("armor_sweatervest")
    inst.AnimState:SetBuild(BUILD)
    inst.AnimState:PlayAnimation("anim")
    inst.persists = false
    inst.entity:SetPristine()
    if not TheWorld.ismastersim then return inst end
    inst:AddComponent("inspectable")
    inst:AddComponent("inventoryitem")
    inst.components.inventoryitem.atlasname = "images/inventoryimages/" .. BUILD .. ".xml"
    inst.components.inventoryitem.imagename = BUILD
    inst.components.inventoryitem:SetOnDroppedFn(function(item) item:Remove() end)
    inst:AddComponent("equippable")
    inst.components.equippable.equipslot = EQUIPSLOTS.HEAD
    inst.components.equippable.restrictedtag = "nagato_outfit_user"
    inst.components.equippable:SetOnEquip(OnEquip)
    inst.components.equippable:SetOnUnequip(OnUnequip)
    inst:AddComponent("insulator")
    inst.components.insulator:SetInsulation(120)
    return inst
end

return Prefab("nagato_parka_hood", fn, {
    Asset("ANIM", "anim/armor_sweatervest.zip"),
    Asset("ANIM", "anim/" .. BUILD .. ".zip"),
    Asset("ATLAS", "images/inventoryimages/" .. BUILD .. ".xml"),
    Asset("IMAGE", "images/inventoryimages/" .. BUILD .. ".tex"),
})
