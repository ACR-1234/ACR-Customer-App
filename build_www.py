"""Copy the web app into www/ for the Android build, switching it to live mode and local fonts."""
import re, sys, pathlib
src = pathlib.Path(sys.argv[1]).read_text()
root = pathlib.Path(__file__).resolve().parent.parent
h = src.replace("demo:true,", "demo:false,", 1)
assert "demo:false," in h
faces = "".join(f"@font-face{{font-family:{fam};font-style:normal;font-weight:{w};font-display:swap;src:url(fonts/{key}-latin-{w}-normal.woff2) format('woff2')}}"
                for fam, key, ws in (("Montserrat", "montserrat", (600, 700, 800)), ("Inter", "inter", (400, 500, 600, 700))) for w in ws)
h = re.sub(r'<link rel="preconnect"[^>]*>\s*<link href="https://fonts.googleapis.com[^>]*>', f"<style>{faces}</style>", h, count=1)
assert "fonts.googleapis" not in h
h = h.replace('<meta name="viewport" content="width=device-width,initial-scale=1">',
              '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n<meta name="theme-color" content="#153663">', 1)
safe = ("<style>.hdr{padding-top:max(env(safe-area-inset-top,0px),var(--safe-area-inset-top,0px))}"
        ".tabs{padding-bottom:max(env(safe-area-inset-bottom,0px),var(--safe-area-inset-bottom,0px))}"
        ".toast{bottom:calc(84px + max(env(safe-area-inset-bottom,0px),var(--safe-area-inset-bottom,0px)))}"
        "html{-webkit-tap-highlight-color:transparent}</style>")
h = h.replace("</head>", safe + "</head>", 1)
(root / "www" / "index.html").write_text(h)
print("www/index.html written,", len(h), "bytes")
