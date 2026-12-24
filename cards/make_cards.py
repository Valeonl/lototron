# -*- coding: utf-8 -*-
"""Генератор карточек участников (номера 1–100) для печати на A4.

Каждая карточка уникальна: свой оттенок, свой гильош-узор (роза), свой код.
Микротекст по рамке + уникальная роза + код — чтобы карточку было трудно подделать.
Запуск:  python make_cards.py  ->  kartochki_1-100_A4.html + .pdf
"""
import hashlib
import math
import os

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
TOTAL = 100
PER_PAGE = 8  # 2 x 4

ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # без похожих 0/O/1/I


def card_code(n):
    h = hashlib.sha256(("lototron-card-v1-%d" % n).encode()).digest()
    chars = [ALPHABET[b % len(ALPHABET)] for b in h[:6]]
    return chars[0] + chars[1] + chars[2] + "-" + chars[3] + chars[4] + chars[5]


def accent_hue(n):
    return (n * 137.508) % 360


def rosette_path(n, cx, cy, R):
    """Гильош-роза: замкнутая кривая r = R*(a + b*cos(k*theta))."""
    k = 5 + (n % 9)                      # лепестки 5..13
    m = 0.30 + 0.04 * (n % 3)
    pts = []
    steps = 360
    for i in range(steps + 1):
        th = 2 * math.pi * i / steps
        r = R * (0.62 + m * math.cos(k * th) + 0.06 * math.cos((k * 2) * th + n))
        pts.append((cx + r * math.cos(th), cy + r * math.sin(th)))
    d = "M %.1f %.1f " % pts[0] + " ".join("L %.1f %.1f" % p for p in pts[1:]) + " Z"
    return d


def microtext(n, text):
    one = text.replace("{n}", "%03d" % n)
    return "  •  ".join([one] * 6)


def svg_card(n):
    hue = accent_hue(n)
    col = "hsl(%.1f 72%% 38%%)" % hue
    col_soft = "hsl(%.1f 80%% 58%%)" % hue
    col_pale = "hsl(%.1f 85%% 92%%)" % hue
    col_dark = "hsl(%.1f 75%% 22%%)" % hue
    code = card_code(n)

    W, H = 970, 682          # 97 x 68.25 мм в единицах 0.1 мм
    rad = 92

    num = str(n)
    # размер шрифта цифры, чтобы влезала в медальон
    fsize = {1: 300, 2: 248, 3: 190}.get(len(num), 160)
    med_r = 196

    micro = microtext(n, "ЛОТОТРОН {n}")
    rosette = rosette_path(n, W / 2, H / 2 + 6, 262)
    rosette2 = rosette_path(n + 37, W / 2, H / 2 + 6, 226)
    rosette3 = rosette_path(n + 71, W / 2, H / 2 + 6, 150)

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W*0.1}mm" height="{H*0.1}mm">
  <defs>
    <clipPath id="clip{n}"><rect x="0" y="0" width="{W}" height="{H}" rx="{rad}"/></clipPath>
    <radialGradient id="med{n}" cx="38%" cy="32%" r="80%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="45%" stop-color="{col_pale}"/>
      <stop offset="100%" stop-color="{col_soft}"/>
    </radialGradient>
    <linearGradient id="bg{n}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#fffdf8"/>
      <stop offset="100%" stop-color="hsl({hue:.1f} 55% 96%)"/>
    </linearGradient>
  </defs>

  <g clip-path="url(#clip{n})">
    <rect x="0" y="0" width="{W}" height="{H}" fill="url(#bg{n})"/>

    <!-- гильош-розы -->
    <path d="{rosette}" fill="none" stroke="{col_soft}" stroke-width="2.2" opacity="0.42"/>
    <path d="{rosette2}" fill="none" stroke="{col}" stroke-width="1.4" opacity="0.28"/>
    <path d="{rosette3}" fill="none" stroke="{col}" stroke-width="1.8" opacity="0.35"/>

    <!-- микротекст по рамке -->
    <text x="{W/2}" y="33" text-anchor="middle" textLength="660" lengthAdjust="spacing"
          font-family="Segoe UI, Arial, sans-serif" font-size="13" font-weight="600"
          fill="{col}" opacity="0.9">{micro}</text>
    <text x="{W/2}" y="{H-25}" text-anchor="middle" textLength="660" lengthAdjust="spacing"
          font-family="Segoe UI, Arial, sans-serif" font-size="13" font-weight="600"
          fill="{col}" opacity="0.9">{micro}</text>

    <!-- рамки -->
    <rect x="17" y="17" width="{W-34}" height="{H-34}" rx="{rad-10}" fill="none" stroke="{col}" stroke-width="7"/>
    <rect x="36" y="36" width="{W-72}" height="{H-72}" rx="{rad-22}" fill="none" stroke="{col_soft}" stroke-width="1.8" opacity="0.9"/>

    <!-- медальон с номером -->
    <circle cx="{W/2}" cy="{H/2+6}" r="{med_r}" fill="url(#med{n})" stroke="{col}" stroke-width="7"/>
    <circle cx="{W/2}" cy="{H/2+6}" r="{med_r-17}" fill="none" stroke="{col_soft}" stroke-width="2" opacity="0.85"/>
    <text x="{W/2}" y="{H/2+6+fsize*0.035}" text-anchor="middle" dominant-baseline="central"
          font-family="Georgia, 'Times New Roman', serif" font-weight="700" font-size="{fsize}"
          fill="{col_dark}">{num}</text>

    <!-- шапка -->
    <text x="62" y="96" font-family="Segoe UI, Arial, sans-serif" font-size="21" font-weight="800"
          letter-spacing="5" fill="{col_dark}">ЛОТОТРОН</text>
    <text x="62" y="124" font-family="Segoe UI, Arial, sans-serif" font-size="15" font-weight="600"
          letter-spacing="2.4" fill="{col}">КАРТОЧКА УЧАСТНИКА</text>

    <!-- низ: номер / код -->
    <text x="62" y="{H-66}" font-family="Segoe UI, Arial, sans-serif" font-size="34" font-weight="800"
          fill="{col_dark}">№ {num}</text>
    <text x="{62 + 48 + 21*len(num)}" y="{H-66}" font-family="Segoe UI, Arial, sans-serif" font-size="22" font-weight="600"
          fill="{col}" opacity="0.85">/ {TOTAL}</text>

    <text x="{W-62}" y="{H-80}" text-anchor="end" font-family="Segoe UI, Arial, sans-serif" font-size="13"
          font-weight="600" letter-spacing="1.6" fill="{col}">КОД ПОДЛИННОСТИ</text>
    <text x="{W-62}" y="{H-54}" text-anchor="end" font-family="Consolas, 'Courier New', monospace"
          font-size="30" font-weight="700" letter-spacing="2" fill="{col_dark}">{code}</text>

    <!-- уголки -->
    <circle cx="64" cy="{H/2+6}" r="5" fill="{col}" opacity="0.7"/>
    <circle cx="{W-64}" cy="{H/2+6}" r="5" fill="{col}" opacity="0.7"/>
  </g>
