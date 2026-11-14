local IDLE_STATE = "nagato_idle_reading"
local ANIMATION = "nagato_read_book"
local BOOK_BUILD = "nagato_disappearance_swap"
local BOOK_SYMBOL = "nagato_book_chest"
local IDLE_DELAY = 12

AddStategraphState("wilson", GLOBAL.State {
    name = IDLE_STATE,
    tags = { "idle", "canrotate" },
    onenter = function(inst)
        inst.AnimState:OverrideSymbol(BOOK_SYMBOL, BOOK_BUILD, BOOK_SYMBOL)
        inst.AnimState:PlayAnimation(ANIMATION)
    end,
    events = {
        GLOBAL.EventHandler("animover", function(inst)
            if inst.AnimState:AnimDone() then
                inst.sg:GoToState("idle")
            end
        end),
    },
    onexit = function(inst)
        inst.AnimState:ClearOverrideSymbol(BOOK_SYMBOL)
    end,
})

local function TryIdleReading(inst)
    inst._nagato_idle_read_task = nil
    local name = inst.sg.currentstate.name
    if name == "funnyidle" then
        -- Let the stock idle gesture finish before starting to read.
        inst._nagato_idle_read_task = inst:DoTaskInTime(.25, TryIdleReading)
    elseif name == "idle" and inst.AnimState:IsCurrentAnimation("idle_loop")
        and inst:GetBufferedAction() == nil and not inst.components.locomotor:WantsToMoveForward() then
        inst._nagato_read_this_idle = true
        inst.sg:GoToState(IDLE_STATE)
    end
end

local function OnStateChanged(inst)
    local name = inst.sg.currentstate.name
    if name == "idle" then
        if inst._nagato_idle_read_task == nil and not inst._nagato_read_this_idle then
            inst._nagato_idle_read_task = inst:DoTaskInTime(IDLE_DELAY, TryIdleReading)
        end
    elseif name ~= "funnyidle" and name ~= IDLE_STATE then
        if inst._nagato_idle_read_task ~= nil then
            inst._nagato_idle_read_task:Cancel()
            inst._nagato_idle_read_task = nil
        end
        inst._nagato_read_this_idle = nil
    end
end

AddPrefabPostInit("nagato_yuki", function(inst)
    if GLOBAL.TheWorld.ismastersim then
        inst:ListenForEvent("newstate", OnStateChanged)
        if inst.sg ~= nil and inst.sg.currentstate ~= nil then
            OnStateChanged(inst)
        end
    end
end)
