return CreatePrefabSkin("nagato_yuki_none", {
    base_prefab = "nagato_yuki",
    type = "base",
    rarity = "Character",
    build_name_override = "nagato_yuki",
    skin_tags = { "NAGATO_YUKI", "CHARACTER", "BASE" },
    skins = {
        normal_skin = "nagato_yuki",
        ghost_skin = "ghost_nagato_yuki_build",
    },
    assets = {
        Asset("ANIM", "anim/nagato_yuki.zip"),
        Asset("ANIM", "anim/ghost_nagato_yuki_build.zip"),
    },
})
