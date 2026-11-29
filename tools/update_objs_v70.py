# -*- coding: utf-8 -*-
"""
v7.0 对象数据补丁：
- 将 [u00B] 改为放大版死灵巫师模型【八卦天师 · 实验小兵】，更新八卦技能表 A060,A061,A083,A084
- 新增渡劫召唤单位 [u00C] 离火·焚天凤凰（继承 Kael 凤凰 hphx）与 [u00D] 坎水·玄冥水灵（继承 hwt3）
- 更新 [A060] 八卦·乾天、[A061] 八卦·坤地、[A082] 妖术持续时间缩至 4.5s/3.0s、[A083] 封印术·艮山、[A084] 解封·巽风
- 新增 [A085] 天劫·震雷引（瞬发真实眩晕雷击）
- 调用 w2l.exe obj 编译并提取至 payload/war3map.w3u 与 payload/war3map.w3a
"""
import os
import re
import subprocess

ROOT = r"C:\Users\wyh\.gemini\antigravity\scratch\feralas_hero"
TPL_DIR = os.path.join(ROOT, "factory_tpl")
UNIT_INI = os.path.join(TPL_DIR, "table", "unit.ini")
ABIL_INI = os.path.join(TPL_DIR, "table", "ability.ini")
W2L_EXE = os.path.join(ROOT, "tools", "w3x2lni", "w2l.exe")
STORM_DLL = os.path.join(ROOT, "tools", "StormLibSharp.dll")
PAYLOAD_DIR = os.path.join(ROOT, "payload")

NEW_UNITS = r'''[u00B]
_parent = "unec"
Name = "八卦天师 · 实验小兵"
Ubertip = "【实验测试单位】放大版死灵巫师模型（八卦天师）：|n- |cff00ff80[Q] 八卦 · 乾天|r：9 大满级光环 + 9 大主动增益（45秒，不含魔免）；|n- |cffff3366[W] 八卦 · 坤地|r：14 重纯净零伤害负面减益（妖术仅持续数秒）；|n- |cffcc66ff[E] 封印术 · 艮山（无视魔免）|r：封入孤立艮山结界与全属性/全技能/全AI镜像死斗，并降下离火、震雷、坎水与终极乾天坤地四重天劫！扛劫斩镜可获【兑泽飞升】；|n- |cffffcc00[R] 解封 · 巽风|r：吹散艮山封印与天劫并释放本尊（镜像消失）。"
Art = "ReplaceableTextures\\CommandButtons\\BTNNecromancer.blp"
"Art:hd" = "ReplaceableTextures\\CommandButtons\\BTNNecromancer.blp"
"Art:sd" = "ReplaceableTextures\\CommandButtons\\BTNNecromancer.blp"
file = "units\\undead\\Necromancer\\Necromancer"
"file:hd" = "units\\undead\\Necromancer\\Necromancer"
"file:sd" = "units\\undead\\Necromancer\\Necromancer"
unitSound = "Necromancer"
modelScale = 1.40
scale = 1.55
HP = 650
regenHP = 2.0
def = 4.0
spd = 320
manaN = 500
mana0 = 500
regenMana = 5.0
dmgplus1 = 18
cool1 = 1.50
foodCost = 0
goldcost = 0
lumbercost = 0
level = 3
abilList = "A060,A061,A083,A084"

[u00C]
_parent = "hphx"
Name = "离火 · 焚天凤凰"
Ubertip = "【艮山渡劫 · 离火劫】仿凯尔萨斯终极烈焰所化之涅槃凤凰，附带自动凤凰烈焰与化蛋重生。"
modelScale = 1.15
foodCost = 0
goldcost = 0
lumbercost = 0

[u00D]
_parent = "hwt3"
Name = "坎水 · 玄冥水灵"
Ubertip = "【艮山渡劫 · 坎水劫】自艮山寒渊凝结的玄冥水元素，协助镜像夹击渡劫者。"
modelScale = 1.15
foodCost = 0
goldcost = 0
lumbercost = 0
'''

