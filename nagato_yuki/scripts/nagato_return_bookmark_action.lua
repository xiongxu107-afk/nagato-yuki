local G = GLOBAL
local BOOKMARK = "nagato_return_bookmark"
local BOOKCASE = "nagato_literature_bookcase"
local RETURN_STATE = "nagato_hold_return_bookmark"
local HOLD_TIME = 2.5
local BIND_DISTANCE = 2

local function IsNagato(doer)
    return doer ~= nil and doer.prefab == "nagato_yuki" and not doer:HasTag("playerghost")
end

local function OwnsBookmark(doer, item)
    return IsNagato(doer) and item ~= nil and item:IsValid() and item.prefab == BOOKMARK
        and item.components.inventoryitem:GetGrandOwner() == doer
end

local function FindUnboundBookmark(inventory)
    return inventory:FindItem(function(item)
        return item.prefab == BOOKMARK and not item._marked:value()
    end)
end

local function BindBookmark(act)
    local doer, item, anchor = act.doer, act.invobject, act.target
    if item == nil and IsNagato(doer) then
        item = FindUnboundBookmark(doer.components.inventory)
    end
    if not OwnsBookmark(doer, item) or anchor == nil or not anchor:IsValid()
        or anchor.prefab ~= BOOKCASE or not doer:IsNear(anchor, BIND_DISTANCE + .5) then
        return false
    end
    item:BindReturnAnchor(anchor)
    doer.components.talker:Say("记住了。")
    return true
end

local function GetLandingPoint(doer, anchor)
    local origin = anchor:GetPosition()
    local x, y, z = doer.Transform:GetWorldPosition()
    local map = G.TheWorld.Map
    local function CanLand(point)
        return map:IsPassableAtPoint(point.x, point.y, point.z)
            and map:GetPlatformAtPoint(point.x, point.z) == nil
            and not map:IsGroundTargetBlocked(point)
            and G.IsTeleportingPermittedFromPointToPoint(x, y, z, point.x, point.y, point.z)
    end
    for _, radius in G.ipairs({ 1.4, 2.2 }) do
        local offset = G.FindWalkableOffset(origin, 0, radius, 12, false, false, CanLand)
        if offset ~= nil then
            return origin + offset
        end
    end
end

local function ReturnToBookcase(act)
    local doer, item = act.doer, act.invobject
    if not OwnsBookmark(doer, item) or doer.sg.currentstate.name ~= "dolongaction"
        or doer.components.health:IsDead() or doer.components.rider:IsRiding()
        or doer:HasTag("steeringboat") or doer:HasTag("rotatingboat") then
        return false
    end
    if not item._marked:value() then
        return false, "UNBOUND"
    end
    local anchor = item:GetReturnAnchor()
    if anchor == nil then
        return false, "MISSING"
    end
    local destination = GetLandingPoint(doer, anchor)
    if destination == nil then
        return false, "BLOCKED"
    end
    local departure = G.SpawnPrefab("wortox_portal_jumpin_fx")
    departure.Transform:SetPosition(doer.Transform:GetWorldPosition())
    doer.Physics:Teleport(destination:Get())
    doer:SnapCamera()
    local arrival = G.SpawnPrefab("wortox_portal_jumpout_fx")
    arrival.Transform:SetPosition(destination:Get())
    doer.components.talker:Say("回来了。")
    local pages = G.SpawnPrefab("book_fx")
    if pages ~= nil then pages.Transform:SetPosition(destination:Get()) end
    item:Remove()
    return true
end

local bind = AddAction("NAGATO_BIND_RETURN_BOOKMARK", "绑定归还书签", BindBookmark)
bind.rmb = true
bind.distance = BIND_DISTANCE
bind.priority = 2
bind.invalid_hold_action = true

local recall = AddAction("NAGATO_RETURN_BOOKMARK", "捏住归还书签", ReturnToBookcase)
recall.rmb = true
recall.priority = 2
recall.actionmeter = true
recall.invalid_hold_action = true

local failures = {
    UNBOUND = "先留下坐标。",
    MISSING = "坐标已丢失。",
    BLOCKED = "那里无法到达。",
}
G.STRINGS.CHARACTERS.GENERIC.ACTIONFAIL.NAGATO_RETURN_BOOKMARK = failures
G.STRINGS.CHARACTERS.NAGATO_YUKI.ACTIONFAIL.NAGATO_RETURN_BOOKMARK = failures

AddComponentAction("USEITEM", "inventoryitem", function(inst, doer, target, actions)
    if inst.prefab == BOOKMARK and IsNagato(doer) and target ~= nil and target.prefab == BOOKCASE then
        actions[#actions + 1] = bind
    end
end)

AddComponentAction("SCENE", "inspectable", function(inst, doer, actions, right)
    if right and inst.prefab == BOOKCASE and IsNagato(doer)
        and doer.replica.inventory ~= nil and FindUnboundBookmark(doer.replica.inventory) ~= nil then
        actions[#actions + 1] = bind
    end
end)

AddComponentAction("INVENTORY", "inventoryitem", function(inst, doer, actions, right)
    if right and inst.prefab == BOOKMARK and IsNagato(doer)
        and inst.replica.inventoryitem ~= nil and inst.replica.inventoryitem:IsGrandOwner(doer) then
        actions[#actions + 1] = recall
    end
end)

AddStategraphState("wilson", G.State {
    name = RETURN_STATE,
    onenter = function(inst)
        inst.sg:GoToState("dolongaction", HOLD_TIME)
        inst.components.talker:Say("坐标确认。")
        local progress = 0
        local effect = inst:DoPeriodicTask(.7, function(player)
            progress = progress + 1
            local pages = G.SpawnPrefab("book_fx")
            if pages ~= nil then
                pages.Transform:SetPosition(player.Transform:GetWorldPosition())
                pages.AnimState:SetMultColour(.65, .5, 1, .25 + progress * .15)
            end
        end)
        local function OnAttacked(player)
            player.sg:GoToState("idle")
        end
        local function StopWatching(player)
            if player.sg.currentstate.name ~= "dolongaction" then
                effect:Cancel()
                player:RemoveEventCallback("attacked", OnAttacked)
                player:RemoveEventCallback("newstate", StopWatching)
            end
        end
        inst:ListenForEvent("attacked", OnAttacked)
        inst:ListenForEvent("newstate", StopWatching)
    end,
})
AddStategraphActionHandler("wilson", G.ActionHandler(bind, "doshortaction"))
AddStategraphActionHandler("wilson_client", G.ActionHandler(bind, "doshortaction"))
AddStategraphActionHandler("wilson", G.ActionHandler(recall, RETURN_STATE))
AddStategraphActionHandler("wilson_client", G.ActionHandler(recall, "dolongaction"))
