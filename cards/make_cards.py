# -*- coding: utf-8 -*-
"""Генератор карточек участников (номера 1–100) для печати на A4.

Раскладка: A4 без полей, 2 колонки x 4 ряда = 8 карточек 105 x 74.25 мм,
карточки стыкуются вплотную и все с прямыми углами — лист режется
одной вертикальной и тремя горизонтальными линиями (пунктир на стыках).

Каждая карточка уникальна: свой оттенок, свой гильош-узор (роза), свой код
подлинности, микротекст по рамке.

Запуск:  python make_cards.py  ->  kartochki_1-100_A4.html + codes.csv
PDF делается печатью HTML из Chrome (см. README).
"""
import hashlib
import math
import os

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
TOTAL = 100
PER_PAGE = 8  # 2 x 4

ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # без похожих 0/O/1/I

# размеры карточки в единицах 0.1 мм
W = 1050.0
H = 742.5
CX = W / 2
CY = H / 2
PAD = 26.0          # отступ панели от края карточки
CHAMFER = 50.0      # срез углов панели
MED_R = 158.0       # радиус медальона с номером


def card_code(n):
    h = hashlib.sha256(("lototron-card-v1-%d" % n).encode()).digest()
    chars = [ALPHABET[b % len(ALPHABET)] for b in h[:6]]
    return chars[0] + chars[1] + chars[2] + "-" + chars[3] + chars[4] + chars[5]


def accent_hue(n):
    return (n * 137.508) % 360


def rosette_path(n, cx, cy, R):
    """Гильош-роза: замкнутая кривая r = R*(a + b*cos(k*theta))."""
    k = 5 + (n % 9)
    m = 0.28 + 0.05 * (n % 3)
    steps = 360
    pts = []
    for i in range(steps + 1):
        th = 2 * math.pi * i / steps
        r = R * (0.62 + m * math.cos(k * th) + 0.07 * math.cos((k * 2) * th + n))
        pts.append((cx + r * math.cos(th), cy + r * math.sin(th)))
    return "M %.1f %.1f " % pts[0] + " ".join("L %.1f %.1f" % p for p in pts[1:]) + " Z"


def chamfer_path(x0, y0, x1, y1, c):
    return ("M %.1f %.1f H %.1f L %.1f %.1f V %.1f L %.1f %.1f H %.1f L %.1f %.1f V %.1f Z"
            % (x0 + c, y0, x1 - c, x1, y0 + c, y1 - c, x1 - c, y1, x0 + c, x0, y1 - c, y0 + c))


def microtext(n):
    one = "ЛОТОТРОН %03d" % n
    return "  •  ".join([one] * 6)


def sunburst(cx, cy, r_in, r_out, count, stroke, width, opacity):
    out = []
    for i in range(count):
        th = 2 * math.pi * i / count
        x1 = cx + math.cos(th) * r_in
        y1 = cy + math.sin(th) * r_in
        x2 = cx + math.cos(th) * r_out
        y2 = cy + math.sin(th) * r_out
        out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%.1f" opacity="%.2f"/>'
                   % (x1, y1, x2, y2, stroke, width, opacity))
    return "\n    ".join(out)


