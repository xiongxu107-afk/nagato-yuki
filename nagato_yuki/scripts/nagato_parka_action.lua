local G = GLOBAL
local toggle = AddAction("NAGATO_TOGGLE_PARKA_HOOD", "戴上／放下帽兜", function(act)
    local item = act.invobject
    return item ~= nil and item.components.inventoryitem.owner == act.doer
        and item.ToggleHood ~= nil and item:ToggleHood()
end)
toggle.instant = true
toggle.priority = 3
AddComponentAction("INVENTORY", "equippable", function(inst, doer, actions, right)
    if right and inst.prefab == "nagato_green_parka"
        and doer.prefab == "nagato_yuki" and not doer:HasTag("playerghost")
        and inst.replica.equippable:IsEquipped() then
        actions[#actions + 1] = toggle
    end
end)
