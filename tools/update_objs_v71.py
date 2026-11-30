# -*- coding: utf-8 -*-
"""
v7.1 对象数据补丁：
- [u00B] Ubertip: 9 大主动增益 -> 8 大主动增益（无灵魂链/无扣血）
- [A060] Ubertip: 移除灵魂链说明，标明邪恶狂热零扣血
- [A06E] (Auhf 邪恶狂热): DataB 从 2.0 改为 0.0，彻底取消每秒自伤扣血副作用
- 编译并提取至 payload/war3map.w3u 与 payload/war3map.w3a
"""
import os
import subprocess

ROOT = r"C:\Users\wyh\.gemini\antigravity\scratch\feralas_hero"
TPL_DIR = os.path.join(ROOT, "factory_tpl")
UNIT_INI = os.path.join(TPL_DIR, "table", "unit.ini")
ABIL_INI = os.path.join(TPL_DIR, "table", "ability.ini")
W2L_EXE = os.path.join(ROOT, "tools", "w3x2lni", "w2l.exe")
STORM_DLL = os.path.join(ROOT, "tools", "StormLibSharp.dll")
PAYLOAD_DIR = os.path.join(ROOT, "payload")


def replace_exact(text: str, old: str, new: str, label: str) -> str:
    cnt = text.count(old)
    if cnt != 1:
        raise RuntimeError(f"[{label}] expected 1 match, got {cnt}")
    return text.replace(old, new, 1)


def main() -> None:
    with open(UNIT_INI, "r", encoding="utf-8") as f:
        u_txt = f.read().replace("\r\n", "\n")

    u_txt = replace_exact(
        u_txt,
        "[Q] 八卦 · 乾天|r：9 大满级光环 + 9 大主动增益（45秒，不含魔免）；",
        "[Q] 八卦 · 乾天|r：9 大满级光环 + 8 大主动增益（45秒，无灵魂链/无扣血/不含魔免）；",
        "unit.ini [u00B] Ubertip",
    )
    with open(UNIT_INI, "w", encoding="utf-8", newline="\r\n") as f:
        f.write(u_txt)

    with open(ABIL_INI, "r", encoding="utf-8") as f:
        a_txt = f.read().replace("\r\n", "\n")

    a_txt = replace_exact(
        a_txt,
        'Ubertip = "乾天垂象 · 全正面强化（|cffffcc00不含魔免|r，不外泄给周围单位）：|n- |cff00ffcc9 大满级自身光环（45秒）|r：专注/辉煌/耐久/邪恶/吸血/荆棘/强击/命令/科多战鼓；|n- |cff00ff809 大经典主动增益|r：嗜血、心灵之火、邪恶狂热、霜冻护甲、咆哮、返老还童、闪电护盾、灵魂链、隐身术。"',
        'Ubertip = "乾天垂象 · 全正面强化（|cffffcc00不含魔免、无灵魂链/无自伤|r，不外泄给周围单位）：|n- |cff00ffcc9 大满级自身光环（45秒）|r：专注/辉煌/耐久/邪恶/吸血/荆棘/强击/命令/科多战鼓；|n- |cff00ff808 大经典主动增益|r：嗜血、心灵之火、邪恶狂热(零扣血)、霜冻护甲、咆哮、返老还童、闪电护盾、隐身术。"',
        "ability.ini [A060] Ubertip",
    )

    old_a06e = """[A06E]
_parent = "Auhf"
Name = "实验增益 · 邪恶狂热"
levels = 1
hero = 0
item = 0
checkdep = 0
Requires = ""
Cost = {1 = 0}
Cool = {1 = 0.0}
Cast = {1 = 0.0}
Rng = {1 = 9999.0}
Dur = {1 = 45.0}
HeroDur = {1 = 45.0}
DataA = {1 = 0.75}
DataB = {1 = 2.0}"""

    new_a06e = """[A06E]
_parent = "Auhf"
Name = "实验增益 · 邪恶狂热"
levels = 1
hero = 0
item = 0
checkdep = 0
Requires = ""
Cost = {1 = 0}
Cool = {1 = 0.0}
Cast = {1 = 0.0}
Rng = {1 = 9999.0}
Dur = {1 = 45.0}
HeroDur = {1 = 45.0}
DataA = {1 = 0.75}
DataB = {1 = 0.0}"""

    a_txt = replace_exact(a_txt, old_a06e, new_a06e, "ability.ini [A06E] DataB=0.0")
    with open(ABIL_INI, "w", encoding="utf-8", newline="\r\n") as f:
        f.write(a_txt)

    tmp_w3x = os.path.join(ROOT, "tmp_v71_objs.w3x")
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
    assert w3u_sz >= 14900, f"Unexpected w3u size: {w3u_sz}"
    assert w3a_sz >= 79500, f"Unexpected w3a size: {w3a_sz}"
    print(f"[ok] Compiled & extracted v7.1 objs: w3u={w3u_sz} B, w3a={w3a_sz} B")


if __name__ == "__main__":
    main()