NEW_A060 = r'''[A060]
_parent = "ANcl"
Name = "八卦 · 乾天"
Hotkey = "Q"
Buttonpos_1 = 0
Buttonpos_2 = 2
levels = 1
hero = 0
item = 0
checkdep = 0
Requires = ""
Art = "ReplaceableTextures\\CommandButtons\\BTNResurrection.blp"
"Art:hd" = "ReplaceableTextures\\CommandButtons\\BTNResurrection.blp"
"Art:sd" = "ReplaceableTextures\\CommandButtons\\BTNResurrection.blp"
CasterArt = ""
"CasterArt:hd" = ""
"CasterArt:sd" = ""
EffectArt = ""
"EffectArt:hd" = ""
"EffectArt:sd" = ""
TargetArt = ""
"TargetArt:hd" = ""
"TargetArt:sd" = ""
DataA = {1 = 0.0}
DataB = {1 = 1}
DataC = {1 = 1}
DataD = {1 = 0.0}
DataE = {1 = 0}
DataF = {1 = "holybolt"}
Order = "holybolt"
Rng = {1 = 900.0}
Cost = {1 = 0}
Cool = {1 = 3.0}
Cast = {1 = 0.0}
targs = {1 = "air,ground,friend,self,enemy,neutral,organic,mechanical"}
Tip = "|cff00ff80八卦 · 乾天|r(|cffffcc00Q|r)"
Ubertip = "乾天垂象 · 全正面强化（|cffffcc00不含魔免|r，不外泄给周围单位）：|n- |cff00ffcc9 大满级自身光环（45秒）|r：专注/辉煌/耐久/邪恶/吸血/荆棘/强击/命令/科多战鼓；|n- |cff00ff809 大经典主动增益|r：嗜血、心灵之火、邪恶狂热、霜冻护甲、咆哮、返老还童、闪电护盾、灵魂链、隐身术。"'''

NEW_A061 = r'''[A061]
_parent = "ANcl"
Name = "八卦 · 坤地"
Hotkey = "W"
Buttonpos_1 = 1
Buttonpos_2 = 2
levels = 1
hero = 0
item = 0
checkdep = 0
Requires = ""
Art = "ReplaceableTextures\\CommandButtons\\BTNEarthquake.blp"
"Art:hd" = "ReplaceableTextures\\CommandButtons\\BTNEarthquake.blp"
"Art:sd" = "ReplaceableTextures\\CommandButtons\\BTNEarthquake.blp"
CasterArt = ""
"CasterArt:hd" = ""
"CasterArt:sd" = ""
EffectArt = ""
"EffectArt:hd" = ""
"EffectArt:sd" = ""
TargetArt = ""
"TargetArt:hd" = ""
"TargetArt:sd" = ""
DataA = {1 = 0.0}
DataB = {1 = 1}
DataC = {1 = 1}
DataD = {1 = 0.0}
DataE = {1 = 0}
DataF = {1 = "cripple"}
Order = "cripple"
Rng = {1 = 900.0}
Cost = {1 = 0}
Cool = {1 = 3.0}
Cast = {1 = 0.0}
targs = {1 = "air,ground,enemy,friend,self,neutral,organic,mechanical"}
Tip = "|cffff3366八卦 · 坤地|r(|cffffcc00W|r)"
Ubertip = "坤地厄压 · 全负面减益（纯净 14 重零伤害减益，妖术变小动物仅持续 3~4.5 秒，绝不永久变羊）：|n令目标瞬间同时承受 |cffff664414 重经典 Debuff|r：残废、减速、诅咒、精灵之火、酸液炸弹、恐怖嚎叫、醉酒云雾、沉默术、灵魂燃烧、暗影突袭、纠缠根须、寒冰霜冻、诱捕网、妖术！"'''

NEW_A082 = r'''[A082]
_parent = "AOhx"
Name = "实验诅咒 · 妖术"
levels = 1
hero = 0
item = 0
checkdep = 0
Requires = ""
Cost = {1 = 0}
Cool = {1 = 0.0}
Cast = {1 = 0.0}
Rng = {1 = 9999.0}
Dur = {1 = 4.5}
HeroDur = {1 = 3.0}
DataA = {1 = 99}
targs = {1 = "air,ground,enemy,neutral,organic,mechanical"}'''