def svg_card(n, per_page=8):
    small = per_page >= 32
    cols = 4 if small else 2
    rows = 8 if small else 4
    cw_mm = 210.0 / cols
    ch_mm = 297.0 / rows
    hdr_fs = 34 if small else 29
    hdr_ls = 5 if small else 6
    foot_fs = 38 if small else 34
    frac_fs = 24 if small else 21
    hue = accent_hue(n)
    col = "hsl(%.1f 72%% 38%%)" % hue
    col_soft = "hsl(%.1f 82%% 58%%)" % hue
    col_pale = "hsl(%.1f 88%% 93%%)" % hue
    col_pale2 = "hsl(%.1f 60%% 97%%)" % hue
    col_dark = "hsl(%.1f 78%% 21%%)" % hue
    code = card_code(n)

    x0, y0, x1, y1 = PAD, PAD, W - PAD, H - PAD
    panel = chamfer_path(x0, y0, x1, y1, CHAMFER)
    inner = chamfer_path(x0 + 16, y0 + 16, x1 - 16, y1 - 16, CHAMFER - 12)

    num = str(n)
    # цифры заметно меньше медальона, с запасом по краям
    fsize = {1: 205, 2: 162, 3: 120}.get(len(num), 100)

    rosette1 = rosette_path(n, CX, CY, MED_R * 1.52)
    rosette2 = rosette_path(n + 37, CX, CY, MED_R * 1.36)

    rays = sunburst(CX, CY, MED_R * 1.06, MED_R * 1.9, 48, col_soft, 2.0, 0.18)

    # ромб вокруг медальона
    d = MED_R * 1.34
    diamond = "M %.1f %.1f L %.1f %.1f L %.1f %.1f L %.1f %.1f Z" % (
        CX, CY - d, CX + d, CY, CX, CY + d, CX - d, CY)

    micro = microtext(n)

    # плашка с кодом (справа внизу)
    sw, sh = 292.0, 90.0
    sx2 = x1 - 48.0
    sy2 = y1 - 46.0
    sx1 = sx2 - sw
    sy1 = sy2 - sh

    # уголки-скобки внутренней рамки
    br = 46.0
    ix0, iy0, ix1, iy1 = x0 + 16 + 26, y0 + 16 + 26, x1 - 16 - 26, y1 - 16 - 26
    brackets = ""
    for (bx, by, sxx, syy) in [(ix1, iy0, -1, 1), (ix0, iy1, 1, -1)]:
        brackets += ('<path d="M %.1f %.1f H %.1f M %.1f %.1f V %.1f" fill="none" stroke="%s" stroke-width="7" stroke-linecap="square" opacity="0.85"/>'
                     % (bx + sxx * br, by, bx, bx, by + syy * br, by, col))

    footer_x = x0 + 76.0
    footer_y = y1 - 76.0

    if small:
        # мелкая карточка (32 на лист): убираем микротекст и подзаголовок, штамп — только код
        micro_block = ""
        subtitle_block = ""
        ssw, ssh = 250.0, 58.0
        ssx2, ssy2 = x1 - 36.0, y1 - 38.0
        ssx1, ssy1 = ssx2 - ssw, ssy2 - ssh
        stamp_block = (
            '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="9" fill="#ffffff" stroke="%s" stroke-width="4"/>'
            '<text x="%.1f" y="%.1f" text-anchor="middle" dominant-baseline="central" '
            'font-family="Consolas, \'Courier New\', monospace" font-size="38" font-weight="700" '
            'letter-spacing="2" fill="%s">%s</text>'
            % (ssx1, ssy1, ssw, ssh, col, ssx1 + ssw / 2, ssy1 + ssh / 2, col_dark, code)
        )
    else:
        micro_block = (
            '<text x="%.1f" y="64" text-anchor="middle" textLength="700" lengthAdjust="spacing" '
            'font-family="Segoe UI, Arial, sans-serif" font-size="11.5" font-weight="600" '
            'fill="%s" opacity="0.85">%s</text>\n'
            '    <text x="%.1f" y="%.1f" text-anchor="middle" textLength="700" lengthAdjust="spacing" '
            'font-family="Segoe UI, Arial, sans-serif" font-size="11.5" font-weight="600" '
            'fill="%s" opacity="0.85">%s</text>'
            % (CX, col, micro, CX, H - 40.0, col, micro)
        )
        subtitle_block = (
            '<text x="%.1f" y="%.1f" font-family="Segoe UI, Arial, sans-serif" font-size="14" font-weight="600" '
            'letter-spacing="3" fill="%s">КАРТОЧКА УЧАСТНИКА</text>' % (x0 + 34.0, y0 + 102.0, col)
        )
        stamp_block = (
            '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="12" fill="#ffffff" stroke="%s" stroke-width="4"/>'
            '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="7" fill="none" stroke="%s" stroke-width="1.6" opacity="0.9"/>'
            '<text x="%.1f" y="%.1f" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="12.5" '
            'font-weight="700" letter-spacing="2.4" fill="%s">КОД ПОДЛИННОСТИ</text>'
            '<text x="%.1f" y="%.1f" text-anchor="middle" font-family="Consolas, \'Courier New\', monospace" '
            'font-size="31" font-weight="700" letter-spacing="2.5" fill="%s">%s</text>'
            % (sx1, sy1, sw, sh, col, sx1 + 9, sy1 + 9, sw - 18, sh - 18, col_soft,
               sx1 + sw / 2, sy1 + 30, col, sx1 + sw / 2, sy1 + 70, col_dark, code)
        )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:g} {H:g}" width="{cw_mm:g}mm" height="{ch_mm:g}mm">
  <defs>
    <clipPath id="panel{n}"><path d="{panel}"/></clipPath>
    <radialGradient id="med{n}" cx="36%" cy="30%" r="82%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="48%" stop-color="{col_pale}"/>
      <stop offset="100%" stop-color="{col_soft}"/>
    </radialGradient>
    <linearGradient id="bg{n}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{col_pale2}"/>
      <stop offset="100%" stop-color="{col_pale}"/>
    </linearGradient>
    <pattern id="pin{n}" width="26" height="26" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <line x1="0" y1="0" x2="0" y2="26" stroke="{col_soft}" stroke-width="2.2" opacity="0.28"/>
    </pattern>
  </defs>

  <!-- фон карточки: чистый белый до самого края, чтобы линия реза не зависела от рисунка -->
  <rect x="0" y="0" width="{W:g}" height="{H:g}" fill="#ffffff"/>

  <g clip-path="url(#panel{n})">
    <path d="{panel}" fill="url(#bg{n})"/>
    <path d="{panel}" fill="url(#pin{n})"/>

    <!-- лучи и гильош -->
    {rays}
    <path d="{rosette1}" fill="none" stroke="{col_soft}" stroke-width="2.2" opacity="0.5"/>
    <path d="{rosette2}" fill="none" stroke="{col}" stroke-width="1.4" opacity="0.32"/>
    <path d="{diamond}" fill="none" stroke="{col}" stroke-width="2.6" opacity="0.4"/>

    <!-- микротекст -->
    {micro_block}

    <!-- рамки -->
    <path d="{panel}" fill="none" stroke="{col}" stroke-width="11"/>
    <path d="{inner}" fill="none" stroke="{col}" stroke-width="2.2" opacity="0.75"/>
    {brackets}

    <!-- медальон с номером -->
    <circle cx="{CX:g}" cy="{CY:g}" r="{MED_R:g}" fill="url(#med{n})" stroke="{col}" stroke-width="8"/>
    <circle cx="{CX:g}" cy="{CY:g}" r="{MED_R-15:g}" fill="none" stroke="{col_soft}" stroke-width="2" opacity="0.9"/>
    <text x="{CX:g}" y="{CY - fsize*0.093:g}" text-anchor="middle" dominant-baseline="central"
          font-family="Georgia, 'Times New Roman', serif" font-weight="700" font-size="{fsize}"
          fill="{col_dark}">{num}</text>

    <!-- шапка -->
    <text x="{x0+32:g}" y="{y0+74:g}" font-family="Segoe UI, Arial, sans-serif" font-size="{hdr_fs}" font-weight="800"
          letter-spacing="{hdr_ls}" fill="{col_dark}">ЛОТОТРОН</text>
    {subtitle_block}

    <!-- низ слева: номер -->
    <text x="{footer_x:g}" y="{footer_y:g}" font-family="Segoe UI, Arial, sans-serif" font-size="{foot_fs}" font-weight="800"
          fill="{col_dark}">№ {num}</text>
    <text x="{footer_x + foot_fs*(1.42 + 0.58*len(num)):g}" y="{footer_y:g}" font-family="Segoe UI, Arial, sans-serif" font-size="{frac_fs}" font-weight="600"
          fill="{col}" opacity="0.85">/ {TOTAL}</text>

    <!-- низ справа: плашка с кодом -->
    {stamp_block}
  </g>

  <!-- линия реза по краю карточки (стыкуется с соседними) -->
  <rect x="0" y="0" width="{W:g}" height="{H:g}" fill="none" stroke="#c7ccd8" stroke-width="5" stroke-dasharray="34 26" opacity="0.9"/>
