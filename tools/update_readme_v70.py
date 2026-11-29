# -*- coding: utf-8 -*-


def update_readme():
    with open('README.md', 'rb') as f:
        data = f.read()

    has_bom = data.startswith(b'\xef\xbb\xbf')
    text = data[3:].decode('utf-8') if has_bom else data.decode('utf-8')
    is_crlf = '\r\n' in text
    text = text.replace('\r\n', '\n')

    old_ver = "**当前版本：测试版v6.10 (Release v6.10)**"
    new_ver = "**当前版本：测试版v7.0 (Release v7.0)**"
    assert old_ver in text, "Missing old version header"
    text = text.replace(old_ver, new_ver, 1)

    anchor = "\n---\n\n## 10. 魔兽争霸III引擎避坑指南与开发铁律"
    sec_910 = """
### 9.10 【八卦天师 · 实验小兵】(`u00B`) 死灵巫师重做与艮山四重渡劫飞升 (`v7.0`)
- **单位外观与定位重构 (`u00B`, `_parent = "unec"`)**：
  - 将原人族步兵模型重做为**放大版死灵巫师 (`modelScale = 1.40`, `scale = 1.55`)**，命名 **八卦天师 · 实验小兵**，依然保留 `0` 人口、`0` 金木消耗的实验小兵定位（`-buffunit` 或 `-bagua` 可再次召唤）。
- **八卦全卦象技能体系**：
  - **`[Q]` 八卦 · 乾天 (`A060`)**：乾天垂象强化所有（9 大满级自身光环 + 9 大主动正面增益，45 秒，不含魔免）。
  - **`[W]` 八卦 · 坤地 (`A061`)**：坤地厄压削弱所有（14 重纯净零伤害 Debuff；特将 `[A082]` 妖术变小动物缩至普通 `4.5s` / 英雄 `3.0s`，杜绝永久变羊无解僵局）。
  - **`[E]` 封印术 · 艮山 (`A083`, 无视魔免)**：封入孤立艮山渡劫结界，与满血满蓝镜像死斗，并在 `SM_RunTribulationStep` 中依序降下四重天劫：
    1. **3 秒 第一劫 · 离火**：烈焰爆燃并召唤 `[u00C]` **离火 · 焚天凤凰**（继承凯尔萨斯 `hphx`，自带凤凰烈焰与化蛋重生）；
    2. **7 秒 第二劫 · 震雷**（此后每 `6s` 续劈）：马甲施放 `[A085]` **天劫 · 震雷引**（真实眩晕：英雄 `1.5s` / 普通 `2.0s` + 百分比雷伤）；
    3. **11 秒 第三劫 · 坎水**：浪涌召唤 2 尊 `[u00D]` **坎水 · 玄冥水灵**（继承 `hwt3`）夹击本尊；
    4. **16 秒 第四劫 · 终极乾天 & 坤地**：对镜像施加乾天全 Buff（夺舍出山时清理 `A062` 防永久泄漏），对本尊施加坤地 14 重全 Debuff（妖术仅持续数秒，可硬抗挺过）。
  - **`[R]` 解封 · 巽风 (`A084`)**：吹散艮山封印、销毁镜像与离火/坎水渡劫召唤物，净化天劫残余状态并送回本尊。
  - **第八卦 · 兑泽渡劫飞升 (`SM_GrantAscensionReward`)**：若本尊在【艮山】扛住天劫并斩杀镜像胜出（`outcome == 1`），依据所渡劫阶数（`0~4` 阶）获得巨额永久属性飞升（永久生命/攻击/护甲/移速/攻速与英雄三围暴涨，兼容万灵 `udg_Wild_SoulStacks`、魔虚罗自适应上限 `0.95` 与虫皇进化加成），回满状态并获 60 秒乾天护体！
"""
    assert anchor in text, "Missing anchor before Section 10"
    text = text.replace(anchor, "\n" + sec_910.strip() + "\n" + anchor, 1)

    out_text = text.replace('\n', '\r\n') if is_crlf else text
    out_bytes = (b'\xef\xbb\xbf' if has_bom else b'') + out_text.encode('utf-8')
    with open('README.md', 'wb') as f:
        f.write(out_bytes)
    print("README.md successfully updated for v7.0!")


if __name__ == '__main__':
    update_readme()
