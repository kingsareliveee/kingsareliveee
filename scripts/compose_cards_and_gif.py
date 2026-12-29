"""
Skyhide Card & Ecosystem GIF Compositor
Composites crisp high-DPI typography and dark-glass framing over the Blender 4.3.2 renders.
Outputs:
  - assets/avatar-skyhide.png       (512x512)
  - assets/hero-skyhide.png         (1600x540)
  - assets/cards/card-<slug>.png    (8 x 720x360 + 1 x 1460x260 wide strip)
  - assets/ecosystem.gif            (1000x520 hub-and-spoke animated constellation)
"""

import os
import math
import json
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = os.path.join(ROOT, "build_3d")
ASSETS = os.path.join(ROOT, "assets")
CARDS = os.path.join(ASSETS, "cards")
os.makedirs(CARDS, exist_ok=True)

FONT_DIR = r"C:\Windows\Fonts"


def load_font(candidates, size):
    for name in candidates:
        path = os.path.join(FONT_DIR, name)
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


F_HERO_TITLE = load_font(["bahnschrift.ttf", "segoeuib.ttf", "arialbd.ttf"], 114)
F_HERO_SUB = load_font(["segoeui.ttf", "calibri.ttf", "arial.ttf"], 27)
F_HERO_EYEBROW = load_font(["CascadiaMono.ttf", "consolab.ttf", "arialbd.ttf"], 17)
F_HERO_META = load_font(["CascadiaMono.ttf", "consola.ttf", "arial.ttf"], 17)

F_CARD_EYE = load_font(["CascadiaMono.ttf", "consolab.ttf"], 14)
F_CARD_TITLE = load_font(["bahnschrift.ttf", "segoeuib.ttf"], 37)
F_CARD_BODY = load_font(["segoeui.ttf", "calibri.ttf"], 18)
F_CARD_TAG = load_font(["CascadiaMono.ttf", "consolab.ttf"], 14)
F_CARD_META = load_font(["CascadiaMono.ttf", "consola.ttf"], 13)

F_GIF_NAME = load_font(["bahnschrift.ttf", "segoeuib.ttf"], 21)
F_GIF_SUB = load_font(["CascadiaMono.ttf", "consola.ttf"], 14)
F_GIF_CENTER = load_font(["bahnschrift.ttf", "segoeuib.ttf"], 24)
F_GIF_TITLE = load_font(["CascadiaMono.ttf", "consolab.ttf"], 15)


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


def rounded_mask(size, radius):
    mask = Image.new("L", size, 0)
    d = ImageDraw.Draw(mask)
    d.rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius=radius, fill=255)
    return mask


def left_scrim(size, color_hex="#090C14", full_end=0.36, fade_end=0.72, max_alpha=246):
    w, h = size
    rgb = hex_rgb(color_hex)
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = ov.load()
    for x in range(w):
        t = x / float(max(w - 1, 1))
        if t <= full_end:
            a = max_alpha
        elif t >= fade_end:
            a = 0
        else:
            u = (t - full_end) / (fade_end - full_end)
            a = int(max_alpha * (1.0 - u * u * (3 - 2 * u)))
        for y in range(h):
            px[x, y] = (*rgb, a)
    return ov


def draw_pill(draw, xy, text, font, fg, bg, border, pad_x=12, pad_y=6, radius=9):
    x, y = xy
    bb = draw.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    box = (x, y, x + tw + pad_x * 2, y + th + pad_y * 2)
    draw.rounded_rectangle(box, radius=radius, fill=bg, outline=border, width=1)
    draw.text((x + pad_x, y + pad_y - bb[1]), text, font=font, fill=fg)
    return box[2] + 8


