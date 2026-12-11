local G = GLOBAL
local STATE = "nagato_library_reading"
local function HasBooks(shelf)
    return shelf ~= nil and shelf:IsValid() and shelf.components.container ~= nil
        and shelf.components.container:FindItem(function(item) return item:HasTag("book") end) ~= nil
end
local function CanRead(player, shelf)
    return player.prefab == "nagato_yuki" and not player:HasTag("playerghost")
        and not player.components.health:IsDead() and not player.components.rider:IsRiding()
        and not player._threshold_active:value() and shelf ~= nil and shelf:IsValid()
        and shelf.prefab == "nagato_literature_bookcase" and player:IsNear(shelf, 3)
end
local read = AddAction("NAGATO_LIBRARY_READ", "坐下阅读", function(act)
    if not CanRead(act.doer, act.target) then return false, "UNAVAILABLE" end
    if not HasBooks(act.target) then return false, "EMPTY" end
    act.doer.sg:GoToState(STATE, act.target)
    return true
end)
read.rmb = true
read.distance = 2
-- Binding an unbound bookmark remains the first right-click action.
read.priority = 1
G.STRINGS.CHARACTERS.NAGATO_YUKI.ACTIONFAIL.NAGATO_LIBRARY_READ = {
    EMPTY = "先放一本书。", UNAVAILABLE = "现在不行。",
}
AddComponentAction("SCENE", "inspectable", function(inst, doer, actions, right)
    if right and inst.prefab == "nagato_literature_bookcase" and doer.prefab == "nagato_yuki"
        and not doer:HasTag("playerghost") then actions[#actions + 1] = read end
end)
AddStategraphActionHandler("wilson", G.ActionHandler(read, "doshortaction"))
AddStategraphActionHandler("wilson_client", G.ActionHandler(read, "doshortaction"))
AddStategraphState("wilson", G.State {
    name = STATE,
    tags = { "idle", "canrotate", "notalking" },
    onenter = function(inst, shelf)
        inst.components.locomotor:Stop()
        inst.sg.statemem.shelf = shelf
        inst.AnimState:OverrideSymbol("nagato_book_chest", "nagato_disappearance_swap", "nagato_book_chest")
        inst.AnimState:PlayAnimation("nagato_sit_read", true)
        inst.components.talker:Say("读到这里。")
        inst.sg:SetTimeout(2)
    end,
    ontimeout = function(inst)
        local shelf = inst.sg.statemem.shelf
        if not CanRead(inst, shelf) or not HasBooks(shelf) then
            inst.sg:GoToState("idle")
            return
        end
        inst.components.sanity:DoDelta(1) -- 30/min, no spell effects or book consumption.
        inst.sg:SetTimeout(2)
    end,
    events = {
        G.EventHandler("attacked", function(inst) inst.sg:GoToState("idle") end),
        G.EventHandler("locomote", function(inst)
            if inst.components.locomotor:WantsToMoveForward() then inst.sg:GoToState("idle") end
        end),
    },
    onexit = function(inst) inst.AnimState:ClearOverrideSymbol("nagato_book_chest") end,
})
