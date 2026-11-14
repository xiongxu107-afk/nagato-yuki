local NAME = "nagato_guitar"
local ATLAS = "images/inventoryimages/" .. NAME .. ".xml"
local assets = {
    Asset("ANIM", "anim/walking_stick.zip"),
    Asset("ANIM", "anim/" .. NAME .. ".zip"),
    Asset("ATLAS", ATLAS),
    Asset("IMAGE", "images/inventoryimages/" .. NAME .. ".tex"),
}

local PLANT_TAGS = { "tendable_farmplant" }
local EXCLUDE_TAGS = { "INLIMBO" }
local function TendPlants(inst, musician)
    local x, y, z = musician.Transform:GetWorldPosition()
    for _, plant in ipairs(TheSim:FindEntities(x, y, z, TUNING.PHONOGRAPH_TEND_RANGE, PLANT_TAGS, EXCLUDE_TAGS)) do
        local tendable = plant.components.farmplanttendable
        if tendable ~= nil then
            tendable:TendTo()
        end
    end
end

local function fn()
    local inst = CreateEntity()
    inst.entity:AddTransform()
    inst.entity:AddAnimState()
    inst.entity:AddNetwork()

    MakeInventoryPhysics(inst)
    MakeInventoryFloatable(inst, "med", 0.08, 0.8)
    inst.AnimState:SetBank("walking_stick")
    inst.AnimState:SetBuild(NAME)
    inst.AnimState:PlayAnimation("idle")
    inst.entity:SetPristine()

    if not TheWorld.ismastersim then
        return inst
    end

    inst:AddComponent("inspectable")
    inst:AddComponent("inventoryitem")
    inst.components.inventoryitem.atlasname = ATLAS
    inst.components.inventoryitem.imagename = NAME
    inst:AddComponent("instrument")
    inst.components.instrument:SetOnPlayedFn(TendPlants)
    MakeHauntableLaunch(inst)
    return inst
end

return Prefab(NAME, fn, assets)