def draw_gradient_text(base_img, pos, text, font, c1="#FFFFFF", c2="#B78AFF", c3="#22D3EE"):
    w, h = base_img.size
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    md.text(pos, text, font=font, fill=255)
    bb = md.textbbox(pos, text, font=font)
    grad = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    r1, g1, b1 = hex_rgb(c1)
    r2, g2, b2 = hex_rgb(c2)
    r3, g3, b3 = hex_rgb(c3)
    span = max(bb[2] - bb[0], 1)
    for x in range(bb[0], bb[2] + 1):
        t = (x - bb[0]) / span
        if t < 0.55:
            u = t / 0.55
            c = (int(r1 + (r2 - r1) * u), int(g1 + (g2 - g1) * u), int(b1 + (b2 - b1) * u), 255)
        else:
            u = (t - 0.55) / 0.45
            c = (int(r2 + (r3 - r2) * u), int(g2 + (g3 - g2) * u), int(b2 + (b3 - b2) * u), 255)
        gd.line([(x, bb[1]), (x, bb[3])], fill=c)
    base_img.paste(grad, (0, 0), mask)


def build_avatar():
    src = os.path.join(BUILD, "avatar_raw.png")
    img = Image.open(src).convert("RGBA").resize((512, 512), Image.Resampling.LANCZOS)
    # Soft circular glow border hint
    ring = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    d = ImageDraw.Draw(ring)
    d.ellipse((14, 14, 498, 498), outline=(*hex_rgb("#B78AFF"), 55), width=3)
    img = Image.alpha_composite(img, ring)
    out = os.path.join(ASSETS, "avatar-skyhide.png")
    img.convert("RGB").save(out, "PNG", optimize=True)
    print(f"[SAVED] {out}")


def build_hero():
    src = os.path.join(BUILD, "hero_raw.png")
    raw = Image.open(src).convert("RGBA").resize((1600, 540), Image.Resampling.LANCZOS)
    scrim = left_scrim((1600, 540), "#080B13", full_end=0.28, fade_end=0.60, max_alpha=240)
    comp = Image.alpha_composite(raw, scrim)

    # Bottom vignette strip for clean integration with #0d1117
    bot = Image.new("RGBA", (1600, 540), (0, 0, 0, 0))
    bp = bot.load()
    gh_bg = hex_rgb("#0d1117")
    for y in range(470, 540):
        a = int(220 * ((y - 470) / 70.0) ** 1.6)
        for x in range(1600):
            bp[x, y] = (*gh_bg, a)
    comp = Image.alpha_composite(comp, bot)

    # Typography block on left
    d = ImageDraw.Draw(comp)
    x0 = 84
    # Eyebrow badge
    draw_pill(d, (x0, 96), "●  SKYHIDE  //  @kingsareliveee", F_HERO_EYEBROW,
              fg=hex_rgb("#67E8F9"), bg=(14, 24, 44, 220), border=(*hex_rgb("#22D3EE"), 125),
              pad_x=16, pad_y=9, radius=14)

    # Subtle glow behind wordmark
    glow_layer = Image.new("RGBA", (1600, 540), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow_layer)
    gd.text((x0 - 2, 162), "SKYHIDE", font=F_HERO_TITLE, fill=(*hex_rgb("#8B5CF6"), 72))
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(14))
    comp = Image.alpha_composite(comp, glow_layer)
    draw_gradient_text(comp, (x0 - 2, 162), "SKYHIDE", F_HERO_TITLE, "#FFFFFF", "#C4B5FD", "#22D3EE")

    d = ImageDraw.Draw(comp)
    d.text((x0 + 2, 304), "Building 3D tools, AI systems, audio engines & full-stack apps.",
           font=F_HERO_SUB, fill=(214, 223, 242, 245))
    d.text((x0 + 2, 344), "Turn circuits, sound, and ideas into software that actually ships.",
           font=F_HERO_SUB, fill=(148, 163, 194, 235))

    # Accent hairline divider
    d.line([(x0 + 2, 404), (x0 + 540, 404)], fill=(*hex_rgb("#6366F1"), 130), width=2)
    d.line([(x0 + 2, 404), (x0 + 185, 404)], fill=(*hex_rgb("#22D3EE"), 235), width=2)

    d.text((x0 + 2, 424), "17 PUBLIC REPOS   ·   11 LANGUAGES   ·   SIH 2026   ·   ACTIVE 2026",
           font=F_HERO_META, fill=(167, 139, 250, 235))

    # Rounded clip + crisp outer border on #0d1117 canvas
    canvas = Image.new("RGBA", (1600, 540), (*gh_bg, 255))
    mask = rounded_mask((1600, 540), 30)
    canvas.paste(comp, (0, 0), mask)
    cd = ImageDraw.Draw(canvas)
    cd.rounded_rectangle((1, 1, 1598, 538), radius=30, outline=(*hex_rgb("#6366F1"), 120), width=2)
    out = os.path.join(ASSETS, "hero-skyhide.png")
    canvas.convert("RGB").save(out, "PNG", optimize=True)
    print(f"[SAVED] {out}")


