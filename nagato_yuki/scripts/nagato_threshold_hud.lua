local G = GLOBAL
if G.TheNet:IsDedicated() then return end
local Image = G.require("widgets/image")
local Text = G.require("widgets/text")
local Widget = G.require("widgets/widget")
AddClassPostConstruct("widgets/controls", function(controls)
    local root = controls:AddChild(Widget("nagato_threshold_feedback"))
    root:SetHAnchor(G.ANCHOR_MIDDLE)
    root:SetVAnchor(G.ANCHOR_MIDDLE)
    root:SetScaleMode(G.SCALEMODE_PROPORTIONAL)
    root:SetClickable(false)
    local bars = {}
    for _, side in G.ipairs({ -1, 1 }) do
        for i = 0, 7 do
            local bar = root:AddChild(Image("images/global.xml", "square.tex"))
            bar:SetSize(4 + i * 2, 680)
            bar:SetPosition(side * (610 - i * 9), 0)
            bar:SetClickable(false)
            bars[#bars + 1] = { widget = bar, fade = (8 - i) / 8 }
        end
    end
    local label = root:AddChild(Text(G.CHATFONT, 23))
    label:SetPosition(0, 280)
    label:SetClickable(false)
    root:Hide()
    controls.inst:DoPeriodicTask(.1, function()
        local player = controls.owner
        if player == nil or player.prefab ~= "nagato_yuki" or player._threshold_active == nil
            or not player._threshold_active:value() or player:HasTag("playerghost") then
            root:Hide()
            return
        end
        root:Show()
        local sanity = player.replica.sanity
        local percent = sanity ~= nil and sanity:GetPercentWithPenalty() or 0
        local pulse = .75 + .25 * G.math.sin(G.GetTime() * (3 + percent * 7))
        for _, bar in G.ipairs(bars) do
            bar.widget:SetTint(.55 + percent * .35, .35, .85, (.08 + percent * .25) * pulse * bar.fade)
        end
        label:SetColour(.8, .7, 1, .7 + .3 * pulse)
        label:SetString(G.string.format("阈值空间  ·  %d%% %s", G.math.floor(percent * 100),
            percent >= .85 and "／ 接近极限" or ""))
    end)
end)
