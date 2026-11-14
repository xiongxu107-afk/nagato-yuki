local TIMER = "nagato_flower_tea_book_boost"
local DURATION = 30
local MULTIPLIER = 1.5

local function OnDrink(_, eater)
    local timer = eater.components.timer
    if timer ~= nil then
        timer:StopTimer(TIMER)
        timer:StartTimer(TIMER, DURATION)
    end
end

local function GetMultiplier(reader)
    local timer = reader.components.timer
    local remaining = timer ~= nil and timer:GetTimeLeft(TIMER) or 0
    return remaining > 0 and MULTIPLIER or 1
end

return { OnDrink = OnDrink, GetMultiplier = GetMultiplier }
