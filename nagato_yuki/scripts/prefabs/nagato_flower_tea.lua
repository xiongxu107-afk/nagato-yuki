local recipe = require("nagato_flower_tea_recipe")
local book_boost = require("nagato_flower_tea_book_boost")
local NAME = recipe.name
local ATLAS = "images/inventoryimages/" .. NAME .. ".xml"
local assets = {
    Asset("ANIM", "anim/cook_pot_food.zip"),
    Asset("ANIM", "anim/" .. NAME .. ".zip"),
    Asset("ATLAS", ATLAS),
    Asset("IMAGE", "images/inventoryimages/" .. NAME .. ".tex"),
}

local function fn()
    local inst = CreateEntity()
    inst.entity:AddTransform()
    inst.entity:AddAnimState()
    inst.entity:AddNetwork()

    MakeInventoryPhysics(inst)
    MakeInventoryFloatable(inst, "med", 0.05, 0.7)
    inst.AnimState:SetBank("cook_pot_food")
    inst.AnimState:SetBuild(NAME)
    inst.AnimState:OverrideSymbol("swap_food", NAME, recipe.overridesymbolname)
    inst.AnimState:PlayAnimation("idle")
    inst:AddTag("preparedfood")
    inst:AddTag("fooddrink")
    inst.entity:SetPristine()

    if not TheWorld.ismastersim then
        return inst
    end

    inst:AddComponent("edible")
    inst.components.edible.foodtype = recipe.foodtype
    inst.components.edible.hungervalue = recipe.hunger
    inst.components.edible.healthvalue = recipe.health
    inst.components.edible.sanityvalue = recipe.sanity
    inst.components.edible:SetOnEatenFn(book_boost.OnDrink)
    inst:AddComponent("inventoryitem")
    inst.components.inventoryitem.atlasname = ATLAS
    inst.components.inventoryitem.imagename = NAME
    inst:AddComponent("inspectable")
    inst:AddComponent("stackable")
    inst.components.stackable.maxsize = TUNING.STACK_SIZE_SMALLITEM
    inst:AddComponent("perishable")
    inst.components.perishable:SetPerishTime(recipe.perishtime)
    inst.components.perishable.onperishreplacement = "spoiled_food"
    inst.components.perishable:StartPerishing()
    MakeSmallBurnable(inst)
    MakeSmallPropagator(inst)
    MakeHauntableLaunchAndPerish(inst)
    return inst
end

return Prefab(NAME, fn, assets, { "spoiled_food" })
