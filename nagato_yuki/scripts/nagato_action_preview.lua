-- Predict the same pose used by the server so short actions remain visible
-- while the local player's movement prediction is being reconciled.
local function PreviewState(name, play, symbol)
    return State {
        name = name,
        tags = { "doing", "busy" },
        server_states = { name },
        onenter = function(inst)
            inst.components.locomotor:Stop()
            play(inst)
            inst:PerformPreviewBufferedAction()
            inst.sg:SetTimeout(2 + inst.AnimState:GetCurrentAnimationLength())
        end,
        onupdate = function(inst)
            if inst.sg:ServerStateMatches() then
                if inst.entity:FlattenMovementPrediction() then
                    inst.sg.statemem.reconciled = true
                    inst.sg:GoToState("idle", "noanim")
                end
            elseif inst.bufferedaction == nil then
                inst.sg:GoToState("idle")
            end
        end,
        ontimeout = function(inst)
            inst:ClearBufferedAction()
            inst.sg:GoToState("idle")
        end,
        onexit = function(inst)
            if not inst.sg.statemem.reconciled then
                inst.AnimState:ClearOverrideSymbol(symbol)
            end
        end,
    }
end

return PreviewState