</svg>'''
    return svg


def build_html(per_page=8):
    """per_page=8 -> 2x4 (105 x 74.25 мм), per_page=32 -> 4x8 (52.5 x 37.125 мм)."""
    cols = 4 if per_page >= 32 else 2
    rows = 8 if per_page >= 32 else 4
    cw = 210.0 / cols
    ch = 297.0 / rows
    cards = [svg_card(n, per_page) for n in range(1, TOTAL + 1)]
    pages = []
    for i in range(0, len(cards), per_page):
        chunk = cards[i:i + per_page]
        chunk += ['<div class="card empty"></div>'] * (per_page - len(chunk))
        pages.append('<div class="page">' + "".join('<div class="card">%s</div>' % c for c in chunk) + "</div>")

    css = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
html, body { margin: 0; padding: 0; background: #fff; }
.page {
  width: 210mm; height: 297mm; padding: 0;
  display: grid; grid-template-columns: repeat(%(cols)d, %(cw)smm); grid-template-rows: repeat(%(rows)d, %(ch)smm);
  gap: 0; break-after: page; page-break-after: always;
  overflow: hidden; background: #fff;
}
.page:last-child { break-after: auto; page-break-after: auto; }
.card { width: %(cw)smm; height: %(ch)smm; position: relative; overflow: hidden; }
.card svg { display: block; width: %(cw)smm; height: %(ch)smm; }
.card.empty { background: #fff; }
""" % {"cols": cols, "rows": rows, "cw": ("%.4f" % cw).rstrip("0").rstrip("."), "ch": ("%.4f" % ch).rstrip("0").rstrip(".")}
    html = ("<!doctype html><html lang='ru'><head><meta charset='utf-8'>"
            "<title>Карточки лототрона 1–100</title><style>" + css + "</style></head><body>"
            + "".join(pages) + "</body></html>")
    name = "kartochki_1-100_A4_32.html" if per_page >= 32 else "kartochki_1-100_A4.html"
    path = os.path.join(OUT_DIR, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    return path


if __name__ == "__main__":
    print(build_html(8))
    print(build_html(32))
    with open(os.path.join(OUT_DIR, "codes.csv"), "w", encoding="utf-8") as f:
        f.write("number,code\n")
        for n in range(1, TOTAL + 1):
            f.write("%d,%s\n" % (n, card_code(n)))