NEW_ABILS_TAIL = r'''[A083]
_parent = "ANcl"
Name = "封印术 · 艮山"
Hotkey = "E"
Buttonpos_1 = 2
Buttonpos_2 = 2
levels = 1
hero = 0
item = 0
checkdep = 0
Requires = ""
Art = "ReplaceableTextures\\CommandButtons\\BTNMountainGiant.blp"
"Art:hd" = "ReplaceableTextures\\CommandButtons\\BTNMountainGiant.blp"
"Art:sd" = "ReplaceableTextures\\CommandButtons\\BTNMountainGiant.blp"
CasterArt = ""
"CasterArt:hd" = ""
"CasterArt:sd" = ""
EffectArt = ""
"EffectArt:hd" = ""
"EffectArt:sd" = ""
TargetArt = ""
"TargetArt:hd" = ""
"TargetArt:sd" = ""
DataA = {1 = 0.0}
DataB = {1 = 1}
DataC = {1 = 13}
DataD = {1 = 0.0}
DataE = {1 = 0}
DataF = {1 = "banish"}
Order = "banish"
Rng = {1 = 900.0}
Cost = {1 = 0}
Cool = {1 = 3.0}
Cast = {1 = 0.0}
targs = {1 = "air,ground,enemy,friend,self,neutral,organic,mechanical"}
Tip = "|cffcc66ff封印术 · 艮山|r(|cffffcc00E|r) |cffffcc00[无视魔免]|r"
Ubertip = "【无视魔免 · 八卦渡劫】将目标封入孤立【艮山】结界与全属性/全技能/全AI镜像死斗，并依次降下四重天劫：|n- |cffff55003秒 第一劫·离火|r：烈焰爆发并召唤仿凯尔萨斯【离火·焚天凤凰】；|n- |cff66ccff7秒 第二劫·震雷|r：真实眩晕天雷持续劈落；|n- |cff00aaff11秒 第三劫·坎水|r：寒渊涌出两尊【坎水·玄冥水灵】；|n- |cffffcc0016秒 终极乾天 & 坤地|r：乾天全Buff加持镜像，坤地全Debuff厄压本尊（妖术仅持续数秒）；|n- 若本尊扛过天劫斩杀镜像，将获【兑泽飞升】永久大幅强化；若镜像胜出则满状态归己方！输入 -mount 观战。"

[A084]
_parent = "ANcl"
Name = "解封 · 巽风"
Hotkey = "R"
Buttonpos_1 = 3
Buttonpos_2 = 2
levels = 1
hero = 0
item = 0
checkdep = 0
Requires = ""
Art = "ReplaceableTextures\\CommandButtons\\BTNTornado.blp"
"Art:hd" = "ReplaceableTextures\\CommandButtons\\BTNTornado.blp"
"Art:sd" = "ReplaceableTextures\\CommandButtons\\BTNTornado.blp"
CasterArt = ""
"CasterArt:hd" = ""
"CasterArt:sd" = ""
EffectArt = ""
"EffectArt:hd" = ""
"EffectArt:sd" = ""
TargetArt = ""
"TargetArt:hd" = ""
"TargetArt:sd" = ""
DataA = {1 = 0.0}
DataB = {1 = 0}
DataC = {1 = 1}
DataD = {1 = 0.0}
DataE = {1 = 0}
DataF = {1 = "tranquility"}
Order = "tranquility"
Cost = {1 = 0}
Cool = {1 = 1.0}
Cast = {1 = 0.0}
Tip = "|cffffcc00解封 · 巽风|r(|cffffcc00R|r)"
Ubertip = "卷起巽风吹散【艮山】封印：立刻销毁山内镜像与全部渡劫召唤物（离火凤凰/坎水水灵），将仍存活的本尊安全送回原位。"

[A085]
_parent = "AHtb"
Name = "天劫 · 震雷引"
levels = 1
hero = 0
item = 0
checkdep = 0
Requires = ""
Art = "ReplaceableTextures\\CommandButtons\\BTNMonsoon.blp"
"Art:hd" = "ReplaceableTextures\\CommandButtons\\BTNMonsoon.blp"
"Art:sd" = "ReplaceableTextures\\CommandButtons\\BTNMonsoon.blp"
Missileart = ""
"Missileart:hd" = ""
"Missileart:sd" = ""
Missilespeed = 99999
Cost = {1 = 0}
Cool = {1 = 0.0}
Cast = {1 = 0.0}
Rng = {1 = 9999.0}
DataA = {1 = 1.0}
Dur = {1 = 2.0}
HeroDur = {1 = 1.5}
targs = {1 = "air,ground,enemy,neutral,organic,mechanical"}
'''


