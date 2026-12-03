#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""X10n0251《御注圆觉经》注文层提取（task47 专用）。

归档纯文本曾按 parse_cbeta_xml.py 把 <note> 整块删除，御注双行夹注随之丢失。
本脚本反向处理：按 <cb:div type="orig|commentary"> 顺序扫描，commentary div
内的 <note place="inline"> 即御注夹注；以 orig div 发起语「於是，X菩薩…從座起」
定章，把夹注归入对应章。输出章分对照本，供逐章精读摘注。
"""
import re
import sys
from pathlib import Path

XML_DIR = Path(__file__).resolve().parent.parent / "notes" / "commentary" / "xml"

# 章序：(章号, [匹配别名…])；兼容异体字与跨 name 标签包裹
CHAPTERS = [
    (1, ["文殊師利"]),
    (2, ["普賢"]),
    (3, ["普眼"]),
    (4, ["金剛藏"]),
    (5, ["彌勒"]),
    (6, ["清淨慧", "淸淨慧"]),
    (7, ["威德自在"]),
    (8, ["辯音", "辨音"]),
    (9, ["淨諸業障"]),
    (10, ["普覺"]),
    (11, ["圓覺"]),
    (12, ["賢善首"]),
]
CHAPTER_TITLE = {
    1: "第一章　文殊師利 · 因地法行", 2: "第二章　普賢 · 幻修幻行",
    3: "第三章　普眼 · 修行渐次", 4: "第四章　金剛藏 · 本来成佛与无明",
    5: "第五章　彌勒 · 轮回根由", 6: "第六章　清净慧 · 随顺觉性",
    7: "第七章　威德自在 · 顿渐方便", 8: "第八章　辩音 · 三性与圆觉",
    9: "第九章　净诸业障 · 四相除断", 10: "第十章　普觉 · 十五轮王",
    11: "第十一章　圆觉 · 清净轮王", 12: "第十二章　贤善首 · 奉持流通",
}


def clean_frag(s: str) -> str:
    """去标签壳，保留内文；去 anchor/lb/补字括号。"""
    s = re.sub(r"<anchor\b[^>]*/>", "", s)
    s = re.sub(r"<lb\b[^>]*/>", "", s)
    s = re.sub(r"<rdg\b[^>]*>.*?</rdg>", "", s, flags=re.S)
    s = re.sub(r"</?lem\b[^>]*>", "", s)
    s = re.sub(r"</?name\b[^>]*>", "", s)
    s = re.sub(r"</?g\b[^>]*>", "", s)
    s = re.sub(r"</?char\b[^>]*>", "", s)
    s = re.sub(r"</?[a-zA-Z][\w:.-]*\b[^>]*>", "", s)
    s = re.sub(r"\[\d+\]", "", s)
    for ent, ch in [("&amp;", "&"), ("&lt;", "<"), ("&gt;", ">"), ("&quot;", '"')]:
        s = s.replace(ent, ch)
    return s.strip()


def chapter_of(orig_text: str, current: int) -> int:
    """答语「世尊告X菩薩」为正锚，发起语「X菩薩…從座起」为辅；按章序匹配别名。"""
    if ("世尊告" not in orig_text and "世尊吿" not in orig_text
            and "從座起" not in orig_text and "从座起" not in orig_text):
        return current
    for num, aliases in CHAPTERS:
        if any(a in orig_text for a in aliases):
            return num
    return current


def main():
    chapters = {n: [] for n, _ in CHAPTERS}
    current = 0  # 通序/谢表段
    for fname in ["X10n0251_001.xml", "X10n0251_002.xml"]:
        xml = (XML_DIR / fname).read_text(encoding="utf-8")
        xml = re.sub(r"<teiHeader\b.*?</teiHeader>", "", xml, flags=re.S)
        # 逐 div 扫描
        for m in re.finditer(r'<cb:div\s+type="(orig|commentary)">(.*?)</cb:div>', xml, flags=re.S):
            dtype, body = m.group(1), m.group(2)
            if dtype == "orig":
                current = chapter_of(clean_frag(body), current)
            else:
                notes = re.findall(r"<note\b[^>]*>(.*?)</note>", body, flags=re.S)
                for n in notes:
                    t = clean_frag(n)
                    # 去纯避讳短注（单字「臣」之类）
                    if t and len(t) >= 4:
                        chapters.setdefault(current, []).append(t)

    out = ["# X10n0251《御注圆觉经》夹注重取对照本（task47 解析）",
           "> 注：type=commentary div 内 inline note 即御注双行夹注；本稿仅作摘注底稿，入栏须核此本。", ""]
    for num, _ in CHAPTERS:
        out.append(f"## {CHAPTER_TITLE[num]}（御注夹注 {len(chapters[num])} 条）")
        for i, t in enumerate(chapters[num], 1):
            out.append(f"- {t}")
        out.append("")
    dst = XML_DIR.parent / "X10n0251_御注夹注_章分.txt"
    dst.write_text("\n".join(out), encoding="utf-8")
    total = sum(len(v) for v in chapters.values())
    print(f"ok 夹注 {total} 条 -> {dst}")
    for num, _ in CHAPTERS:
        print(f"  第{num:2d}章 {len(chapters[num]):3d} 条")


if __name__ == "__main__":
    main()
