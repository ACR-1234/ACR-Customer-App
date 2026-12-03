"""Build the refreshed ACR logo set as outlined SVGs (text converted to paths)."""
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
import os

OUT = os.path.dirname(os.path.abspath(__file__))
BLUE, DEEP, ORANGE, INK = "#1C4890", "#0F203A", "#E08A3C", "#142858"
F_BLACK = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
F_BOLD = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
F_SEMI = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
_fonts = {}


def text_path(txt, font, size, x, y, track=0.0):
    """Return (svg path d, advance width) for txt with baseline at (x, y)."""
    f = _fonts.setdefault(font, TTFont(font))
    gs, cmap, upm = f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm
    s = size / upm
    d, cx = [], x
    for ch in txt:
        g = cmap.get(ord(ch))
        if g is None:
            continue
        pen = SVGPathPen(gs)
        gs[g].draw(TransformPen(pen, (s, 0, 0, -s, cx, y)))
        d.append(pen.getCommands())
        cx += gs[g].width * s + track * size
    return " ".join(d), cx - x - track * size


WRENCH = ("M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94"
          "l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z")


def mark(fill=BLUE, edge="#FFFFFF"):
    """Shield badge (echoing the Collision Repair badge) with car and wrench. 100x110 box."""
    return f'''<path d="M12 4 Q12 0 16 0 H84 Q88 0 88 4 V60 Q88 84 50 110 Q12 84 12 60 Z" fill="{fill}"/>
<path d="M17 7 Q17 5 19 5 H81 Q83 5 83 7 V59 Q83 80 50 103.5 Q17 80 17 59 Z" fill="none" stroke="{edge}" stroke-opacity=".55" stroke-width="1.6"/>
<g transform="translate(36.5 11) scale(1.15)" fill="{ORANGE}"><path d="{WRENCH}"/></g>
<path d="M21 70 V61 Q21 55.5 27 54.5 L35 53 L42.5 44.5 Q45 42 49 42 H59 Q63 42 65.5 45 L72 53 Q79 54 79 60 V70 Z" fill="#FFFFFF"/>
<path d="M44.5 52.5 L48.5 46.5 Q49.5 45.5 51 45.5 H54.5 V52.5 Z M57.5 45.5 H59.5 Q61.5 45.5 62.5 47 L66.5 52.5 H57.5 Z" fill="{fill}"/>
<circle cx="33" cy="70" r="7.2" fill="{fill}" stroke="#FFFFFF" stroke-width="3"/>
<circle cx="67" cy="70" r="7.2" fill="{fill}" stroke="#FFFFFF" stroke-width="3"/>
<path d="M26 85 H74" stroke="{ORANGE}" stroke-width="3" stroke-linecap="round"/>'''


def horizontal(dark=False):
    word = "#FFFFFF" if dark else BLUE
    sub = "#C9D6EE" if dark else INK
    tag_col = "#9FB6DE" if dark else "#24489A"
    acr, w = text_path("ACR", F_BLACK, 74, 118, 68, track=-0.02)
    tm, _ = text_path("TM", F_SEMI, 11, 118 + w + 4, 22)
    acr_sub, _ = text_path("AUTO CAR REPAIR", F_BOLD, 12.5, 120, 86, track=0.16)
    tag, tw = text_path("All Cars. One Repair Stop", F_BOLD, 15.5, 120, 108)
    width = int(max(118 + w + 30, 120 + tw) + 10)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 116" width="{width*2}" height="232">
<title>ACR Auto Car Repair</title>
<g transform="translate(0 3)">{mark(BLUE, "#FFFFFF")}</g>
<path d="{acr}" fill="{word}"/><path d="{tm}" fill="{word}"/>
<path d="{acr_sub}" fill="{tag_col}"/>
<path d="{tag}" fill="{sub}"/>
</svg>'''


def icon(size=512, adaptive_fg=False):
    """Launcher icon. adaptive_fg: transparent foreground for Android adaptive icons (108dp grid)."""
    if adaptive_fg:
        # content inside the 66/108 safe zone
        return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 108 108" width="{size}" height="{size}">
<g transform="translate(29.5 26) scale(.49)">{mark(BLUE, "#FFFFFF")}</g></svg>'''
    acr, w = text_path("ACR", F_BLACK, 21, 0, 0)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 108 108" width="{size}" height="{size}">
<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#24489A"/><stop offset="1" stop-color="{DEEP}"/></linearGradient></defs>
<rect width="108" height="108" fill="url(#g)"/>
<g transform="translate(26 14) scale(.56)">{mark("#174895", "#FFFFFF")}</g>
<path d="{text_path("ACR", F_BLACK, 21, 54 - w / 2, 99)[0]}" fill="#FFFFFF"/></svg>'''


def bg_only():
    return '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 108 108" width="432" height="432">
<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#24489A"/><stop offset="1" stop-color="#0F203A"/></linearGradient></defs>
<rect width="108" height="108" fill="url(#g)"/></svg>'''


files = {
    "acr_logo.svg": horizontal(False),
    "acr_logo_on_dark.svg": horizontal(True),
    "acr_mark.svg": f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 112" width="200" height="224">{mark()}</svg>',
    "acr_app_icon.svg": icon(),
    "acr_icon_foreground.svg": icon(432, True),
    "acr_icon_background.svg": bg_only(),
}
for n, s in files.items():
    with open(os.path.join(OUT, n), "w") as fh:
        fh.write(s)
print("wrote", ", ".join(files))
