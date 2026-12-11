local BOOKMARK = "nagato_return_bookmark"
local BOOKCASE = "nagato_literature_bookcase"
local BOOKCASE_SCALE = 1.65
local anchors = {}

local function ScaleBookcase(inst)
    inst.AnimState:SetScale(BOOKCASE_SCALE, BOOKCASE_SCALE, BOOKCASE_SCALE)
end

local function ItemAssets(name)
    return {
        Asset("ANIM", "anim/" .. name .. ".zip"),
        Asset("ATLAS", "images/inventoryimages/" .. name .. ".xml"),
        Asset("IMAGE", "images/inventoryimages/" .. name .. ".tex"),
    }
end

local function LookupAnchor(inst)
    local anchor = inst._anchor_id ~= nil and anchors[inst._anchor_id] or nil
    return anchor ~= nil and anchor:IsValid() and anchor or nil
end

local function Bind(inst, anchor)
    inst._anchor_id = anchor._anchor_id
    inst._marked:set(true)
end

local function BookmarkFn()
    local inst = CreateEntity()
    inst.entity:AddTransform()
    inst.entity:AddAnimState()
    inst.entity:AddNetwork()
    MakeInventoryPhysics(inst)

    inst.AnimState:SetBank("papyrus")
    inst.AnimState:SetBuild(BOOKMARK)
    inst.AnimState:PlayAnimation("idle")
    MakeInventoryFloatable(inst, "small", .1, .8)

    inst._marked = net_bool(inst.GUID, "nagato_return_bookmark.marked")
    inst.entity:SetPristine()
    if not TheWorld.ismastersim then
        return inst
    end

    inst:AddComponent("inspectable")
    inst:AddComponent("inventoryitem")
    inst.components.inventoryitem.atlasname = "images/inventoryimages/" .. BOOKMARK .. ".xml"
    inst.components.inventoryitem.imagename = BOOKMARK
    inst.BindReturnAnchor = Bind
    inst.GetReturnAnchor = LookupAnchor
    inst.OnSave = function(item, data)
        data.anchor_id = item._anchor_id
    end
    inst.OnLoad = function(item, data)
        if data ~= nil and type(data.anchor_id) == "string" then
            item._anchor_id = data.anchor_id
            item._marked:set(true)
        end
    end
    return inst
end

local function RegisterAnchor(inst, id)
    if inst._anchor_id ~= nil and anchors[inst._anchor_id] == inst then
        anchors[inst._anchor_id] = nil
    end
    inst._anchor_id = id
    if id ~= nil then
        anchors[id] = inst
    end
end

local function OnHammered(inst)
    inst.components.container:DropEverything()
    inst.components.lootdropper:DropLoot(inst:GetPosition())
    local fx = SpawnPrefab("collapse_small")
    fx.Transform:SetPosition(inst.Transform:GetWorldPosition())
    fx:SetMaterial("wood")
    inst:Remove()
end

-- Use the vanilla bookstation rules and tuning, without changing its prefab.
local function RestoreBooks(inst)
    local bonus = 1
    local x, y, z = inst.Transform:GetWorldPosition()
    for _, player in ipairs(FindPlayersInRange(x, y, z, TUNING.BOOKSTATION_BONUS_RANGE, true)) do
        if player:HasTag("bookbuilder") then bonus = TUNING.BOOKSTATION_WICKER_BONUS break end
    end
    for _, book in pairs(inst.components.container.slots) do
        if book:HasTag("book") and book.components.finiteuses ~= nil then
            local uses = book.components.finiteuses
            uses:SetPercent(math.min(1, uses:GetPercent() + TUNING.BOOKSTATION_RESTORE_AMOUNT * bonus))
        end
    end
end

local function BookcaseFn()
    local inst = CreateEntity()
    inst.entity:AddTransform()
    inst.entity:AddAnimState()
    inst.entity:AddNetwork()
    inst.entity:AddSoundEmitter()
    inst:AddTag("prototyper")
    inst:AddTag("structure")
    MakeObstaclePhysics(inst, .6)
    inst:SetDeploySmartRadius(.75)
    inst.AnimState:SetBank(BOOKCASE)
    inst.AnimState:SetBuild(BOOKCASE)
    inst.AnimState:PlayAnimation("idle")
    ScaleBookcase(inst)

    inst.entity:SetPristine()
    if not TheWorld.ismastersim then
        return inst
    end

    inst:AddComponent("inspectable")
    inst:AddComponent("container")
    inst.components.container:WidgetSetup("nagato_literature_bookcase")
    inst.components.container.onopenfn = function(shelf)
        shelf.SoundEmitter:PlaySound("dontstarve/wilson/chest_open")
    end
    inst.components.container.onclosefn = function(shelf)
        shelf.SoundEmitter:PlaySound("dontstarve/wilson/chest_close")
    end
    inst.components.container.skipopensnd = true
    inst.components.container.skipclosesnd = true
    inst:AddComponent("prototyper")
    inst.components.prototyper.trees = TUNING.PROTOTYPER_TREES.BOOKCRAFT
    inst.RestoreBooks = RestoreBooks
    inst:DoPeriodicTask(TUNING.BOOKSTATION_RESTORE_TIME, RestoreBooks)
    inst:AddComponent("lootdropper")
    inst.components.lootdropper:SetLoot({ "boards", "boards" })
    inst:AddComponent("workable")
    inst.components.workable:SetWorkAction(ACTIONS.HAMMER)
    inst.components.workable:SetWorkLeft(4)
    inst.components.workable:SetOnFinishCallback(OnHammered)

    -- Item and world saves can load independently. Keep the anchor identity
    -- stable across loads and distinct even after the shelf is rebuilt.
    RegisterAnchor(inst, string.format("%s:%d:%d:%d", TheShard:GetShardId(), os.time(),
        inst.GUID, math.random(1, 2147483646)))
    inst.OnSave = function(anchor, data)
        data.anchor_id = anchor._anchor_id
    end
    inst.OnLoad = function(anchor, data)
        if data ~= nil and type(data.anchor_id) == "string" then
            RegisterAnchor(anchor, data.anchor_id)
        end
    end
    inst.OnRemoveEntity = function(anchor)
        anchor.components.container:DropEverything()
        RegisterAnchor(anchor, nil)
    end
    return inst
end

local shelf_assets = ItemAssets(BOOKCASE)
table.insert(shelf_assets, Asset("ANIM", "anim/ui_bookstation_4x5.zip"))
local bookmark_assets = ItemAssets(BOOKMARK)
table.insert(bookmark_assets, Asset("ANIM", "anim/papyrus.zip"))
return Prefab(BOOKMARK, BookmarkFn, bookmark_assets),
    Prefab(BOOKCASE, BookcaseFn, shelf_assets, { "collapse_small" }),
    MakePlacer(BOOKCASE .. "_placer", BOOKCASE, BOOKCASE, "idle",
        nil, nil, nil, nil, nil, nil, ScaleBookcase)
