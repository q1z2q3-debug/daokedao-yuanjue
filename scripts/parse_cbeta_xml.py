#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CBETA XML 转纯文本（起信论注疏归档用）。

规则：
- 删除 <note> 整块校注；<app> 异文块保留 <lem> 底文、删 <rdg>。
- 去 anchor / lb 行号标签；<lb/> 转为换行；其余标签去壳留文。
- 清 [1201] 类补字括号与页码残留，压缩空行。
用法：python3 parse_cbeta_xml.py 输入.xml 输出.txt
"""
import re
import sys


def xml_to_text(xml: str) -> str:
    # 0. 剔除 XML 声明与 teiHeader 元数据块
    xml = re.sub(r"<\?xml[^>]*\?>", "", xml)
    xml = re.sub(r"<teiHeader\b.*?</teiHeader>", "", xml, flags=re.S)
    # 1. 删 note 整块（含自闭合）
    xml = re.sub(r"<note\b[^>]*>.*?</note>", "", xml, flags=re.S)
    xml = re.sub(r"<note\b[^>]*/>", "", xml)
    # 2. app 异文块：删 rdg，lem 去壳
    xml = re.sub(r"<rdg\b[^>]*>.*?</rdg>", "", xml, flags=re.S)
    xml = re.sub(r"</?lem\b[^>]*>", "", xml)
    # 3. 去 anchor 自闭合
    xml = re.sub(r"<anchor\b[^>]*/>", "", xml)
    # 4. lb 转换行
    xml = re.sub(r"<lb\b[^>]*/>", "\n", xml)
    # 5. 去其余标签壳（保留内文）
    xml = re.sub(r"</?[a-zA-Z][\w:.-]*\b[^>]*>", "", xml)
    # 6. 清补字括号 [1201] 与 cb 脚注残留
    xml = re.sub(r"\[\d+\]", "", xml)
    # 7. 还原实体
    for ent, ch in [("&amp;", "&"), ("&lt;", "<"), ("&gt;", ">"), ("&quot;", '"')]:
        xml = xml.replace(ent, ch)
    # 8. 压缩空行与行尾空白
    lines = [ln.strip() for ln in xml.splitlines()]
    out, blank = [], 0
    for ln in lines:
        if ln:
            out.append(ln)
            blank = 0
        else:
            blank += 1
            if blank <= 1:
                out.append("")
    return "\n".join(out).strip() + "\n"


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    text = xml_to_text(open(src, encoding="utf-8").read())
    open(dst, "w", encoding="utf-8").write(text)
    print(f"ok {len(text)} chars -> {dst}")
