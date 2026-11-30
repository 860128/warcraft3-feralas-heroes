# -*- coding: utf-8 -*-


def update_readme():
    with open('README.md', 'rb') as f:
        data = f.read()

    has_bom = data.startswith(b'\xef\xbb\xbf')
    text = data[3:].decode('utf-8') if has_bom else data.decode('utf-8')
    is_crlf = '\r\n' in text
    text = text.replace('\r\n', '\n')

    old_ver = "**当前版本：测试版v7.0 (Release v7.0)**"
    new_ver = "**当前版本：测试版v7.1 (Release v7.1)**"
    assert old_ver in text, "Missing old version header"
    text = text.replace(old_ver, new_ver, 1)

    anchor = "\n---\n\n## 10. 魔兽争霸III引擎避坑指南与开发铁律"
    sec_911 = """
### 9.11 【八卦 · 乾天】移除灵魂链与邪恶狂热零自伤修复 (`v7.1`)
- **彻底移除 `[Q]` 八卦·乾天中的灵魂链 (`A073`)**：`BuffExp_ApplyAllBuffs` 不再对目标及周围友军施加灵魂链（改为 9 大满级光环 + 8 大主动增益），避免队友进艮山渡劫时隔空把基地旁的八卦天师或友军分摊扣至 `1` 血。
- **邪恶狂热零扣血 (`A06E`, `DataB = 0.0`)**：消除原版 `Auhf` 每秒 `-2` 生命致命自伤副作用，仅保留 `+75%` 攻速增益，杜绝低血量友军拍下 `[Q]` 后瞬间自伤致死。
- **入山前强制断链 (`SM_CastSealMountain`)**：单位投入【艮山】前调用 `UnitRemoveAbility(tgt, 'Bspl')`，防止外源（如牛头人灵魂行者）灵魂链跨结界传递伤害。
"""
    assert anchor in text, "Missing anchor before Section 10"
    text = text.replace(anchor, "\n" + sec_911.strip() + "\n" + anchor, 1)

    out_text = text.replace('\n', '\r\n') if is_crlf else text
    out_bytes = (b'\xef\xbb\xbf' if has_bom else b'') + out_text.encode('utf-8')
    with open('README.md', 'wb') as f:
        f.write(out_bytes)
    print("README.md successfully updated for v7.1!")


if __name__ == '__main__':
    update_readme()
