# -*- coding: utf-8 -*-
import os

ROOT = r"C:\Users\wyh\.gemini\antigravity\scratch\feralas_hero"
J_PATH = os.path.join(ROOT, "payload", "war3map.j")


def replace_exact(text: str, old: str, new: str, label: str) -> str:
    cnt = text.count(old)
    if cnt != 1:
        raise RuntimeError(f"[{label}] expected 1 match, got {cnt}")
    return text.replace(old, new, 1)


def main() -> None:
    with open(J_PATH, "rb") as f:
        raw = f.read()

    has_crlf = b"\r\n" in raw
    text = raw.decode("utf-8").replace("\r\n", "\n")

    # 1. Globals block: add Eight Trigrams Tribulation & Ascension tracking globals
    old_globals = """    integer array udg_SM_HeroAbilMode
    integer udg_SM_HeroAbilCount = 0"""

    new_globals = """    integer array udg_SM_HeroAbilMode
    integer udg_SM_HeroAbilCount = 0
    real udg_SM_TribTime = 0.0
    integer udg_SM_TribStage = 0
    real udg_SM_NextBoltTime = 0.0
    unit array udg_SM_AscUnits
    integer array udg_SM_AscCount
    integer udg_SM_AscTotal = 0"""

    text = replace_exact(text, old_globals, new_globals, "SM globals")

    # 2. BuffExp chat text & unit vertex tint -> 八卦 · 乾天 / 坤地 / 八卦天师
    old_buff_msg = """    if caster != null then
        call DisplayTimedTextToPlayer(GetOwningPlayer(caster), 0, 0, 7.0, "|cff00ff80【万象全 Buff 加持！】|r |cffffcc00" + GetUnitName(tgt) + "|r 已获得 9 大满级光环 + 9 大主动强化（持续 45 秒，不含魔免）！")
    endif"""

    new_buff_msg = """    if caster != null then
        call DisplayTimedTextToPlayer(GetOwningPlayer(caster), 0, 0, 7.0, "|cff00ff80【八卦 · 乾天！】|r |cffffcc00" + GetUnitName(tgt) + "|r 已得乾天垂象，获得 9 大满级光环 + 9 大主动强化（持续 45 秒，不含魔免）！")
    endif"""

    text = replace_exact(text, old_buff_msg, new_buff_msg, "BuffExp_ApplyAllBuffs text")

    old_debuff_msg = """    if caster != null then
        call DisplayTimedTextToPlayer(GetOwningPlayer(caster), 0, 0, 7.0, "|cffff3366【万厄全 Debuff 诅咒！】|r |cffffcc00" + GetUnitName(tgt) + "|r 同时遭受 14 重负面减益侵蚀！")
    endif"""

    new_debuff_msg = """    if caster != null then
        call DisplayTimedTextToPlayer(GetOwningPlayer(caster), 0, 0, 7.0, "|cffff3366【八卦 · 坤地！】|r |cffffcc00" + GetUnitName(tgt) + "|r 陷入坤地重压，同时承受 14 重零伤害负面减益（妖术仅持续数秒）！")
    endif"""

    text = replace_exact(text, old_debuff_msg, new_debuff_msg, "BuffExp_ApplyAllDebuffs text")

    old_spawn_tint = """    set u = CreateUnit(p, 'u00B', px, py, 270.0)
    if u != null then
        call SetUnitVertexColor(u, 255, 240, 195, 255)"""

    new_spawn_tint = """    set u = CreateUnit(p, 'u00B', px, py, 270.0)
    if u != null then
        call SetUnitVertexColor(u, 235, 248, 255, 255)"""

    text = replace_exact(text, old_spawn_tint, new_spawn_tint, "BuffExp_SpawnForPlayer tint")

    old_init_notice = """                call DisplayTimedTextToPlayer(p, 0, 0, 12.0, "|cff00ffcc【实验单位已就位】|r 基地旁已生成【实验小兵 · 万象状态师】：[Q] 全Buff(不含魔免) / [W] 全Debuff / [E] |cffcc66ff封印术·山(无视魔免)|r / [R] 解封·破山！输入 |-buffunit|r 可再召唤，|-mount|r 观战封印之山。")"""

    new_init_notice = """                call DisplayTimedTextToPlayer(p, 0, 0, 12.0, "|cff00ffcc【实验单位已就位】|r 基地旁已生成【八卦天师 · 实验小兵】：[Q] 八卦·乾天 / [W] 八卦·坤地 / [E] |cffcc66ff封印术·艮山(无视魔免+八卦渡劫)|r / [R] 解封·巽风！输入 |-buffunit|r 或 |-bagua|r 可再召唤，|-mount|r 观战艮山。")"""

    text = replace_exact(text, old_init_notice, new_init_notice, "BuffExp_InitSystem notice")

    # 3. Skip Phoenix Egg 'hpxe' in SM_RunMirrorAI arena loop
    old_mirror_loop = """        if not IsUnitType(enumU, UNIT_TYPE_DEAD) and GetWidgetLife(enumU) > 0.405 and GetUnitTypeId(enumU) != 'u000' and GetUnitTypeId(enumU) != 'u004' then
            if GetOwningPlayer(enumU) == Player(13) and enumU != m then"""

    new_mirror_loop = """        if not IsUnitType(enumU, UNIT_TYPE_DEAD) and GetWidgetLife(enumU) > 0.405 and GetUnitTypeId(enumU) != 'u000' and GetUnitTypeId(enumU) != 'u004' and GetUnitTypeId(enumU) != 'hpxe' then
            if GetOwningPlayer(enumU) == Player(13) and enumU != m then"""

    text = replace_exact(text, old_mirror_loop, new_mirror_loop, "SM_RunMirrorAI skip hpxe")

    # 4. Insert SM_StrikeTribulationLightning, SM_RunTribulationStep, SM_GrantAscensionReward before SM_CloseAndRelease
    new_helpers = """function SM_StrikeTribulationLightning takes unit mirrorU, unit targetU, real hpPct, real minDmg, real maxDmg returns nothing
    local unit d = null
    local real vx = 0.0
    local real vy = 0.0
    local real dmg = 0.0
    if targetU == null or IsUnitType(targetU, UNIT_TYPE_DEAD) or GetWidgetLife(targetU) <= 0.405 then
        return
    endif
    set vx = GetUnitX(targetU)
    set vy = GetUnitY(targetU)
    set d = CreateUnit(Player(13), 'u000', vx, vy, 0.0)
    if d != null then
        call UnitAddAbility(d, 'A085')
        call IssueTargetOrder(d, "thunderbolt", targetU)
        call UnitApplyTimedLife(d, 'BTLF', 1.5)
    endif
    call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Other\\\\Monsoon\\\\MonsoonBoltTarget.mdl", vx, vy))
    call DestroyEffect(AddSpecialEffectTarget("Abilities\\\\Spells\\\\Orc\\\\Purge\\\\PurgeBuffTarget.mdl", targetU, "origin"))
    set dmg = RMaxBJ(minDmg, RMinBJ(maxDmg, GetUnitState(targetU, UNIT_STATE_MAX_LIFE) * hpPct))
    if mirrorU != null and not IsUnitType(mirrorU, UNIT_TYPE_DEAD) then
        call UnitDamageTarget(mirrorU, targetU, dmg, true, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_LIGHTNING, WEAPON_TYPE_WHOKNOWS)
    elseif d != null then
        call UnitDamageTarget(d, targetU, dmg, true, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_LIGHTNING, WEAPON_TYPE_WHOKNOWS)
    endif
    set d = null
endfunction

function SM_RunTribulationStep takes nothing returns nothing
    local unit combatV = SM_GetCombatHandle(udg_SM_Victim)
    local unit combatM = SM_GetCombatHandle(udg_SM_Mirror)
    local real vMaxHP = 100.0
    local integer vDmg = 10
    local real vx = 0.0
    local real vy = 0.0
    local unit phx = null
    local unit we1 = null
    local unit we2 = null
    local real fireDmg = 0.0
    local integer sumHP = 0
    local integer sumAtk = 0

    if combatV == null or combatM == null then
        set combatV = null
        set combatM = null
        return
    endif
    if IsUnitType(combatV, UNIT_TYPE_DEAD) or GetWidgetLife(combatV) <= 0.405 then
        set combatV = null
        set combatM = null
        return
    endif

    set udg_SM_TribTime = udg_SM_TribTime + 1.0
    set vMaxHP = RMaxBJ(100.0, GetUnitState(combatV, UNIT_STATE_MAX_LIFE))
    set vDmg = IMaxBJ(10, BlzGetUnitBaseDamage(combatV, 0))
    set vx = GetUnitX(combatV)
    set vy = GetUnitY(combatV)

    if udg_SM_TribStage == 0 and udg_SM_TribTime >= 3.0 then
        // 第一劫：离火（仿凯尔萨斯凤凰烈焰 + 焚天凤凰助战）
        set udg_SM_TribStage = 1
        set phx = CreateUnit(Player(13), 'u00C', 240.0, 7680.0, 180.0)
        if phx != null then
            call RemoveGuardPosition(phx)
            set sumHP = R2I(RMaxBJ(350.0, RMinBJ(2600.0, vMaxHP * 0.85)))
            set sumAtk = IMaxBJ(14, IMinBJ(95, R2I(I2R(vDmg) * 0.85) + 12))
            call BlzSetUnitMaxHP(phx, sumHP)
            call SetWidgetLife(phx, I2R(sumHP))
            call BlzSetUnitBaseDamage(phx, sumAtk, 0)
            call IssueTargetOrder(phx, "attack", combatV)
        endif
        call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Human\\\\FlameStrike\\\\FlameStrike1.mdl", vx, vy))
        call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Human\\\\FlameStrike\\\\FlameStrike1.mdl", 240.0, 7680.0))
        set fireDmg = RMaxBJ(25.0, RMinBJ(240.0, vMaxHP * 0.07))
        call UnitDamageTarget(combatM, combatV, fireDmg, true, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_FIRE, WEAPON_TYPE_WHOKNOWS)
        call DisplayTimedTextToPlayer(GetLocalPlayer(), 0, 0, 6.0, "|cffff5500【艮山渡劫 · 第一劫：离火！】|r 苍穹火莲绽放，【离火 · 焚天凤凰】浴火降临助战镜像！")

    elseif udg_SM_TribStage == 1 and udg_SM_TribTime >= 7.0 then
        // 第二劫：震雷（带眩晕天雷劈落本尊）
        set udg_SM_TribStage = 2
        set udg_SM_NextBoltTime = udg_SM_TribTime + 6.0
        call SM_StrikeTribulationLightning(combatM, combatV, 0.08, 30.0, 280.0)
        call DisplayTimedTextToPlayer(GetLocalPlayer(), 0, 0, 6.0, "|cff66ccff【艮山渡劫 · 第二劫：震雷！】|r 九霄紫电轰顶，带眩晕之威的劫雷劈落本尊并持续轰击！")

    elseif udg_SM_TribStage == 2 and udg_SM_TribTime >= 11.0 then
        // 第三劫：坎水（双水元素破浪助阵）
        set udg_SM_TribStage = 3
        set sumHP = R2I(RMaxBJ(260.0, RMinBJ(1800.0, vMaxHP * 0.60)))
        set sumAtk = IMaxBJ(10, IMinBJ(68, R2I(I2R(vDmg) * 0.55) + 8))
        set we1 = CreateUnit(Player(13), 'u00D', 180.0, 7880.0, 200.0)
        if we1 != null then
            call RemoveGuardPosition(we1)
            call BlzSetUnitMaxHP(we1, sumHP)
            call SetWidgetLife(we1, I2R(sumHP))
            call BlzSetUnitBaseDamage(we1, sumAtk, 0)
            call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Other\\\\CrushingWave\\\\CrushingWaveDamage.mdl", 180.0, 7880.0))
            call IssueTargetOrder(we1, "attack", combatV)
        endif
        set we2 = CreateUnit(Player(13), 'u00D', 180.0, 7480.0, 160.0)
        if we2 != null then
            call RemoveGuardPosition(we2)
            call BlzSetUnitMaxHP(we2, sumHP)
            call SetWidgetLife(we2, I2R(sumHP))
            call BlzSetUnitBaseDamage(we2, sumAtk, 0)
            call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Other\\\\CrushingWave\\\\CrushingWaveDamage.mdl", 180.0, 7480.0))
            call IssueTargetOrder(we2, "attack", combatV)
        endif
        call DisplayTimedTextToPlayer(GetLocalPlayer(), 0, 0, 6.0, "|cff00aaff【艮山渡劫 · 第三劫：坎水！】|r 寒渊波涛涌起，两尊【坎水 · 玄冥水灵】破浪助阵镜像！")

    elseif udg_SM_TribStage == 3 and udg_SM_TribTime >= 16.0 then
        // 第四劫：终极乾天 & 坤地（乾天全Buff助镜，坤地全Debuff厄尊；妖术仅持续3.0s/4.5s）
        set udg_SM_TribStage = 4
        call BuffExp_ApplyAllBuffs(null, combatM)
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\\\Spells\\\\Human\\\\Avatar\\\\AvatarCaster.mdl", combatM, "origin"))
        call BuffExp_ApplyAllDebuffs(udg_SM_Mirror, combatV)
        call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Orc\\\\EarthQuake\\\\EarthQuakeTarget.mdl", vx, vy))
        call DisplayTimedTextToPlayer(GetLocalPlayer(), 0, 0, 8.0, "|cffffcc00【艮山渡劫 · 终极劫：乾天 & 坤地！】|r 乾天垂象加持镜像全 Buff，坤地厄压本尊全 Debuff（妖术仅持续数秒，硬抗破劫即可登仙）！")

    elseif udg_SM_TribStage >= 2 and udg_SM_TribTime >= udg_SM_NextBoltTime then
        set udg_SM_NextBoltTime = udg_SM_TribTime + 6.0
        call SM_StrikeTribulationLightning(combatM, combatV, 0.06, 20.0, 220.0)
    endif

    set phx = null
    set we1 = null
    set we2 = null
    set combatV = null
    set combatM = null
endfunction

function SM_GrantAscensionReward takes unit v, integer stage returns nothing
    local integer vPid = 0
    local integer ut = 0
    local boolean isHero = false
    local integer i = 0
    local integer idx = -1
    local integer ascCnt = 1
    local real hpPct = 0.15
    local real atkPct = 0.15
    local real statPct = 0.10
    local integer minHP = 150
    local integer minAtk = 12
    local integer minStat = 6
    local real addArmor = 3.0
    local real cdMult = 0.94
    local real addSpd = 15.0
    local string tierName = "初阶兑泽洗礼"
    local integer addHP = 0
    local integer addAtk = 0
    local integer addStr = 0
    local integer addAgi = 0
    local integer addInt = 0
    local integer curLv = 0
    local integer lvGain = 0
    local integer k = 0
    local real oldCD = 0.0
    local real sc = 1.0
    local string msg = ""

    if v == null then
        return
    endif
    set vPid = GetPlayerId(GetOwningPlayer(v))
    set ut = GetUnitTypeId(v)
    set isHero = IsUnitType(v, UNIT_TYPE_HERO)

    call PauseUnit(v, false)
    call SetUnitInvulnerable(v, false)
    call UnitRemoveBuffs(v, false, true)
    call UnitResetCooldown(v)

    set i = 0
    loop
        exitwhen i >= udg_SM_AscTotal or idx != -1
        if udg_SM_AscUnits[i] == v then
            set idx = i
        endif
        set i = i + 1
    endloop
    if idx != -1 then
        set udg_SM_AscCount[idx] = udg_SM_AscCount[idx] + 1
        set ascCnt = udg_SM_AscCount[idx]
    elseif udg_SM_AscTotal < 128 then
        set udg_SM_AscUnits[udg_SM_AscTotal] = v
        set udg_SM_AscCount[udg_SM_AscTotal] = 1
        set udg_SM_AscTotal = udg_SM_AscTotal + 1
        set ascCnt = 1
    endif

    if stage >= 4 then
        if isHero then
            set hpPct = 0.60
            set atkPct = 0.60
            set minHP = 800
            set minAtk = 60
            set cdMult = 0.80
            set addSpd = 50.0
        else
            set hpPct = 1.50
            set atkPct = 1.50
            set minHP = 1200
            set minAtk = 75
            set cdMult = 0.75
            set addSpd = 60.0
        endif
        set statPct = 0.35
        set minStat = 25
        set addArmor = 12.0
        set tierName = "兑泽圆满 · 八卦登仙"
    elseif stage == 3 then
        set hpPct = 0.55
        set atkPct = 0.55
        set statPct = 0.28
        set minHP = 650
        set minAtk = 48
        set minStat = 20
        set addArmor = 9.0
        set cdMult = 0.84
        set addSpd = 42.0
        set tierName = "水火雷大成飞升"
    elseif stage == 2 then
        set hpPct = 0.45
        set atkPct = 0.45
        set statPct = 0.22
        set minHP = 500
        set minAtk = 35
        set minStat = 15
        set addArmor = 7.0
        set cdMult = 0.87
        set addSpd = 35.0
        set tierName = "雷火中成飞升"
    elseif stage == 1 then
        set hpPct = 0.30
        set atkPct = 0.30
        set statPct = 0.16
        set minHP = 300
        set minAtk = 22
        set minStat = 10
        set addArmor = 5.0
        set cdMult = 0.90
        set addSpd = 25.0
        set tierName = "离火小成飞升"
    endif

    set addHP = IMaxBJ(minHP, R2I(I2R(IMaxBJ(100, BlzGetUnitMaxHP(v))) * hpPct))
    set addAtk = IMaxBJ(minAtk, R2I(I2R(IMaxBJ(10, BlzGetUnitBaseDamage(v, 0))) * atkPct))

    if isHero then
        set curLv = GetHeroLevel(v)
        if stage >= 4 then
            set lvGain = 2
        elseif stage >= 2 then
            set lvGain = 1
        endif
        if lvGain > 0 and curLv < 10 then
            call SetHeroLevel(v, IMinBJ(10, curLv + lvGain), true)
        endif
        set addStr = IMaxBJ(minStat, R2I(I2R(IMaxBJ(10, GetHeroStr(v, false))) * statPct))
        set addAgi = IMaxBJ(minStat, R2I(I2R(IMaxBJ(10, GetHeroAgi(v, false))) * statPct))
        set addInt = IMaxBJ(minStat, R2I(I2R(IMaxBJ(10, GetHeroInt(v, false))) * statPct))
        call SetHeroStr(v, GetHeroStr(v, false) + addStr, true)
        call SetHeroAgi(v, GetHeroAgi(v, false) + addAgi, true)
        call SetHeroInt(v, GetHeroInt(v, false) + addInt, true)
    endif

    call BlzSetUnitMaxHP(v, BlzGetUnitMaxHP(v) + addHP)
    call BlzSetUnitBaseDamage(v, BlzGetUnitBaseDamage(v, 0) + addAtk, 0)
    call BlzSetUnitArmor(v, BlzGetUnitArmor(v) + addArmor)

    if isHero and vPid >= 0 and vPid <= 15 then
        if ut == 'H005' then
            set udg_Wild_SoulStacks[vPid] = udg_Wild_SoulStacks[vPid] + IMaxBJ(40, stage * 80)
            set udg_Wild_StoredManaRatio[vPid] = 1.0
            set udg_Wild_MorphCD[vPid] = 0.0
            call Wild_UpdateHeroSoulBonus(vPid)
            call Wild_UpdateSoulTooltip(vPid)
        elseif ut == 'H006' then
            set udg_Maho_MoveSpeed[vPid] = RMinBJ(522.0, udg_Maho_MoveSpeed[vPid] + addSpd)
            set udg_Maho_EggCD[vPid] = 0.0
            set udg_Maho_CCTimer[vPid] = 0.0
            set k = 0
            loop
                exitwhen k > 6
                set udg_Maho_DefAdapt[vPid * 8 + k] = RMinBJ(0.95, udg_Maho_DefAdapt[vPid * 8 + k] + 0.04 * I2R(IMaxBJ(1, stage)))
                set udg_Maho_AtkAdapt[vPid * 8 + k] = RMinBJ(0.95, udg_Maho_AtkAdapt[vPid * 8 + k] + 0.04 * I2R(IMaxBJ(1, stage)))
                set k = k + 1
            endloop
            call Maho_UpdateUI(vPid)
        elseif ut == 'H004' then
            set udg_Strain_TotalBonusHP[vPid] = udg_Strain_TotalBonusHP[vPid] + addHP
            set udg_Strain_TotalBonusAtk[vPid] = udg_Strain_TotalBonusAtk[vPid] + addAtk
            set udg_Strain_TotalBonusArmor[vPid] = udg_Strain_TotalBonusArmor[vPid] + addArmor
            call Strain_UpdateEvoUI(vPid)
        endif
    endif

    set oldCD = BlzGetUnitAttackCooldown(v, 0)
    if oldCD > 0.32 then
        call BlzSetUnitAttackCooldown(v, RMaxBJ(0.30, oldCD * cdMult), 0)
    endif
    call SetUnitMoveSpeed(v, RMinBJ(522.0, GetUnitMoveSpeed(v) + addSpd))

    if ut != 'H004' and ut != 'H005' and ut != 'H006' then
        set sc = 1.0 + 0.14 * I2R(IMinBJ(ascCnt, 3))
        call SetUnitScale(v, sc, sc, sc)
    endif

    call SetWidgetLife(v, GetUnitState(v, UNIT_STATE_MAX_LIFE))
    if GetUnitState(v, UNIT_STATE_MAX_MANA) > 0.0 then
        call SetUnitState(v, UNIT_STATE_MANA, GetUnitState(v, UNIT_STATE_MAX_MANA))
    endif

    if stage >= 1 then
        call BuffExp_ApplyAllBuffs(null, v)
        call BuffExp_GrantAuraBook(v, 60.0)
    endif

    call DestroyEffect(AddSpecialEffectTarget("Abilities\\\\Spells\\\\Human\\\\Resurrect\\\\ResurrectTarget.mdl", v, "origin"))
    call DestroyEffect(AddSpecialEffectTarget("Abilities\\\\Spells\\\\Human\\\\Avatar\\\\AvatarCaster.mdl", v, "origin"))
    call DestroyEffect(AddSpecialEffectTarget("Abilities\\\\Spells\\\\Other\\\\Levelup\\\\LevelupCaster.mdl", v, "origin"))

    set msg = "|cffffd700【兑泽飞升 · " + tierName + "！】|r |cffffcc00" + GetUnitName(v) + "|r 扛过第 |cff00ffcc" + I2S(stage) + "|r 阶艮山天劫并斩灭镜像（第 |cffff8800" + I2S(ascCnt) + "|r 次渡劫成功）！永久暴涨：|cff00ff80+" + I2S(addHP) + " 生命|r / |cffff5555+" + I2S(addAtk) + " 攻击|r / |cff66ccff+" + I2S(R2I(addArmor)) + " 护甲|r"
    if isHero then
        set msg = msg + " / |cffffcc00+" + I2S(addStr) + "/+" + I2S(addAgi) + "/+" + I2S(addInt) + " 全属性|r"
    endif
    if stage >= 1 then
        set msg = msg + "，并获 |cff00ffcc60秒 乾天护体|r！"
    else
        set msg = msg + "！"
    endif
    call DisplayTimedTextToPlayer(GetLocalPlayer(), 0, 0, 10.0, msg)
endfunction

function SM_CloseAndRelease takes integer outcome returns nothing"""

    text = replace_exact(text, "function SM_CloseAndRelease takes integer outcome returns nothing", new_helpers, "Insert Tribulation & Ascension helpers")

    # 5. Update SM_CloseAndRelease outcome == 2 (strip A062 aura book, update text) & outcome == 1 (egg/revive + SM_GrantAscensionReward) & outcome == 0 (巽风) + reset Trib vars
    old_close_body = """        call PauseUnit(m, false)
        call SetUnitInvulnerable(m, false)
        call UnitRemoveBuffs(m, false, true)
        call UnitResetCooldown(m)
        if ut == 'H005' then
            set udg_Wild_StoredManaRatio[dstPid] = 1.0
            set udg_Wild_MorphCD[dstPid] = 0.0
        elseif ut == 'H006' then
            set udg_Maho_EggCD[dstPid] = 0.0
            set udg_Maho_CCTimer[dstPid] = 0.0
        endif
        call SetWidgetLife(m, GetUnitState(m, UNIT_STATE_MAX_LIFE))
        if GetUnitState(m, UNIT_STATE_MAX_MANA) > 0.0 then
            call SetUnitState(m, UNIT_STATE_MANA, GetUnitState(m, UNIT_STATE_MAX_MANA))
        endif

        call SetUnitPosition(m, udg_SM_ReturnX, udg_SM_ReturnY)
        call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Human\\\\MassTeleport\\\\MassTeleportTarget.mdl", GetUnitX(m), GetUnitY(m)))
        call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Demon\\\\DarkPortal\\\\DarkPortalTarget.mdl", GetUnitX(m), GetUnitY(m)))
        call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Human\\\\Resurrect\\\\ResurrectTarget.mdl", GetUnitX(m), GetUnitY(m)))
        if udg_SM_ConqueredGroup != null then
            call GroupAddUnit(udg_SM_ConqueredGroup, m)
        endif
        if GetLocalPlayer() == udg_SM_CasterOwner then
            call PanCameraToTimed(GetUnitX(m), GetUnitY(m), 0.35)
            call SelectUnit(m, true)
            call PingMinimapEx(GetUnitX(m), GetUnitY(m), 5.0, 120, 220, 255, false)
        endif
        call DisplayTimedTextToPlayer(GetLocalPlayer(), 0, 0, 9.0, "|cffcc66ff【镜像夺舍 · 破山而出！】|r 封印之山内的镜像彻底击杀了本尊【|cffffcc00" + GetUnitName(m) + "|r】，现已满血满蓝携全套属性与技能破封而出，永久归属于你麾下！")
    else
        call SM_ResetCustomHeroSlot(13)
        call SM_CleanArenaUnits(Player(13), null)
        if v != null then
            set rel = SM_GetCombatHandle(v)
            call SM_CleanArenaUnits(udg_SM_VictimOwner, rel)
            set vPid = GetPlayerId(GetOwningPlayer(v))
            if vPid >= 0 and vPid <= 15 and udg_Maho_InEgg[vPid] and udg_Maho_EggUnit[vPid] != null then
                call SetUnitPosition(v, udg_SM_ReturnX, udg_SM_ReturnY)
                call SetUnitPosition(udg_Maho_EggUnit[vPid], udg_SM_ReturnX, udg_SM_ReturnY)
            elseif rel != null and not IsUnitType(rel, UNIT_TYPE_DEAD) then
                call SetUnitPosition(rel, udg_SM_ReturnX, udg_SM_ReturnY)
            endif
            call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Human\\\\MassTeleport\\\\MassTeleportTarget.mdl", udg_SM_ReturnX, udg_SM_ReturnY))
            if GetLocalPlayer() == udg_SM_VictimOwner then
                call PanCameraToTimed(udg_SM_ReturnX, udg_SM_ReturnY, 0.35)
                call SelectUnit(rel, true)
            endif
            if outcome == 1 then
                call DisplayTimedTextToPlayer(GetLocalPlayer(), 0, 0, 7.0, "|cff00ff80【破封而出！】|r |cffffcc00" + GetUnitName(v) + "|r 亲手斩灭了自己的完美镜像，成功脱出封印之山重返战场！")
            else
                call DisplayTimedTextToPlayer(GetLocalPlayer(), 0, 0, 6.0, "|cffffcc00【解封 · 破山】|r 实验小兵主动关闭了封印之山，镜像化影消散，|cffffffff" + GetUnitName(v) + "|r 已安全放归原位！")
            endif
        endif
    endif"""

    new_close_body = """        call PauseUnit(m, false)
        call SetUnitInvulnerable(m, false)
        if GetUnitAbilityLevel(m, 'A062') > 0 then
            call UnitRemoveAbility(m, 'A062')
        endif
        call UnitRemoveBuffs(m, false, true)
        call UnitResetCooldown(m)
        if ut == 'H005' then
            set udg_Wild_StoredManaRatio[dstPid] = 1.0
            set udg_Wild_MorphCD[dstPid] = 0.0
        elseif ut == 'H006' then
            set udg_Maho_EggCD[dstPid] = 0.0
            set udg_Maho_CCTimer[dstPid] = 0.0
        endif
        call SetWidgetLife(m, GetUnitState(m, UNIT_STATE_MAX_LIFE))
        if GetUnitState(m, UNIT_STATE_MAX_MANA) > 0.0 then
            call SetUnitState(m, UNIT_STATE_MANA, GetUnitState(m, UNIT_STATE_MAX_MANA))
        endif

        call SetUnitPosition(m, udg_SM_ReturnX, udg_SM_ReturnY)
        call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Human\\\\MassTeleport\\\\MassTeleportTarget.mdl", GetUnitX(m), GetUnitY(m)))
        call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Demon\\\\DarkPortal\\\\DarkPortalTarget.mdl", GetUnitX(m), GetUnitY(m)))
        call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Human\\\\Resurrect\\\\ResurrectTarget.mdl", GetUnitX(m), GetUnitY(m)))
        if udg_SM_ConqueredGroup != null then
            call GroupAddUnit(udg_SM_ConqueredGroup, m)
        endif
        if GetLocalPlayer() == udg_SM_CasterOwner then
            call PanCameraToTimed(GetUnitX(m), GetUnitY(m), 0.35)
            call SelectUnit(m, true)
            call PingMinimapEx(GetUnitX(m), GetUnitY(m), 5.0, 120, 220, 255, false)
        endif
        call DisplayTimedTextToPlayer(GetLocalPlayer(), 0, 0, 9.0, "|cffcc66ff【镜像夺舍 · 破山而出！】|r 艮山渡劫结界内的镜像彻底击杀了本尊【|cffffcc00" + GetUnitName(m) + "|r】，现已满血满蓝携全套属性与技能破封而出，永久归属于你麾下！")
    else
        call SM_ResetCustomHeroSlot(13)
        call SM_CleanArenaUnits(Player(13), null)
        if v != null then
            set vPid = GetPlayerId(GetOwningPlayer(v))
            if outcome == 1 then
                if vPid >= 0 and vPid <= 15 then
                    if udg_Maho_InEgg[vPid] then
                        call Maho_OnEggComplete(vPid)
                    elseif udg_Maho_PendingEggEnter[vPid] then
                        set udg_Maho_PendingEggEnter[vPid] = false
                        call ShowUnit(v, true)
                        call PauseUnit(v, false)
                        call SetUnitInvulnerable(v, false)
                        call SetUnitVertexColor(v, 255, 255, 255, 255)
                    endif
                endif
                if IsUnitType(v, UNIT_TYPE_DEAD) and IsUnitType(v, UNIT_TYPE_HERO) then
                    call ReviveHero(v, udg_SM_ReturnX, udg_SM_ReturnY, false)
                endif
                set rel = v
                call SM_CleanArenaUnits(udg_SM_VictimOwner, rel)
                call SetUnitPosition(rel, udg_SM_ReturnX, udg_SM_ReturnY)
                call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Human\\\\MassTeleport\\\\MassTeleportTarget.mdl", udg_SM_ReturnX, udg_SM_ReturnY))
                call SM_GrantAscensionReward(rel, udg_SM_TribStage)
                if GetLocalPlayer() == udg_SM_VictimOwner then
                    call PanCameraToTimed(udg_SM_ReturnX, udg_SM_ReturnY, 0.35)
                    call SelectUnit(rel, true)
                endif
            else
                set rel = SM_GetCombatHandle(v)
                call SM_CleanArenaUnits(udg_SM_VictimOwner, rel)
                if vPid >= 0 and vPid <= 15 and udg_Maho_InEgg[vPid] and udg_Maho_EggUnit[vPid] != null then
                    call SetUnitPosition(v, udg_SM_ReturnX, udg_SM_ReturnY)
                    call SetUnitPosition(udg_Maho_EggUnit[vPid], udg_SM_ReturnX, udg_SM_ReturnY)
                elseif rel != null and not IsUnitType(rel, UNIT_TYPE_DEAD) then
                    call SetUnitPosition(rel, udg_SM_ReturnX, udg_SM_ReturnY)
                    call UnitRemoveBuffs(rel, false, true)
                endif
                call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\NightElf\\\\Cyclone\\\\CycloneTarget.mdl", udg_SM_ReturnX, udg_SM_ReturnY))
                call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Human\\\\MassTeleport\\\\MassTeleportTarget.mdl", udg_SM_ReturnX, udg_SM_ReturnY))
                if GetLocalPlayer() == udg_SM_VictimOwner then
                    call PanCameraToTimed(udg_SM_ReturnX, udg_SM_ReturnY, 0.35)
                    call SelectUnit(rel, true)
                endif
                call DisplayTimedTextToPlayer(GetLocalPlayer(), 0, 0, 6.0, "|cffffcc00【解封 · 巽风】|r 八卦天师卷起巽风吹散艮山封印，镜像与天劫化影消散，|cffffffff" + GetUnitName(v) + "|r 已安全放归原位！")
            endif
        endif
    endif"""

    text = replace_exact(text, old_close_body, new_close_body, "SM_CloseAndRelease body")

    old_close_end = """    set udg_SM_Caster = null
    set udg_SM_CasterOwner = null
    set udg_SM_Victim = null
    set udg_SM_VictimOwner = null
    set udg_SM_Mirror = null"""

    new_close_end = """    set udg_SM_TribTime = 0.0
    set udg_SM_TribStage = 0
    set udg_SM_NextBoltTime = 0.0
    set udg_SM_Caster = null
    set udg_SM_CasterOwner = null
    set udg_SM_Victim = null
    set udg_SM_VictimOwner = null
    set udg_SM_Mirror = null"""

    text = replace_exact(text, old_close_end, new_close_end, "SM_CloseAndRelease trib reset")

    # 6. SM_DuelTickLoop -> run SM_RunTribulationStep before SM_RunMirrorAI
    old_tick = """    else
        set udg_SM_DeadCheckTimer = 0.0
        call SM_RunMirrorAI()
    endif"""

    new_tick = """    else
        set udg_SM_DeadCheckTimer = 0.0
        call SM_RunTribulationStep()
        call SM_RunMirrorAI()
    endif"""

    text = replace_exact(text, old_tick, new_tick, "SM_DuelTickLoop call SM_RunTribulationStep")

    # 7. SM_CastSealMountain strings + Trib var reset + DM_OnSpellEffect + -buffunit/-bagua
    old_cast_active = """    if udg_SM_Active then
        call DisplayTimedTextToPlayer(casterP, 0, 0, 5.0, "|cffff6600[封印术 · 山]|r 封印之山内正在决斗中！请等待分出胜负，或点击实验小兵 |[R] 解封·破山|r 提前关闭（|-mount|r 观战）。")
        set casterP = null
        return
    endif

    set tgt = Asn_GetTargetTrueUnit(tgt)
    set ut = GetUnitTypeId(tgt)
    if IsUnitType(tgt, UNIT_TYPE_DEAD) or GetWidgetLife(tgt) <= 0.405 or IsUnitType(tgt, UNIT_TYPE_STRUCTURE) or BlzIsUnitInvulnerable(tgt) or ut == 'n003' or ut == 'n005' or ut == 'u000' or ut == 'u00B' then
        call DisplayTimedTextToPlayer(casterP, 0, 0, 4.0, "|cffff6600[封印术 · 山]|r 该目标（建筑/无敌单位/自身小兵）无法被封入封印之山！")
        set casterP = null
        return
    endif

    set victimP = GetOwningPlayer(tgt)
    set udg_SM_Caster = caster
    set udg_SM_CasterOwner = casterP
    set udg_SM_Victim = tgt
    set udg_SM_VictimOwner = victimP
    set udg_SM_ReturnX = GetUnitX(tgt)
    set udg_SM_ReturnY = GetUnitY(tgt)
    set udg_SM_DeadCheckTimer = 0.0"""

    new_cast_active = """    if udg_SM_Active then
        call DisplayTimedTextToPlayer(casterP, 0, 0, 5.0, "|cffff6600[封印术 · 艮山]|r 艮山渡劫结界内正在决斗中！请等待分出胜负，或点击八卦天师 |[R] 解封·巽风|r 提前关闭（|-mount|r 观战）。")
        set casterP = null
        return
    endif

    set tgt = Asn_GetTargetTrueUnit(tgt)
    set ut = GetUnitTypeId(tgt)
    if IsUnitType(tgt, UNIT_TYPE_DEAD) or GetWidgetLife(tgt) <= 0.405 or IsUnitType(tgt, UNIT_TYPE_STRUCTURE) or BlzIsUnitInvulnerable(tgt) or ut == 'n003' or ut == 'n005' or ut == 'u000' or ut == 'u00B' then
        call DisplayTimedTextToPlayer(casterP, 0, 0, 4.0, "|cffff6600[封印术 · 艮山]|r 该目标（建筑/无敌单位/自身八卦天师）无法被封入艮山结界！")
        set casterP = null
        return
    endif

    set victimP = GetOwningPlayer(tgt)
    set udg_SM_Caster = caster
    set udg_SM_CasterOwner = casterP
    set udg_SM_Victim = tgt
    set udg_SM_VictimOwner = victimP
    set udg_SM_ReturnX = GetUnitX(tgt)
    set udg_SM_ReturnY = GetUnitY(tgt)
    set udg_SM_DeadCheckTimer = 0.0
    set udg_SM_TribTime = 0.0
    set udg_SM_TribStage = 0
    set udg_SM_NextBoltTime = 0.0"""

    text = replace_exact(text, old_cast_active, new_cast_active, "SM_CastSealMountain header")

    old_cast_msg = """    call DisplayTimedTextToPlayer(GetLocalPlayer(), 0, 0, 9.0, "|cffcc66ff【封印术 · 山！】|r 【|cffffcc00" + GetUnitName(tgt) + "|r】已被无视魔免封入孤立的封印之山，与全属性、全技能、全AI镜像展开生死决斗！（输入 |-mount|r 观战，按 |[R]|r 可随时破山解封）")"""

    new_cast_msg = """    call DisplayTimedTextToPlayer(GetLocalPlayer(), 0, 0, 9.0, "|cffcc66ff【封印术 · 艮山！】|r 【|cffffcc00" + GetUnitName(tgt) + "|r】已被无视魔免封入孤立【艮山】，不仅要死斗全属性/全技能/全AI镜像，还将迎来离火、震雷、坎水、终极乾天坤地四重天劫！扛劫斩镜必获【兑泽飞升】！（|-mount|r 观战，|[R]|r 巽风解封）")"""

    text = replace_exact(text, old_cast_msg, new_cast_msg, "SM_CastSealMountain cast notice")

    old_dm_r = """            call DisplayTimedTextToPlayer(GetOwningPlayer(caster), 0, 0, 4.0, "|cffaaaaaa[解封 · 破山]|r 当前封印之山内没有被封印的单位。")"""
    new_dm_r = """            call DisplayTimedTextToPlayer(GetOwningPlayer(caster), 0, 0, 4.0, "|cffaaaaaa[解封 · 巽风]|r 当前艮山渡劫结界内没有被封印的单位。")"""
    text = replace_exact(text, old_dm_r, new_dm_r, "DM_OnSpellEffect R empty msg")

    old_chat_cmd = """    elseif s == "-buffunit" then"""
    new_chat_cmd = """    elseif s == "-buffunit" or s == "-bagua" then"""
    text = replace_exact(text, old_chat_cmd, new_chat_cmd, "Chat command -bagua alias")

    old_chat_msg = """            call DisplayTimedTextToPlayer(p, 0, 0, 7.0, "|cff00ffcc【实验单位已召唤】|r 已为你部署一只新的【实验小兵 · 万象状态师】：[Q] 全Buff / [W] 全Debuff / [E] 封印术·山 / [R] 解封·破山！")"""
    new_chat_msg = """            call DisplayTimedTextToPlayer(p, 0, 0, 7.0, "|cff00ffcc【实验单位已召唤】|r 已为你部署一只新的【八卦天师 · 实验小兵】：[Q] 八卦·乾天 / [W] 八卦·坤地 / [E] 封印术·艮山 / [R] 解封·巽风！")"""
    text = replace_exact(text, old_chat_msg, new_chat_msg, "Chat command spawn notice")

    out = text.replace("\n", "\r\n") if has_crlf else text
    with open(J_PATH, "wb") as f:
        f.write(out.encode("utf-8"))

    print("Successfully applied v7.0 Bagua Tribulation & Ascension patches to payload/war3map.j!")


if __name__ == "__main__":
    main()
