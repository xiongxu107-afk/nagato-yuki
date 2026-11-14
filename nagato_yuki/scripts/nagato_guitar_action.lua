local ACTION = GLOBAL.ACTIONS.PLAY
local STATE = "nagato_guitar_play"
local SLOT = "pan_flute01" -- A stock instrument symbol independent of the hand slot.
local FRAMES = GLOBAL.FRAMES
local PreviewState = GLOBAL.require("nagato_action_preview")

local function PlayGuitarAnimation(inst)
    local body = inst.replica.inventory:GetEquippedItem(GLOBAL.EQUIPSLOTS.BODY)
    inst.AnimState:OverrideSymbol(SLOT, "nagato_guitar", "swap_walking_stick")
    inst.AnimState:PlayAnimation(body ~= nil and body.prefab == "nagato_witch_cloak" and STATE .. "_cloak" or STATE)
end

local function PlayNote(inst, note)
    inst.SoundEmitter:KillSound(STATE)
    inst.SoundEmitter:PlaySound("hookline_2/common/shells/sea_sound_2_LP", STATE)
    inst.SoundEmitter:SetParameter(STATE, "note", note)
end

AddStategraphState("wilson", GLOBAL.State {
    name = STATE,
    tags = { "doing", "busy", "playing" },
    onenter = function(inst)
        inst.components.locomotor:Stop()
        PlayGuitarAnimation(inst)
        local item = inst.bufferedaction ~= nil and inst.bufferedaction.invobject or nil
        inst.components.inventory:ReturnActiveActionItem(item)
    end,
    timeline = {
        GLOBAL.TimeEvent(7 * FRAMES, function(inst)
            if inst:PerformBufferedAction() then
                inst.sg.statemem.playing = true
                PlayNote(inst, 0.1)
            else
                inst.sg:GoToState("idle")
            end
        end),
        GLOBAL.TimeEvent(16 * FRAMES, function(inst)
            if inst.sg.statemem.playing then
                PlayNote(inst, 4.1)
            end
        end),
        GLOBAL.TimeEvent(25 * FRAMES, function(inst)
            if inst.sg.statemem.playing then
                PlayNote(inst, 7.1)
            end
        end),
    },
    events = {
        GLOBAL.EventHandler("animover", function(inst)
            if inst.AnimState:AnimDone() then
                inst.sg:GoToState("idle")
            end
        end),
    },
    onexit = function(inst)
        inst.SoundEmitter:KillSound(STATE)
        inst.AnimState:ClearOverrideSymbol(SLOT)
    end,
})

AddStategraphState("wilson_client", PreviewState(STATE, PlayGuitarAnimation, SLOT))

local function RouteGuitarPlay(graph)
    local handler = graph.actionhandlers[ACTION]
    local previous = handler.deststate
    handler.deststate = function(inst, action)
        if action.invobject ~= nil and action.invobject.prefab == "nagato_guitar" then
            return STATE
        end
        return previous(inst, action)
    end
end

AddStategraphPostInit("wilson", RouteGuitarPlay)
AddStategraphPostInit("wilson_client", RouteGuitarPlay)
