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

    # 1. Remove Spirit Link ('A073') from BuffExp_ApplyAllBuffs and update text to 8 buffs
    old_buffs = """    // 施加 9 大经典主动强化 Buff（严格不含魔免，且隐藏光环不外泄周围）
    call BuffExp_CastTarget(owner, tgt, 'A06C', "bloodlust")
    call BuffExp_CastTarget(owner, tgt, 'A06D', "innerfire")
    call BuffExp_CastTarget(owner, tgt, 'A06E', "unholyfrenzy")
    call BuffExp_CastTarget(owner, tgt, 'A06F', "frostarmor")
    call BuffExp_CastImmediate(owner, tx, ty, 'A070', "roar")
    call BuffExp_CastTarget(owner, tgt, 'A071', "rejuvination")
    call BuffExp_CastTarget(owner, tgt, 'A072', "lightningshield")
    call BuffExp_CastTarget(owner, tgt, 'A073', "spiritlink")
    call BuffExp_CastTarget(owner, tgt, 'A074', "invisibility")

    call DestroyEffect(AddSpecialEffectTarget("Abilities\\\\Spells\\\\Human\\\\Resurrect\\\\ResurrectTarget.mdl", tgt, "origin"))
    if caster != null then
        call DisplayTimedTextToPlayer(GetOwningPlayer(caster), 0, 0, 7.0, "|cff00ff80【八卦 · 乾天！】|r |cffffcc00" + GetUnitName(tgt) + "|r 已得乾天垂象，获得 9 大满级光环 + 9 大主动强化（持续 45 秒，不含魔免）！")
    endif"""

    new_buffs = """    // 施加 8 大经典主动强化 Buff（严格不含魔免、移除灵魂链，且隐藏光环不外泄周围）
    call BuffExp_CastTarget(owner, tgt, 'A06C', "bloodlust")
    call BuffExp_CastTarget(owner, tgt, 'A06D', "innerfire")
    call BuffExp_CastTarget(owner, tgt, 'A06E', "unholyfrenzy")
    call BuffExp_CastTarget(owner, tgt, 'A06F', "frostarmor")
    call BuffExp_CastImmediate(owner, tx, ty, 'A070', "roar")
    call BuffExp_CastTarget(owner, tgt, 'A071', "rejuvination")
    call BuffExp_CastTarget(owner, tgt, 'A072', "lightningshield")
    call BuffExp_CastTarget(owner, tgt, 'A074', "invisibility")

    call DestroyEffect(AddSpecialEffectTarget("Abilities\\\\Spells\\\\Human\\\\Resurrect\\\\ResurrectTarget.mdl", tgt, "origin"))
    if caster != null then
        call DisplayTimedTextToPlayer(GetOwningPlayer(caster), 0, 0, 7.0, "|cff00ff80【八卦 · 乾天！】|r |cffffcc00" + GetUnitName(tgt) + "|r 已得乾天垂象，获得 9 大满级光环 + 8 大主动强化（持续 45 秒，无灵魂链，不含魔免）！")
    endif"""

    text = replace_exact(text, old_buffs, new_buffs, "BuffExp_ApplyAllBuffs remove Spirit Link")

    # 2. Sever any external 'Bspl' Spirit Link before entering Seal Mountain
    old_sm_enter = """    set vPid = GetPlayerId(victimP)
    set combatV = SM_GetCombatHandle(tgt)"""

    new_sm_enter = """    call UnitRemoveAbility(tgt, 'Bspl')
    set vPid = GetPlayerId(victimP)
    set combatV = SM_GetCombatHandle(tgt)"""

    text = replace_exact(text, old_sm_enter, new_sm_enter, "SM_CastSealMountain clear Bspl")

    out = text.replace("\n", "\r\n") if has_crlf else text
    with open(J_PATH, "wb") as f:
        f.write(out.encode("utf-8"))

    print("Successfully applied v7.1 patches to payload/war3map.j!")


if __name__ == "__main__":
    main()
