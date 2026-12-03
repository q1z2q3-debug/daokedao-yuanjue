# -*- coding: utf-8 -*-
"""道可道系列「图二·义理图」画具（纸墨五色，760×540）。

用法：
    import sys; sys.path.insert(0, "<skill>/scripts")
    from figkit import Fig, P, INK, OCH, BR, LINE, LG
    f = Fig("标题", "lj191b-xi-sheng")
    f.rect(210, 142, 450, 20)          # 位置参数顺序 x,y,w,h；fill/stroke 必须关键字传
    f.t(380, 470, "结论", 13)           # anchor 默认 middle；靠右排须 anchor='start'
    f.concl("结论一句")                 # 画 y=444 虚线并写字，一节一次
    f.save("<repo>/assets/fig")         # 写 <repo>/assets/fig/<key>.svg

自检：python3 figkit.py --demo /tmp/figdemo
"""
import os
import sys

P = "#F7F4EE"      # 纸
INK = "#25211D"    # 墨（正文）
OCH = "#994433"    # 赭（唯一强调色，一图不超过三处）
BR = "#7C6D5C"     # 褐（框线、箭头）
LINE = "#DCD5C8"   # 浅线（分隔、虚线）
LG = "#9A9186"     # 淡墨（二级标注）
FONT = "Noto Serif CJK SC, Noto Serif SC, Songti SC, serif"

W, H = 760, 540


class Fig:
    def __init__(self, title, key):
        self.title = title
        self.key = key          # 漏了它 save() 会 AttributeError
        self.parts = []
        self.parts.append(
            f'<rect x="10" y="16" width="740" height="508" fill="{P}" stroke="{BR}" stroke-width="1.0"/>')
        self.parts.append(
            f'<rect x="22" y="28" width="716" height="484" fill="none" stroke="{LINE}" stroke-width="0.8"/>')
        self.t(380, 52, title, 15, INK, 'middle', 3)
        self.line(230, 66, 530, 66, OCH, 1.0)
        self._concl_y = 444

    # ---- 基本形 ----
    def rect(self, x, y, w, h, stroke=BR, fill=P, lw=1.0, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        self.parts.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="{lw}"{d}/>')

    def line(self, x1, y1, x2, y2, color=BR, lw=1.0, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        self.parts.append(
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{lw}"{d}/>')

    def t(self, x, y, s, size=11, color=INK, anchor='middle', spacing=0):
        ls = f' letter-spacing="{spacing}"' if spacing else ''
        self.parts.append(
            f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}" '
            f'font-family="{FONT}"{ls}>{s}</text>')

    def dot(self, x, y, r=3, color=INK):
        self.parts.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>')

    def ring(self, x, y, r=5, color=BR, lw=1.0):
        self.parts.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{color}" stroke-width="{lw}"/>')

    def arr(self, x1, y1, x2, y2, color=BR, lw=1.0):
        self.parts.append(
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{lw}" marker-end="url(#ah)"/>')

    def xmark(self, x, y, s=5, color=OCH, lw=1.2):
        self.parts.append(
            f'<line x1="{x - s}" y1="{y - s}" x2="{x + s}" y2="{y + s}" stroke="{color}" stroke-width="{lw}"/>')
        self.parts.append(
            f'<line x1="{x - s}" y1="{y + s}" x2="{x + s}" y2="{y - s}" stroke="{color}" stroke-width="{lw}"/>')

    def path(self, d, stroke=BR, fill=P, lw=1.2, dash=None):
        dd = f' stroke-dasharray="{dash}"' if dash else ''
        self.parts.append(
            f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{lw}"{dd}/>')

    def gap(self, x1, y1, x2, y2, half=8):
        """在线上「抹掉」一段作断口：纸色粗线覆盖，不另画缺口坐标。"""
        self.line(x1, y1, x2, y2, P, max(2, half))

    # ---- 收束 ----
    def concl(self, s, y=470):
        self.line(60, self._concl_y, 700, self._concl_y, BR, 0.9, "3,3")
        self.t(380, y, s, 13, INK, 'middle', 1)

    def save(self, out_dir=None):
        if out_dir is None:
            out_dir = os.path.join(os.getcwd(), "assets", "fig")
        body = "\n".join(self.parts)
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="760" height="540" viewBox="0 0 760 540">\n'
            f'<defs><marker id="ah" markerWidth="8" markerHeight="8" refX="7" refY="3" orient="auto">'
            f'<path d="M0,0 L7,3 L0,6 z" fill="{BR}"/></marker></defs>\n{body}\n</svg>')
        os.makedirs(out_dir, exist_ok=True)
        fp = os.path.join(out_dir, self.key + ".svg")
        with open(fp, "w", encoding="utf-8") as fh:
            fh.write(svg)
        return fp


def _demo(out):
    f = Fig("画具自检：四带示意", "demo-sheet")
    f.line(210, 124, 210, 392, BR, 1.0)
    for y, ln, lab in [(152, 450, "长"), (222, 390, "次"), (292, 30, "促"), (362, 40, "更促")]:
        f.rect(210, y - 10, ln, 20, BR, P, 1.0)
        f.line(210, y - 10, 210, y + 10, OCH, 1.6)
        f.t(196, y - 2, lab, 11, INK, 'end')
    f.t(380, 398, "位置参数 x,y,w,h；fill/stroke 走关键字", 11, BR)
    f.concl("若本图可读，画具即已就位")
    print(f.save(out))


if __name__ == "__main__":
    if "--demo" in sys.argv:
        idx = sys.argv.index("--demo")
        out = sys.argv[idx + 1] if len(sys.argv) > idx + 1 else "/tmp/figdemo"
        _demo(out)
    else:
        print(__doc__)
