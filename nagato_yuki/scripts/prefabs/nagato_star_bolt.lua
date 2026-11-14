local bolt_assets = { Asset("ANIM", "anim/shock_fx.zip") }
local orb_assets = { Asset("ANIM", "anim/bishop_attack.zip") }
local orb_prefabs = { "bishop_charge_hit" }
local SPLASH_RADIUS = 3
local SPLASH_MULTIPLIER = .5

local function OnOrbHit(inst, attacker, target)
    local x, y, z = target.Transform:GetWorldPosition()
    SpawnPrefab("bishop_charge_hit").Transform:SetPosition(x, y, z)
    local combat = attacker ~= nil and attacker.components.combat or nil
    local weapon = inst.staff
    if combat ~= nil and weapon ~= nil and weapon:IsValid() then
        for _, nearby in ipairs(TheSim:FindEntities(x, y, z, SPLASH_RADIUS, { "_combat", "_health" },
                { "INLIMBO", "notarget", "noattack", "flight", "invisible", "playerghost" })) do
            if nearby ~= target and not combat:IsAlly(nearby) and combat:IsValidTarget(nearby)
                and nearby.components.combat:CanBeAttacked(attacker) then
                local damage, spdamage = combat:CalcDamage(nearby, weapon, SPLASH_MULTIPLIER)
                nearby.components.combat:GetAttacked(attacker, damage, weapon, nil, spdamage)
            end
        end
    end
    inst:Remove()
end

local function OnThrown(inst, staff)
    inst.staff = staff
    -- Inventory item transforms do not track the player's attack origin.
    inst.components.projectile.start = inst:GetPosition()
end

local function MakeProjectile(is_orb)
    local inst = CreateEntity()
    inst.entity:AddTransform()
    inst.entity:AddAnimState()
    inst.entity:AddNetwork()

    MakeProjectilePhysics(inst, 1, .2)
    inst.Transform:SetEightFaced()
    local build = is_orb and "bishop_attack" or "shock_fx"
    inst.AnimState:SetBank(build)
    inst.AnimState:SetBuild(build)
    inst.AnimState:PlayAnimation(is_orb and "idle" or "arc", true)
    inst.AnimState:SetLightOverride(1)
    if not is_orb then
        inst.AnimState:SetMultColour(1, .92, .22, 1)
        inst.AnimState:SetAddColour(.32, .22, 0, 0)
    end
    inst.AnimState:SetFinalOffset(1)
    inst:AddTag("FX")
    inst:AddTag("NOCLICK")
    inst:AddTag("projectile")

    inst.entity:SetPristine()
    if not TheWorld.ismastersim then
        return inst
    end

    inst.persists = false
    inst:AddComponent("projectile")
    local projectile = inst.components.projectile
    projectile:SetSpeed(is_orb and 30 or 24)
    projectile:SetRange(14)
    projectile:SetHitDist(1.25)
    projectile:SetLaunchOffset(Vector3(0, .45, 0))
    projectile:SetOnThrownFn(OnThrown)
    projectile:SetOnHitFn(is_orb and OnOrbHit or inst.Remove)
    projectile:SetOnMissFn(inst.Remove)
    inst:DoTaskInTime(2, inst.Remove)
    return inst
end

return Prefab("nagato_star_bolt", function() return MakeProjectile(false) end, bolt_assets),
    Prefab("nagato_star_orb", function() return MakeProjectile(true) end, orb_assets, orb_prefabs)
