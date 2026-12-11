PrefabFiles = {
    "nagato_yuki", "nagato_yuki_none", "nagato_outfits",
    "nagato_guitar", "nagato_flower_tea", "nagato_disappearance", "nagato_star_bolt",
    "nagato_return_bookmark",
    "nagato_parka_hood",
}

Assets = {
    Asset("ANIM", "anim/nagato_guitar_play.zip"),
    Asset("ANIM", "anim/nagato_read_book.zip"),
    Asset("ANIM", "anim/nagato_disappearance_swap.zip"),
    Asset("ANIM", "anim/wortox_portal.zip"),
}
local function RegisterPortrait(path)
    table.insert(Assets, Asset("IMAGE", path .. ".tex"))
    table.insert(Assets, Asset("ATLAS", path .. ".xml"))
end

RegisterPortrait("images/saveslot_portraits/nagato_yuki")
RegisterPortrait("images/selectscreen_portraits/nagato_yuki")
RegisterPortrait("images/selectscreen_portraits/nagato_yuki_silho")
RegisterPortrait("images/map_icons/nagato_yuki")
RegisterPortrait("images/avatars/avatar_nagato_yuki")
RegisterPortrait("images/avatars/avatar_ghost_nagato_yuki")
RegisterPortrait("images/avatars/self_inspect_nagato_yuki")
RegisterPortrait("bigportraits/nagato_yuki")
RegisterPortrait("bigportraits/nagato_yuki_none")
RegisterPortrait("images/names_nagato_yuki")
RegisterPortrait("images/names_gold_nagato_yuki")

AddMinimapAtlas("images/map_icons/nagato_yuki.xml")

local STRINGS = GLOBAL.STRINGS
STRINGS.CHARACTER_TITLES.nagato_yuki = "文艺部的读书人"
STRINGS.CHARACTER_NAMES.nagato_yuki = "长门有希"
STRINGS.CHARACTER_DESCRIPTIONS.nagato_yuki = "*能制作并阅读书籍\n*有较高的理智上限\n*按 R 开启阈值空间"
STRINGS.CHARACTER_QUOTES.nagato_yuki = "「观测继续。」"
STRINGS.CHARACTER_SURVIVABILITY.nagato_yuki = "中等"
STRINGS.NAMES.NAGATO_YUKI = "长门有希"
STRINGS.SKIN_NAMES.nagato_yuki_none = "长门有希"
STRINGS.SKIN_DESCRIPTIONS.nagato_yuki_none = "白色短袖、蓝灰水手领和酒红长领结。"

local containers = GLOBAL.require("containers")
containers.params.nagato_literature_bookcase = GLOBAL.deepcopy(containers.params.bookstation)
containers.params.nagato_literature_bookcase.itemtestfn = function(container, item)
    return item:HasTag("bookcabinet_item") or item:HasTag("book")
        or item.prefab == "nagato_bookmark" or item.prefab == "nagato_return_bookmark"
end

local speech = GLOBAL.deepcopy(STRINGS.CHARACTERS.GENERIC)
speech.ANNOUNCE_HUNGRY = "需要补给。"
speech.ANNOUNCE_COLD = "体温低于正常范围。"
speech.ANNOUNCE_HOT = "体温持续上升。"
speech.ANNOUNCE_DUSK = "光照即将消失。"
speech.ANNOUNCE_NAGATO_THRESHOLD_LOW = "理智不足，无法展开阈值空间。"
speech.ANNOUNCE_NAGATO_THRESHOLD_START = "阈值空间展开。再次按 R 可施放暗影牢笼。"
speech.ANNOUNCE_NAGATO_THRESHOLD_END = "阈值空间解除。"
speech.ANNOUNCE_NAGATO_THRESHOLD_OVERLOAD = "启示过载。强制解除阈值空间。"
speech.ANNOUNCE_NAGATO_CAGE_INVALID = "暗影牢笼无法在该位置展开。"
speech.DESCRIBE.BOOK_SLEEP = "可以降低周围生物的活动水平。"
speech.DESCRIBE.RESEARCHLAB = "基础研究设施。"
speech.DESCRIBE.CAMPFIRE = {
    GENERIC = "热源稳定。",
    EMBERS = "即将失去热源。",
    LOW = "需要补充燃料。",
    NORMAL = "热源稳定。",
    HIGH = "燃烧速度过快。",
    OUT = "火已熄灭。",
}
STRINGS.CHARACTERS.NAGATO_YUKI = speech

