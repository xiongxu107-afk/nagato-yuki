local G = GLOBAL
local toggle = AddAction("NAGATO_TOGGLE_PARKA_HOOD", "戴上／放下帽兜", function(act)
    local item = act.invobject
    return item ~= nil and item.components.inventoryitem.owner == act.doer
        and item.ToggleHood ~= nil and item:ToggleHood()
end)
-- Use a short native gesture before applying the head-slot change.
AddStategraphState("wilson", G.State {
    name = "nagato_adjust_hood", tags = { "doing", "busy" },
    onenter = function(inst)
        inst.components.locomotor:Stop()
        inst.AnimState:PlayAnimation("emoteXL_waving1")
        inst.sg:SetTimeout(.45)
    end,
    timeline = { G.TimeEvent(.3, function(inst) inst:PerformBufferedAction() end) },
    ontimeout = function(inst) inst.sg:GoToState("idle") end,
    onexit = function(inst) inst:ClearBufferedAction() end,
})
AddStategraphActionHandler("wilson", G.ActionHandler(toggle, "nagato_adjust_hood"))
AddStategraphActionHandler("wilson_client", G.ActionHandler(toggle, "doshortaction"))
toggle.priority = 3
AddComponentAction("INVENTORY", "equippable", function(inst, doer, actions, right)
    if right and inst.prefab == "nagato_green_parka"
        and doer.prefab == "nagato_yuki" and not doer:HasTag("playerghost")
        and inst.replica.equippable:IsEquipped() then
        actions[#actions + 1] = toggle
    end
end)
