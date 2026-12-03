"""Render launcher icons, splash screens and Play Store graphics from the ACR brand SVGs.

Usage: python3 tools/make_assets.py /path/to/brand   (folder holding the acr_*.svg files)
"""
import sys, pathlib, base64
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw

BRAND = pathlib.Path(sys.argv[1])
ROOT = pathlib.Path(__file__).resolve().parent.parent
RES = ROOT / "android/app/src/main/res"
STORE = ROOT / "store-listing"
STORE.mkdir(exist_ok=True)
uri = lambda f: "data:image/svg+xml;base64," + base64.b64encode((BRAND / f).read_bytes()).decode()

DENS = {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}


def shot(page, html, w, h, out, transparent=False):
    page.set_viewport_size({"width": w, "height": h})
    page.set_content(f'<html><body style="margin:0;width:{w}px;height:{h}px;overflow:hidden;background:{"transparent" if transparent else "#fff"}">{html}</body></html>')
    page.wait_for_timeout(80)
    page.screenshot(path=str(out), omit_background=transparent)


def round_mask(src, dst, circle):
    im = Image.open(src).convert("RGBA")
    m = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(m)
    if circle:
        d.ellipse((0, 0, im.size[0] - 1, im.size[1] - 1), fill=255)
    else:
        d.rounded_rectangle((0, 0, im.size[0] - 1, im.size[1] - 1), radius=int(im.size[0] * .18), fill=255)
    im.putalpha(m)
    im.save(dst)


def splash_html(w, h):
    s = min(w, h)
    return (f'<div style="width:{w}px;height:{h}px;background:radial-gradient(circle at 50% 42%,#24489A,#0F203A 62%);display:grid;place-items:center">'
            f'<img src="{uri("acr_logo_on_dark.svg")}" style="width:{int(s*.78)}px"></div>')


with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page()
    for d, k in DENS.items():
        n = int(48 * k)
        tmp = RES / f"mipmap-{d}/_full.png"
        shot(pg, f'<img src="{uri("acr_app_icon.svg")}" width="{n}" height="{n}">', n, n, tmp)
        round_mask(tmp, RES / f"mipmap-{d}/ic_launcher.png", False)
        round_mask(tmp, RES / f"mipmap-{d}/ic_launcher_round.png", True)
        tmp.unlink()
        f = int(108 * k)
        shot(pg, f'<img src="{uri("acr_icon_foreground.svg")}" width="{f}" height="{f}">', f, f,
             RES / f"mipmap-{d}/ic_launcher_foreground.png", transparent=True)
    for path in RES.glob("drawable*/splash.png"):
        w, h = Image.open(path).size
        shot(pg, splash_html(w, h), w, h, path)
    # Play Store graphics
    shot(pg, f'<img src="{uri("acr_app_icon.svg")}" width="512" height="512">', 512, 512, STORE / "play_icon_512.png")
    shot(pg, f'''<div style="width:1024px;height:500px;background:linear-gradient(120deg,#0F203A 0%,#153663 60%,#24489A 100%);display:flex;align-items:center;gap:40px;padding:0 64px;box-sizing:border-box;font-family:Montserrat,Inter,sans-serif;color:#fff">
      <img src="{uri("acr_logo_on_dark.svg")}" style="width:470px">
      <div style="border-left:2px solid rgba(255,255,255,.3);padding-left:36px"><div style="font-size:34px;font-weight:800;line-height:1.15">Book service.<br>Track your car.<br><span style="color:#9FC0FF">Get help on the road.</span></div>
      <div style="font-size:17px;margin-top:14px;color:#c9d6ee">Collision Repair &amp; Mechanical Centre · Delhi-NCR</div></div></div>''',
         1024, 500, STORE / "feature_graphic_1024x500.png")
    b.close()

# Android 12+ splash: navy background with the shield icon
(RES / "values/ic_launcher_background.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">#174895</color>\n</resources>\n')
styles = (RES / "values/styles.xml").read_text()
if "windowSplashScreenBackground" not in styles:
    styles = styles.replace('<item name="android:background">@drawable/splash</item>',
                            '<item name="android:background">@drawable/splash</item>\n'
                            '        <item name="windowSplashScreenBackground">#1F3864</item>\n'
                            '        <item name="windowSplashScreenAnimatedIcon">@mipmap/ic_launcher_foreground</item>')
    (RES / "values/styles.xml").write_text(styles)
print("icons, splash screens and store graphics written")