local Ingredient = GLOBAL.Ingredient
local TECH = GLOBAL.TECH
local function AddCharacterItem(id, name, description, inspect, ingredients, tech, filter, placer)
    local key = string.upper(id)
    STRINGS.NAMES[key] = name
    STRINGS.RECIPE_DESC[key] = description
    speech.DESCRIBE[key] = inspect
    STRINGS.CHARACTERS.GENERIC.DESCRIBE[key] = inspect
    local atlas = "images/inventoryimages/" .. id .. ".xml"
    RegisterInventoryItemAtlas(atlas, id .. ".tex")
    AddRecipe2(id, ingredients, tech, {
        builder_tag = "nagato_outfit_user",
        atlas = atlas,
        image = id .. ".tex",
        placer = placer,
        min_spacing = placer ~= nil and 1.5 or nil,
    }, { "CHARACTER", filter or "CLOTHING" })
end

AddCharacterItem("nagato_winter_coat", "冬季制服外套", "看起来薄但是意外暖和", "以前给某人披过......", {
    Ingredient("beefalowool", 4), Ingredient("heatrock", 1), Ingredient("silk", 4), Ingredient("petals", 4),
}, TECH.SCIENCE_ONE)

AddCharacterItem("nagato_green_parka", "绿色连帽棉大衣", "十分保暖的普通大衣", "有某人的余温", {
    Ingredient("beefalowool", 8), Ingredient("silk", 4),
}, TECH.SCIENCE_ONE)
STRINGS.NAMES.NAGATO_PARKA_HOOD = "棉大衣帽兜"
speech.DESCRIBE.NAGATO_PARKA_HOOD = "有某人的余温"
STRINGS.CHARACTERS.GENERIC.DESCRIBE.NAGATO_PARKA_HOOD = "有某人的余温"

AddCharacterItem("nagato_witch_cloak", "邪恶魔法师披风", "演出用披风", "电影用服装", {
    Ingredient("tentaclespots", 2), Ingredient("silk", 2),
}, TECH.SCIENCE_ONE)

AddCharacterItem("nagato_witch_hat", "邪恶魔法师尖帽", "演出用大帽", "角色识别要素之一", {
    Ingredient("silk", 6),
}, TECH.SCIENCE_ONE)

AddCharacterItem("nagato_glasses", "长门的眼镜", "特殊材料制成", "有人说我不戴它会好点", {
    Ingredient("moonglass", 2), Ingredient("goldnugget", 1),
}, TECH.SCIENCE_ONE)

AddCharacterItem("nagato_star_staff", "星星法杖", "演出用道具", "只是普通道具", {
    Ingredient("twigs", 2), Ingredient("goldnugget", 1),
}, TECH.SCIENCE_ONE)

AddCharacterItem("nagato_guitar", "长门的电吉他", "GOD KNOWS", "北高祭......", {
    Ingredient("transistor", 2), Ingredient("goldnugget", 2), Ingredient("boards", 2),
    Ingredient("silk", 6), Ingredient("flint", 1),
}, TECH.SCIENCE_ONE, "GARDENING")

AddCharacterItem("nagato_bookmark", "书签", "好像并不普通", "上次读到了这里", {
    Ingredient("papyrus", 1), Ingredient("silk", 1),
}, TECH.SCIENCE_ONE, "REFINE")
AddCharacterItem("nagato_literature_bookcase", "文学部书柜", "收藏书籍，留住归途", "书的顺序没有变。", {
    Ingredient("boards", 4), Ingredient("papyrus", 2), Ingredient("goldnugget", 2),
}, TECH.SCIENCE_TWO, "STRUCTURES", "nagato_literature_bookcase_placer")
AddCharacterItem("nagato_return_bookmark", "归还书签", "绑定书柜，捏住书签即可返回。只可使用一次。", "为归途留的一页。", {
    Ingredient("nagato_bookmark", 1), Ingredient("nightmarefuel", 2),
}, TECH.SCIENCE_TWO, "MAGIC")