</svg>'''
    return svg


def build_html():
    cards = [svg_card(n) for n in range(1, TOTAL + 1)]
    pages = []
    for i in range(0, len(cards), PER_PAGE):
        chunk = cards[i:i + PER_PAGE]
        # если последняя страница неполная — добиваем пустыми ячейками, чтобы сетка не съезжала
        chunk += ['<div class="card empty"></div>'] * (PER_PAGE - len(chunk))
        pages.append('<div class="page">' + "".join('<div class="card">%s</div>' % c for c in chunk) + "</div>")

    css = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
html, body { margin: 0; padding: 0; background: #fff; }
.page {
  width: 210mm; height: 297mm; padding: 6mm;
  display: grid; grid-template-columns: 97mm 97mm; grid-template-rows: 68.25mm 68.25mm 68.25mm 68.25mm;
  column-gap: 4mm; row-gap: 4mm; break-after: page; page-break-after: always;
  overflow: hidden; background: #fff;
}
.page:last-child { break-after: auto; page-break-after: auto; }
.card {
  width: 97mm; height: 68.25mm; position: relative;
  outline: 0.2mm dashed #c9c9c9; outline-offset: 0.9mm;   /* линия отреза */
  border-radius: 2.4mm;
  overflow: hidden;
}
.card svg { display: block; width: 97mm; height: 68.25mm; }
.card.empty { outline: 0.2mm dashed #ececec; }
"""
    html = ("<!doctype html><html lang='ru'><head><meta charset='utf-8'>"
            "<title>Карточки лототрона 1–100</title><style>" + css + "</style></head><body>"
            + "".join(pages) + "</body></html>")
    path = os.path.join(OUT_DIR, "kartochki_1-100_A4.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    return path


if __name__ == "__main__":
    print(build_html())
    # список кодов подлинности — для проверки карточек при вручении
    with open(os.path.join(OUT_DIR, "codes.csv"), "w", encoding="utf-8") as f:
        f.write("number,code\n")
        for n in range(1, TOTAL + 1):
            f.write("%d,%s\n" % (n, card_code(n)))
