local function UseJogAnimation(graph, state, original, replacement, loop)
    local enter = graph.states[state].onenter
    graph.states[state].onenter = function(inst, ...)
        enter(inst, ...)
        if inst.prefab == "nagato_yuki"
            and inst.sg.currentstate == graph.states[state]
            and not inst.sg.statemem.riding
            and inst.AnimState:IsCurrentAnimation(original) then
            inst.AnimState:PlayAnimation(replacement, loop)
        end
    end
end

local function AddJogAnimations(graph)
    UseJogAnimation(graph, "run_start", "run_pre", "nagato_jog_pre", false)
    UseJogAnimation(graph, "run", "run_loop", "nagato_jog_loop", true)
    UseJogAnimation(graph, "run_stop", "run_pst", "nagato_jog_pst", false)
end

AddStategraphPostInit("wilson", AddJogAnimations)
AddStategraphPostInit("wilson_client", AddJogAnimations)