AddCharacterItem("nagato_disappearance", "长门有希的消失", "是不是她想要的故事？", "最特别的......", {
    Ingredient("ice", 3), Ingredient("papyrus", 1), Ingredient("featherpencil", 1), Ingredient("nagato_bookmark", 1),
}, TECH.SCIENCE_ONE, "MAGIC")
local flower_tea = GLOBAL.require("nagato_flower_tea_recipe")
STRINGS.NAMES.NAGATO_FLOWER_TEA = "花茶"
STRINGS.RECIPE_DESC.NAGATO_FLOWER_TEA = flower_tea.oneat_desc
speech.DESCRIBE.NAGATO_FLOWER_TEA = "花香保留得很好"
STRINGS.CHARACTERS.GENERIC.DESCRIBE.NAGATO_FLOWER_TEA = speech.DESCRIBE.NAGATO_FLOWER_TEA
RegisterInventoryItemAtlas("images/inventoryimages/nagato_flower_tea.xml", "nagato_flower_tea.tex")
AddCookerRecipe("cookpot", flower_tea)
AddCookerRecipe("portablecookpot", flower_tea)
AddCookerRecipe("archive_cookpot", flower_tea)

GLOBAL.PREFAB_SKINS.nagato_yuki = { "nagato_yuki_none" }
GLOBAL.PREFAB_SKINS_IDS.nagato_yuki = { nagato_yuki_none = 1 }
local TUNING = GLOBAL.TUNING
TUNING.NAGATO_YUKI_HEALTH = 125
TUNING.NAGATO_YUKI_HUNGER = 150
TUNING.NAGATO_YUKI_SANITY = 220

AddModCharacter("nagato_yuki", "FEMALE", {
    {
        type = "ghost_skin",
        anim_bank = "ghost",
        idle_anim = "idle",
        scale = 0.75,
        offset = { 0, -25 },
    },
})

modimport("scripts/nagato_guitar_action.lua")
modimport("scripts/nagato_idle_reading.lua")
modimport("scripts/nagato_bookmark_hop.lua")
modimport("scripts/nagato_return_bookmark_action.lua")
modimport("scripts/nagato_parka_action.lua")
modimport("scripts/nagato_library_reading.lua")
modimport("scripts/nagato_speech.lua")
modimport("scripts/nagato_threshold_hud.lua")
modimport("scripts/nagato_flower_tea_books.lua")

local THRESHOLD_RPC = "threshold_key"
local function UseThresholdRPC(player, mode, x, z)
    if player ~= nil and player:IsValid() and player.prefab == "nagato_yuki" then
        if mode == 0 or mode == 1 then
            player:UseThresholdKey(mode == 1, x, z)
        end
    end
end
AddModRPCHandler("nagato_yuki", THRESHOLD_RPC, UseThresholdRPC)

if not GLOBAL.TheNet:IsDedicated() then
    AddClassPostConstruct("screens/playerhud", function(hud)
        local original = hud.OnRawKey
        function hud:OnRawKey(key, down)
            if key == GLOBAL.KEY_R then
                local player = GLOBAL.ThePlayer
                if player ~= nil and player.prefab == "nagato_yuki" and not player:HasTag("playerghost")
                    and player.HUD == self and not self:HasInputFocus() then
                    if not down then
                        local mode = player._threshold_active:value() and 1 or 0
                        local target = GLOBAL.TheInput:GetWorldPosition()
                        if GLOBAL.TheWorld.ismastersim then
                            UseThresholdRPC(player, mode, target.x, target.z)
                        else
                            GLOBAL.SendModRPCToServer(GLOBAL.GetModRPC("nagato_yuki", THRESHOLD_RPC),
                                mode, target.x, target.z)
                        end
                    end
                    return true
                end
            end
            return original(self, key, down)
        end
    end)
end