CARD_SPECS = [
    {
        "slug": "echo",
        "render": "echo.png",
        "repo": "Echo",
        "eyebrow": "DEFENCE AI · SIH 2026",
        "title": "Echo Shield",
        "lines": ["AI/ML adaptive noise cancellation for", "defence vehicles. FPGA + Jetson concept."],
        "tags": ["Python", "JS", "Docker", "ANC"],
        "meta": "25.2 MB  ·  PS SIH26052  ·  Pushed Sep 2026",
        "accent": "#22D3EE",
    },
    {
        "slug": "tricard",
        "render": "tricard.png",
        "repo": "tricard",
        "eyebrow": "3D CIRCUIT IDE",
        "title": "TRICARD V4",
        "lines": ["Design, connect & simulate electronics", "with synced 2D schematics & 3D view."],
        "tags": ["TypeScript", "Three.js", "React", "Vite"],
        "meta": "455 KB  ·  Pinned  ·  Pushed Dec 2026",
        "accent": "#B78AFF",
    },
    {
        "slug": "musicckk",
        "render": "musicckk.png",
        "repo": "musicckk",
        "eyebrow": "MUSIC STREAMING",
        "title": "Musick",
        "lines": ["Full-stack audio streaming with fuzzy", "search, playlists, edge proxy & sync."],
        "tags": ["TypeScript", "Supabase", "CF Worker"],
        "meta": "989 KB  ·  Pinned  ·  Pushed Dec 2026",
        "accent": "#F472B6",
    },
    {
        "slug": "everything-ai",
        "render": "everything-ai.png",
        "repo": "everything-ai",
        "eyebrow": "AI WORKFLOWS & 3D",
        "title": "Everything AI",
        "lines": ["Bundled agent plugins & 11 skills for", "3D, film, Claude SDK & orchestration."],
        "tags": ["Shell", "Python", "JS", "TS"],
        "meta": "1.0 MB  ·  Latest  ·  Pushed Dec 29, 2026",
        "accent": "#A78BFA",
    },
    {
        "slug": "kuber-vault",
        "render": "kuber-vault.png",
        "repo": "kuber-vault",
        "eyebrow": "OFFLINE FINANCE · ANDROID",
        "title": "Kuber Vault",
        "lines": ["Local-first expense & analytics app", "with Dexie IndexedDB & Capacitor APK."],
        "tags": ["TypeScript", "Dexie", "Capacitor"],
        "meta": "2.3 MB  ·  Web + Android  ·  Jul 2026",
        "accent": "#10B981",
    },
    {
        "slug": "elex-vault",
        "render": "elex-vault.png",
        "repo": "elex-vault",
        "eyebrow": "ACADEMIC PORTAL + ADMIN",
        "title": "ELEX Vault",
        "lines": ["ELEX DAVV question paper hub paired", "with dedicated elex-vault-admin panel."],
        "tags": ["TypeScript", "Supabase", "Recharts"],
        "meta": "1.6 MB  ·  Pinned (×2)  ·  Jul 2026",
        "accent": "#38BDF8",
    },
    {
        "slug": "meetwithtripathi",
        "render": "meetwithtripathi.png",
        "repo": "meetwithtripathi-clean",
        "eyebrow": "REALTIME WEBRTC VIDEO",
        "title": "MeetwithTripathi",
        "lines": ["Anonymous room-code video calls with", "live chat via Supabase Realtime."],
        "tags": ["TypeScript", "WebRTC", "Zustand"],
        "meta": "2.4 MB  ·  Glass UI  ·  May 2026",
        "accent": "#22D3EE",
    },
    {
        "slug": "jmvtc-bill",
        "render": "jmvtc-bill.png",
        "repo": "jmvtc-bill",
        "eyebrow": "GST BILLING & PDF ENGINE",
        "title": "JMVTC Bill",
        "lines": ["Transport invoicing with party/truck", "masters, GSTIN schema & PDF export."],
        "tags": ["TypeScript", "PLpgSQL", "html2pdf"],
        "meta": "1.4 MB  ·  Full-Stack  ·  Jun 2026",
        "accent": "#14B8A6",
    },
]


