#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
# Talking Calendar. Copyright (C) 2026 Carol and Josh (jhdrummer3).
"""Makes the holiday pictures in pictures/ from Google's Noto pictures.

  python3 tools/make_pictures.py NOTO_EMOJI_SVG_FOLDER WORK_FOLDER
Needs rsvg-convert (librsvg). The Noto pictures are free: Apache License 2.0.
"""
import base64
import os
import subprocess
import sys

NOTO, WORK = sys.argv[1:3]
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "pictures")
HAT = ('<g transform="translate(%d %d) scale(%s)"><rect x="-62" y="-70" width="124" height="80" rx="8" fill="#1B8A3A"/>'
       '<rect x="-62" y="-22" width="124" height="22" fill="#111"/><rect x="-18" y="-27" width="36" height="32" fill="none" stroke="#FFD54F" stroke-width="8"/>'
       '<rect x="-105" y="2" width="210" height="20" rx="10" fill="#14692C"/></g>')
JESTER = ('<g transform="translate(%d %d)"><path d="M-95 60 Q-150 -60 -190 0 Q-130 -130 -30 -30 Q0 -170 30 -30 Q130 -130 190 0 Q150 -60 95 60 Z" fill="#7B1FA2"/>'
          '<path d="M-30 -30 Q0 -170 30 -30 L45 60 L-45 60 Z" fill="#FDD835"/><rect x="-98" y="42" width="196" height="26" rx="12" fill="#E53935"/>'
          '<circle cx="-190" cy="4" r="16" fill="#FFD54F"/><circle cx="190" cy="4" r="16" fill="#FFD54F"/><circle cx="0" cy="-104" r="16" fill="#FFD54F"/></g>')

# A leprechaun has a ginger beard.
GINGER = (("#312D2D", "#D9651A"), ("#454140", "#F08A3C"), ('<ellipse style="fill:#D9651A;"', '<ellipse style="fill:#312D2D;"'))


def p(code, x, y, size, turn=0, colors=()):
    svg = open(os.path.join(NOTO, "emoji_u%s.svg" % code)).read()
    for old, new in colors:
        svg = svg.replace(old, new)
    data = base64.b64encode(svg.encode()).decode()
    return ('<image x="%d" y="%d" width="%d" height="%d" transform="rotate(%d %d %d)" href="data:image/svg+xml;base64,%s"/>'
            % (x - size // 2, y - size // 2, size, size, turn, x, y, data))


# name: sky at the top, sky at the bottom, ground, and what is in the picture
SCENES = {
    "valentines": ("#F8BBD0", "#F48FB1", "#EC407A", [p("1f3f9", 190, 230, 260), p("1f498", 440, 210, 290)]),
    "st_patricks": ("#B3E5FC", "#E8F5E9", "#43A047", [p("1f308", 330, 200, 420), p("1f9d4_1f3fb_200d_2642", 320, 260, 260, 0, GINGER), HAT % (320, 160, 1.0), p("2618", 110, 330, 110, -12), p("1f340", 540, 330, 110, 12)]),
    "april_fools": ("#FFF59D", "#FFCC80", "#8E24AA", [p("1f921", 320, 250, 270), JESTER % (320, 128), p("1f389", 100, 310, 120), p("1f388", 550, 220, 130)]),
    "easter": ("#B3E5FC", "#E1F5FE", "#66BB6A", [p("1f430", 320, 200, 280), p("1f95a", 130, 340, 80, -10), p("1f423", 500, 320, 110), p("1f337", 60, 320, 100), p("1f337", 590, 320, 100), p("1f9fa", 225, 350, 100)]),
    "mothers_day": ("#FCE4EC", "#F8BBD0", "#AED581", [p("1f469", 320, 200, 290), p("1f490", 490, 300, 150), p("2764", 130, 150, 90), p("1f337", 110, 330, 100)]),
    "fathers_day": ("#BBDEFB", "#E3F2FD", "#8BC34A", [p("1f468", 320, 200, 290), p("1f381", 490, 310, 130), p("2764", 130, 150, 90), p("1f3a3", 120, 310, 120)]),
    "halloween": ("#1A1033", "#4A148C", "#1B1B1B", [p("1f315", 530, 80, 110), p("1f47b", 110, 220, 190), p("1f9db", 260, 260, 190), p("1f9d9_200d_2640", 400, 260, 190), p("1f9df", 545, 270, 180), p("1f987", 200, 70, 90), p("1f987", 380, 90, 70), p("1f383", 180, 370, 90), p("1f383", 470, 375, 90)]),
    "thanksgiving": ("#FFE0B2", "#FFCC80", "#A1662F", [p("1f983", 320, 220, 280), p("1f983", 110, 290, 160), p("1f983", 530, 290, 160), p("1f383", 220, 370, 80), p("1f33d", 430, 370, 80), p("1f342", 90, 90, 80), p("1f341", 550, 90, 80)]),
    "christmas": ("#0D2350", "#3F6AB0", "#F5F9FF", [p("1f384", 105, 240, 230), p("1f385", 330, 230, 300), p("1f98c", 540, 250, 170), p("1f381", 200, 360, 90), p("1f381", 470, 365, 90)]),
}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, (top, bottom, ground, parts) in SCENES.items():
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="640" height="420"><defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1">'
               '<stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient></defs><rect width="640" height="420" fill="url(#s)"/>'
               '<ellipse cx="320" cy="430" rx="460" ry="90" fill="%s"/>%s</svg>' % (top, bottom, ground, "".join(parts)))
        path = os.path.join(WORK, name + ".svg")
        open(path, "w").write(svg)
        subprocess.run(["rsvg-convert", "-w", "960", "-o", os.path.join(OUT, name + ".png"), path], check=True)
        print(name)
