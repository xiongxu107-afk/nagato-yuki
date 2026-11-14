return {
    name = "nagato_flower_tea",
    test = function(cooker, names, tags)
        return (names.petals_dried or 0) >= 1 and (names.ice or 0) >= 1
            and not names.twigs and not tags.meat and not tags.fish
    end,
    priority = 20,
    weight = 1,
    foodtype = FOODTYPE.VEGGIE,
    health = 10,
    hunger = 10,
    sanity = 15,
    perishtime = TUNING.PERISH_SUPERFAST,
    oneat_desc = "看书时的好伙伴",
    cooktime = 0.5,
    overridebuild = "nagato_flower_tea",
    overridesymbolname = "bananajuice",
}