def build_card(spec):
    w, h = 720, 360
    raw = Image.open(os.path.join(BUILD, spec["render"])).convert("RGBA").resize((w, h), Image.Resampling.LANCZOS)
    scrim = left_scrim((w, h), "#080B13", full_end=0.38, fade_end=0.76, max_alpha=248)
    comp = Image.alpha_composite(raw, scrim)
    d = ImageDraw.Draw(comp)
    acc = hex_rgb(spec["accent"])

    x0 = 32
    # Accent glow top bar
    d.line([(x0, 26), (x0 + 66, 26)], fill=(*acc, 240), width=3)
    draw_pill(d, (x0, 42), spec["eyebrow"], F_CARD_EYE,
              fg=acc, bg=(12, 18, 30, 220), border=(*acc, 110), pad_x=11, pad_y=6, radius=9)

    d.text((x0, 88), spec["title"], font=F_CARD_TITLE, fill=(248, 250, 255, 255))

    y = 148
    for line in spec["lines"]:
        d.text((x0, y), line, font=F_CARD_BODY, fill=(182, 194, 218, 242))
        y += 27

    # Tech stack pills
    tx = x0
    for tag in spec["tags"]:
        tx = draw_pill(d, (tx, 232), tag, F_CARD_TAG,
                       fg=(232, 238, 252), bg=(20, 27, 44, 225), border=(*acc, 95),
                       pad_x=10, pad_y=6, radius=8)

    # Bottom separator + telemetry
    d.line([(x0, 294), (390, 294)], fill=(*acc, 65), width=1)
    d.ellipse((x0, 314, x0 + 8, 322), fill=(*acc, 255))
    d.text((x0 + 16, 309), spec["meta"], font=F_CARD_META, fill=(154, 168, 196, 235))

    gh_bg = hex_rgb("#0d1117")
    canvas = Image.new("RGBA", (w, h), (*gh_bg, 255))
    canvas.paste(comp, (0, 0), rounded_mask((w, h), 24))
    cd = ImageDraw.Draw(canvas)
    cd.rounded_rectangle((1, 1, w - 2, h - 2), radius=24, outline=(*acc, 115), width=2)
    out = os.path.join(CARDS, f"card-{spec['slug']}.png")
    canvas.convert("RGB").save(out, "PNG", optimize=True)
    print(f"[SAVED] {out}")


def build_java_banner():
    w, h = 1460, 250
    bg = Image.new("RGBA", (w, h), (*hex_rgb("#080B13"), 255))
    raw = Image.open(os.path.join(BUILD, "java.png")).convert("RGBA").resize((660, 330), Image.Resampling.LANCZOS)
    raw = raw.crop((80, 42, 660, 292))  # 580x250 focused right crop on the 30-block tower
    # Smooth fade mask on left edge of the 3D render
    fade = Image.new("L", raw.size, 255)
    fp = fade.load()
    for x in range(160):
        a = int(255 * (x / 160.0) ** 1.5)
        for y in range(raw.size[1]):
            fp[x, y] = a
    bg.paste(raw, (w - raw.size[0], 0), fade)

    d = ImageDraw.Draw(bg)
    acc = hex_rgb("#F59E0B")
    x0 = 48
    draw_pill(d, (x0, 36), "FOUNDATIONS TRACK · JAVA & OOP", F_CARD_EYE,
              fg=acc, bg=(26, 20, 12, 230), border=(*acc, 120), pad_x=12, pad_y=6, radius=9)
    d.text((x0, 82), "30 Days of Java", font=F_CARD_TITLE, fill=(252, 250, 245, 255))
    d.text((x0, 136), "Daily programming journal from basics to OOP — loops, arrays, strings, methods & problem solving.",
           font=F_CARD_BODY, fill=(196, 198, 212, 242))
    tx = x0
    for tag in ["Java", "OOP", "Data Structures", "Loops & Arrays", "35.3 KB"]:
        tx = draw_pill(d, (tx, 184), tag, F_CARD_TAG,
                       fg=(254, 243, 199), bg=(32, 24, 16, 225), border=(*acc, 105),
                       pad_x=11, pad_y=6, radius=8)

    canvas = Image.new("RGBA", (w, h), (*hex_rgb("#0d1117"), 255))
    canvas.paste(bg, (0, 0), rounded_mask((w, h), 24))
    cd = ImageDraw.Draw(canvas)
    cd.rounded_rectangle((1, 1, w - 2, h - 2), radius=24, outline=(*acc, 115), width=2)
    out = os.path.join(CARDS, "card-30-days-of-java.png")
    canvas.convert("RGB").save(out, "PNG", optimize=True)
    print(f"[SAVED] {out}")