def strip_from_section(text: str, section_id: str) -> str:
    idx = text.find(f"\n[{section_id}]")
    if idx < 0:
        if text.startswith(f"[{section_id}]"):
            idx = 0
        else:
            return text
    return text[:idx].rstrip() + "\n"


def replace_section(text: str, section_id: str, new_block: str) -> str:
    pattern = re.compile(rf"(?ms)^\[{re.escape(section_id)}\]\n.*?(?=\n\[|\Z)")
    matches = pattern.findall(text)
    assert len(matches) == 1, f"[{section_id}] expected 1 section match, got {len(matches)}"
    return pattern.sub(lambda _: new_block.strip(), text, count=1)


def main() -> None:
    with open(UNIT_INI, "r", encoding="utf-8") as f:
        u_txt = f.read().replace("\r\n", "\n")
    assert "[u00A]" in u_txt and "[n005]" in u_txt and "[u00B]" in u_txt, "Missing expected base units in unit.ini!"
    u_txt = strip_from_section(u_txt, "u00B")
    u_txt = u_txt.rstrip() + "\n\n" + NEW_UNITS.strip() + "\n"
    with open(UNIT_INI, "w", encoding="utf-8", newline="\r\n") as f:
        f.write(u_txt)

    with open(ABIL_INI, "r", encoding="utf-8") as f:
        a_txt = f.read().replace("\r\n", "\n")
    assert "[A05A]" in a_txt and "[A060]" in a_txt and "[A061]" in a_txt and "[A082]" in a_txt, "Missing expected base abilities in ability.ini!"
    a_txt = replace_section(a_txt, "A060", NEW_A060)
    a_txt = replace_section(a_txt, "A061", NEW_A061)
    a_txt = replace_section(a_txt, "A082", NEW_A082)
    a_txt = strip_from_section(a_txt, "A083")
    a_txt = a_txt.rstrip() + "\n\n" + NEW_ABILS_TAIL.strip() + "\n"
    with open(ABIL_INI, "w", encoding="utf-8", newline="\r\n") as f:
        f.write(a_txt)

    tmp_w3x = os.path.join(ROOT, "tmp_v70_objs.w3x")
    if os.path.exists(tmp_w3x):
        os.remove(tmp_w3x)
    res = subprocess.run(
        [W2L_EXE, "obj", TPL_DIR, tmp_w3x],
        cwd=os.path.dirname(W2L_EXE),
        input=b"y\ny\n",
        capture_output=True,
        timeout=30,
    )
    if res.returncode != 0 or not os.path.exists(tmp_w3x):
        raise RuntimeError(
            f"w2l obj failed rc={res.returncode}: "
            f"{res.stdout.decode('utf-8','replace')} | {res.stderr.decode('utf-8','replace')}"
        )

    w3u_out = os.path.join(PAYLOAD_DIR, "war3map.w3u")
    w3a_out = os.path.join(PAYLOAD_DIR, "war3map.w3a")
    ps = rf'''
$ErrorActionPreference = 'Stop'
$asm = [Reflection.Assembly]::LoadFrom('{STORM_DLL}')
$mpq = New-Object StormLibSharp.MpqArchive('{tmp_w3x}', [System.IO.FileAccess]::Read)
$mpq.ExtractFile('war3map.w3u', '{w3u_out}')
$mpq.ExtractFile('war3map.w3a', '{w3a_out}')
$mpq.Dispose()
'''
    ps_res = subprocess.run(
        [r"C:\Windows\SysWOW64\WindowsPowerShell\v1.0\powershell.exe", "-NoProfile", "-Command", ps],
        capture_output=True, text=True, timeout=20,
    )
    if ps_res.returncode != 0:
        raise RuntimeError(f"Extract failed: {ps_res.stderr}")
    if os.path.exists(tmp_w3x):
        os.remove(tmp_w3x)

    w3u_sz = os.path.getsize(w3u_out)
    w3a_sz = os.path.getsize(w3a_out)
    assert w3u_sz > 14418, f"Expected w3u > 14418 B (v6.9 size), got {w3u_sz}"
    assert w3a_sz > 78901, f"Expected w3a > 78901 B (v6.9 size), got {w3a_sz}"
    print(f"[ok] Compiled & extracted v7.0 objs: w3u={w3u_sz} B, w3a={w3a_sz} B")


if __name__ == "__main__":
    main()
