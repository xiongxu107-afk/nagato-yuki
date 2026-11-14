local G = GLOBAL
local BOOKMARK = "nagato_bookmark"
local BLINK = G.ACTIONS.BLINK
local HANDS = G.EQUIPSLOTS.HANDS
local STAFF = "nagato_star_staff"

local function IsEquipped(inventory, slot, prefab)
    local item = inventory:GetEquippedItem(slot)
    return item ~= nil and item.prefab == prefab
end

local function CanUseBookmark(inventory, held)
    if inventory == nil or held == nil or inventory:GetEquippedItem(HANDS) ~= held then
        return false
    end
    return held.prefab == BOOKMARK or (
        held.prefab == STAFF
        and IsEquipped(inventory, G.EQUIPSLOTS.HEAD, "nagato_witch_hat")
        and IsEquipped(inventory, G.EQUIPSLOTS.BODY, "nagato_witch_cloak")
        and inventory:Has(BOOKMARK, 1)
    )
end

local function CanHopTo(doer, pos)
    if pos == nil or doer:HasTag("playerghost") or doer:HasTag("steeringboat")
        or doer:HasTag("rotatingboat") or (doer.replica.rider ~= nil and doer.replica.rider:IsRiding()) then
        return false
    end

    local x, y, z = doer.Transform:GetWorldPosition()
    local dx, dz = pos.x - x, pos.z - z
    local map = G.TheWorld.Map
    return dx * dx + dz * dz <= BLINK.distance * BLINK.distance
        and map:IsPassableAtPoint(pos.x, pos.y, pos.z)
        and not map:IsGroundTargetBlocked(pos)
        and G.IsTeleportingPermittedFromPointToPoint(x, y, z, pos.x, pos.y, pos.z)
end

local function StartBookmarkHop(action)
    local doer, held = action.doer, action.invobject
    local pos = action:GetActionPoint()
    if doer == nil or doer.sg == nil
        or doer.sg.currentstate.name ~= "portal_jumpin_pre"
        or not CanUseBookmark(doer.components.inventory, held) or not CanHopTo(doer, pos) then
        return false
    end

    doer.sg:GoToState("portal_jumpin", {
        dest = pos,
        nagato_hop_item = held,
        nagato_bookmark_point = action:GetDynamicActionPoint(),
    })
    return true
end

local hop = AddAction("NAGATO_BOOKMARK_HOP", "灵魂跳跃", StartBookmarkHop)
hop.rmb = true
hop.priority = BLINK.priority
hop.distance = BLINK.distance
hop.encumbered_valid = true
hop.invalid_hold_action = true

AddComponentAction("POINT", "inventoryitem", function(inst, doer, pos, actions, right)
    if right and (inst.prefab == BOOKMARK or inst.prefab == STAFF)
        and CanUseBookmark(doer.replica.inventory, inst) and CanHopTo(doer, pos) then
        actions[#actions + 1] = hop
    end
end)

AddStategraphActionHandler("wilson", G.ActionHandler(hop, "portal_jumpin_pre"))
AddStategraphActionHandler("wilson_client", G.ActionHandler(hop, "portal_jumpin_pre"))

AddStategraphPostInit("wilson", function(graph)
    local enter = graph.states.portal_jumpout.onenter
    graph.states.portal_jumpout.onenter = function(inst, data)
        if data ~= nil and data.nagato_hop_item ~= nil then
            -- Validate and spend at the teleport, in case the stack or landing
            -- point changed while the original takeoff animation was playing.
            local inventory = inst.components.inventory
            local point = data.nagato_bookmark_point
            local pos = point:GetPosition()
            local held = data.nagato_hop_item
            if CanUseBookmark(inventory, held) and CanHopTo(inst, pos) then
                if held.prefab == BOOKMARK then
                    inventory:RemoveItem(held, false):Remove()
                else
                    inventory:ConsumeByName(BOOKMARK, 1)
                end
                data.dest = pos
                data.platform = G.TheWorld.Map:GetPlatformAtPoint(pos.x, pos.z)
                data.platformoffset = data.platform ~= nil and (data.platform:GetPosition() - pos) or nil
            else
                -- Finish the stock landing state at the takeoff point to restore
                -- the player's visibility and physics even on a rejected hop.
                data.dest = inst:GetPosition()
            end
        end
        enter(inst, data)
    end
end)