def cubic_bezier(p0, p1, p2, p3, t):
    mt = 1.0 - t
    x = mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0]
    y = mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1]
    return (x, y)


def build_ecosystem_gif():
    """Animated hub-and-spoke ecosystem constellation centered on the Blender 3D Skyhide emblem."""
    W, H = 1000, 520
    cx, cy = W // 2, H // 2 + 8
    bg_hex = "#0d1117"
    bg_rgb = hex_rgb(bg_hex)

    # Pre-render static background layer
    base = Image.new("RGBA", (W, H), (*bg_rgb, 255))
    bd = ImageDraw.Draw(base)

    # Header caption
    bd.text((W // 2, 26), "SKYHIDE  //  ACTIVE REPOSITORY CONSTELLATION", font=F_GIF_TITLE,
            fill=(167, 139, 250, 230), anchor="mm")

    # Concentric faint orbital rings
    for r, col, a in [(96, "#22D3EE", 42), (140, "#7C3AED", 36), (195, "#6366F1", 26)]:
        bd.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(*hex_rgb(col), a), width=1)

    nodes = [
        # Left side (x_anchor right edge connects to spoke)
        {"side": "L", "y": 108, "name": "Echo Shield", "sub": "Python · 25.2 MB · ANC", "color": "#22D3EE"},
        {"side": "L", "y": 212, "name": "TRICARD V4", "sub": "TypeScript · Three.js 3D", "color": "#B78AFF"},
        {"side": "L", "y": 316, "name": "Musick", "sub": "TS · Supabase · CF Worker", "color": "#F472B6"},
        {"side": "L", "y": 420, "name": "Everything AI", "sub": "Shell / Py · 11 Skills", "color": "#A78BFA"},
        # Right side
        {"side": "R", "y": 108, "name": "Kuber Vault", "sub": "TS · Capacitor Android", "color": "#10B981"},
        {"side": "R", "y": 212, "name": "ELEX Vault", "sub": "TS · Portal + Admin", "color": "#38BDF8"},
        {"side": "R", "y": 316, "name": "MeetwithTripathi", "sub": "TS · WebRTC Realtime", "color": "#22D3EE"},
        {"side": "R", "y": 420, "name": "JMVTC Bill", "sub": "TS · PLpgSQL · PDF", "color": "#14B8A6"},
    ]

    nw, nh = 264, 68
    spokes = []
    for idx, n in enumerate(nodes):
        acc = hex_rgb(n["color"])
        if n["side"] == "L":
            x0, y0 = 34, n["y"] - nh // 2
            p0 = (cx - 64, cy)
            p3 = (x0 + nw, n["y"])
            p1 = (cx - 140, cy)
            p2 = (p3[0] + 62, n["y"])
        else:
            x0, y0 = W - 34 - nw, n["y"] - nh // 2
            p0 = (cx + 64, cy)
            p3 = (x0, n["y"])
            p1 = (cx + 140, cy)
            p2 = (p3[0] - 62, n["y"])

        spokes.append((p0, p1, p2, p3, acc, idx * 0.125))
        # Dotted static spoke
        for s in range(0, 32, 2):
            pt = cubic_bezier(p0, p1, p2, p3, s / 31.0)
            bd.ellipse((pt[0] - 1.5, pt[1] - 1.5, pt[0] + 1.5, pt[1] + 1.5), fill=(*acc, 105))

        # Node card
        bd.rounded_rectangle((x0, y0, x0 + nw, y0 + nh), radius=14,
                             fill=(13, 18, 30, 245), outline=(*acc, 185), width=2)
        bd.ellipse((x0 + 16, y0 + 20, x0 + 26, y0 + 30), fill=(*acc, 255))
        bd.text((x0 + 36, y0 + 14), n["name"], font=F_GIF_NAME, fill=(244, 247, 255, 255))
        bd.text((x0 + 18, y0 + 40), n["sub"], font=F_GIF_SUB, fill=(166, 182, 210, 235))

    # Subtle stars
    star_pts = [(338, 66), (668, 72), (376, 468), (628, 462), (434, 92), (578, 444), (328, 258), (674, 268)]
    for sx, sy in star_pts:
        bd.ellipse((sx - 2, sy - 2, sx + 2, sy + 2), fill=(196, 181, 253, 130))

    # Center circular Blender avatar
    av = Image.open(os.path.join(ASSETS, "avatar-skyhide.png")).convert("RGBA").resize((120, 120), Image.Resampling.LANCZOS)
    amask = Image.new("L", (120, 120), 0)
    ImageDraw.Draw(amask).ellipse((0, 0, 119, 119), fill=255)
    base.paste(av, (cx - 60, cy - 60), amask)
    bd.ellipse((cx - 62, cy - 62, cx + 62, cy + 62), outline=(*hex_rgb("#B78AFF"), 235), width=3)
    # Clean dark pill behind SKYHIDE label so orbital ring never cuts through text
    bd.rounded_rectangle((cx - 58, cy + 84, cx + 58, cy + 114), radius=10,
                         fill=(13, 17, 23, 248), outline=(*hex_rgb("#6366F1"), 160), width=1)
    bd.text((cx, cy + 99), "SKYHIDE", font=F_GIF_CENTER, fill=(244, 247, 255, 255), anchor="mm")

    frames = []
    n_frames = 24
    for f in range(n_frames):
        phase = f / float(n_frames)
        fr = base.copy()
        fd = ImageDraw.Draw(fr)

        # Dotted rotating halo dots around center avatar
        halo_cols = ["#22D3EE", "#B78AFF", "#F472B6", "#6366F1"]
        for k in range(16):
            ang = phase * math.pi * 2.0 + k * (math.pi * 2.0 / 16.0)
            hx = cx + math.cos(ang) * 76
            hy = cy + math.sin(ang) * 76
            col = hex_rgb(halo_cols[k % len(halo_cols)])
            fd.ellipse((hx - 2.6, hy - 2.6, hx + 2.6, hy + 2.6), fill=(*col, 215))

        # Traveling data packet pulses along every spoke
        for (p0, p1, p2, p3, acc, offset) in spokes:
            for j in range(2):
                t = (phase + offset + j * 0.5) % 1.0
                pt = cubic_bezier(p0, p1, p2, p3, t)
                fd.ellipse((pt[0] - 8, pt[1] - 8, pt[0] + 8, pt[1] + 8), fill=(*acc, 65))
                fd.ellipse((pt[0] - 4, pt[1] - 4, pt[0] + 4, pt[1] + 4), fill=(240, 250, 255, 255))

        # Quantize to clean RGB palette GIF
        frames.append(fr.convert("RGB").quantize(colors=128, method=Image.Quantize.MEDIANCUT))

    out = os.path.join(ASSETS, "ecosystem.gif")
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=65, loop=0, optimize=True)
    print(f"[SAVED] {out} ({os.path.getsize(out) // 1024} KB)")


def main():
    build_avatar()
    build_hero()
    for spec in CARD_SPECS:
        build_card(spec)
    build_java_banner()
    build_ecosystem_gif()
    print("[COMPOSITE] Complete.")


if __name__ == "__main__":
    main()
