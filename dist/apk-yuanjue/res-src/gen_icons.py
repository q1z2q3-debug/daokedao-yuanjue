#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""圆觉经 APK 图标生成。

源形取本书封面既有元素：赭底白字单字印（seal="信"），纸墨赭系列三色。
本脚本只做工程适配：按安卓档位缩放、派生前景层与单色层，不改图意、不另造形象。

输出到 ../app/src/main/res：
  mipmap-{mdpi,hdpi,xhdpi,xxhdpi,xxxhdpi}/ic_launcher.png  legacy 整图
  mipmap-xxxhdpi/ic_launcher_foreground.png                1024 前景层
  mipmap-xxxhdpi/ic_launcher_monochrome.png               1536 单色层
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, '..', 'app', 'src', 'main', 'res')

PAPER = '#F7F4EE'
OCH = '#994433'
WHITE = '#FCFAF6'
INK = '#25211D'
FONT = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
FONT_IDX = 2
SEAL_CH = '信'

SIZES = {'mdpi': 48, 'hdpi': 72, 'xhdpi': 96, 'xxhdpi': 144, 'xxxhdpi': 192}

BASE = 1024
SEAL = 520          # 印边长（1024 基准）
RADIUS = 64


def _font(size):
    return ImageFont.truetype(FONT, size, index=FONT_IDX)


def _draw_seal(img, draw, with_bg):
    """在基准画布上画赭印＋白字。img 为 RGBA。"""
    c = BASE // 2
    box = [c - SEAL // 2, c - SEAL // 2, c + SEAL // 2, c + SEAL // 2]
    draw.rounded_rectangle(box, radius=RADIUS, fill=OCH)
    f = _font(int(SEAL * 0.72))
    # 字居中（含度量偏移）
    bb = draw.textbbox((0, 0), SEAL_CH, font=f)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    x = c - w / 2 - bb[0]
    y = c - h / 2 - bb[1]
    draw.text((x, y), SEAL_CH, font=f, fill=WHITE)


def make_foreground():
    """1024 前景层：透明底＋赭印白字。"""
    img = Image.new('RGBA', (BASE, BASE), (0, 0, 0, 0))
    _draw_seal(img, ImageDraw.Draw(img), False)
    return img


def make_legacy(size):
    """整图：纸底＋赭印白字，缩到档位。"""
    base = Image.new('RGBA', (BASE, BASE), PAPER)
    _draw_seal(base, ImageDraw.Draw(base), True)
    return base.resize((size, size), Image.LANCZOS)


def make_mono():
    """1536 单色层：透明底＋墨字（Android 按主题色着色，只取 alpha）。"""
    S = 1536
    img = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = _font(int(S * 0.44))
    bb = d.textbbox((0, 0), SEAL_CH, font=f)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    x = S / 2 - w / 2 - bb[0]
    y = S / 2 - h / 2 - bb[1]
    d.text((x, y), SEAL_CH, font=f, fill=INK)
    return img


def main():
    for dpi, size in SIZES.items():
        out_dir = os.path.join(RES, 'mipmap-%s' % dpi)
        os.makedirs(out_dir, exist_ok=True)
        make_legacy(size).save(os.path.join(out_dir, 'ic_launcher.png'))

    fg_dir = os.path.join(RES, 'mipmap-xxxhdpi')
    os.makedirs(fg_dir, exist_ok=True)
    make_foreground().save(os.path.join(fg_dir, 'ic_launcher_foreground.png'))
    make_mono().save(os.path.join(fg_dir, 'ic_launcher_monochrome.png'))
    print('icons ->', RES)


if __name__ == '__main__':
    main()
