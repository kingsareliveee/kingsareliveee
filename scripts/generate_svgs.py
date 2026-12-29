"""
Skyhide Animated SVG & Isometric Skyline Generator
Produces:
  - assets/hero-bar.svg
  - assets/orbit.svg
  - assets/skills-langs.svg
  - assets/wave.svg
  - profile-3d-contrib/skyhide-repo-skyline.svg
"""

import os
import json
import math
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
CONTRIB = os.path.join(ROOT, "profile-3d-contrib")
os.makedirs(ASSETS, exist_ok=True)
os.makedirs(CONTRIB, exist_ok=True)

LANG_COLORS = {
    "TypeScript": "#3B82F6",
    "Python": "#22D3EE",
    "JavaScript": "#F1E05A",
    "CSS": "#A78BFA",
    "PLpgSQL": "#34D399",
    "Shell": "#10B981",
    "Java": "#F59E0B",
    "HTML": "#FB7185",
    "Dockerfile": "#38BDF8",
    "PowerShell": "#818CF8",
    "Batchfile": "#94A3B8",
}


def load_snapshot():
    with open(os.path.join(ROOT, "data", "repos_snapshot.json"), "r", encoding="utf-8") as f:
        return json.load(f)


def fmt_kb(bytes_val):
    kb = bytes_val / 1024.0
    if kb >= 1024:
        return f"{kb / 1024.0:.2f} MB"
    return f"{kb:.0f} KB"


def build_hero_bar(snap):
    n_repos = snap["publicReposCount"]
    n_langs = len(snap["languagesBytes"])
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="86" viewBox="0 0 1200 86" role="img" aria-label="Skyhide animated rail">
  <defs>
    <linearGradient id="railGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0d1117"/>
      <stop offset="18%" stop-color="#6366F1"/>
      <stop offset="50%" stop-color="#B78AFF"/>
      <stop offset="82%" stop-color="#22D3EE"/>
      <stop offset="100%" stop-color="#0d1117"/>
    </linearGradient>
    <filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur stdDeviation="4.5" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>
  <rect width="1200" height="86" fill="#0d1117"/>

  <!-- Twinkling accent stars -->
  <circle cx="96" cy="22" r="2" fill="#22D3EE"><animate attributeName="opacity" values="0.2;1;0.2" dur="2.6s" repeatCount="indefinite"/></circle>
  <circle cx="215" cy="64" r="1.7" fill="#B78AFF"><animate attributeName="opacity" values="0.8;0.15;0.8" dur="3.1s" repeatCount="indefinite"/></circle>
  <circle cx="990" cy="20" r="2" fill="#B78AFF"><animate attributeName="opacity" values="0.25;1;0.25" dur="2.3s" repeatCount="indefinite"/></circle>
  <circle cx="1108" cy="62" r="1.8" fill="#22D3EE"><animate attributeName="opacity" values="0.9;0.2;0.9" dur="3.4s" repeatCount="indefinite"/></circle>

  <!-- Marching dashed rail -->
  <line x1="120" y1="24" x2="1080" y2="24" stroke="url(#railGrad)" stroke-width="2" stroke-dasharray="10 10">
    <animate attributeName="stroke-dashoffset" from="0" to="-40" dur="2.2s" repeatCount="indefinite"/>
  </line>
  <!-- Gliding glowing photon -->
  <circle cy="24" r="5" fill="#67E8F9" filter="url(#glow)">
    <animate attributeName="cx" values="140;1060;140" dur="6.4s" repeatCount="indefinite" calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1"/>
  </circle>

  <!-- Centered mono telemetry readout -->
  <text x="600" y="59" text-anchor="middle" font-family="Cascadia Mono, Consolas, Menlo, monospace" font-size="14" font-weight="600" letter-spacing="3.5" fill="#C4B5FD">
    <tspan fill="#22D3EE">&#9679;</tspan>&#160;&#160;SKYHIDE  //  {n_repos} PUBLIC REPOS  &#183;  {n_langs} LANGUAGES  &#183;  3D + AI + FULL-STACK&#160;&#160;<tspan fill="#B78AFF">&#9679;</tspan>
  </text>
</svg>
"""
    path = os.path.join(ASSETS, "hero-bar.svg")
    with open(path, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"[SAVED] {path}")


def build_orbit():
    svg = """<svg xmlns="http://www.w3.org/2000/svg" width="920" height="290" viewBox="0 0 920 290" role="img" aria-label="Skyhide orbiting tech stack">
  <defs>
    <radialGradient id="coreSphere" cx="35%" cy="32%" r="68%">
      <stop offset="0%" stop-color="#F5F3FF"/>
      <stop offset="28%" stop-color="#C4B5FD"/>
      <stop offset="68%" stop-color="#6D28D9"/>
      <stop offset="100%" stop-color="#1E1B4B"/>
    </radialGradient>
    <linearGradient id="ringOuter" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#22D3EE" stop-opacity="0.85"/>
      <stop offset="50%" stop-color="#B78AFF" stop-opacity="0.6"/>
      <stop offset="100%" stop-color="#6366F1" stop-opacity="0.85"/>
    </linearGradient>
    <linearGradient id="ringInner" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#B78AFF" stop-opacity="0.9"/>
      <stop offset="100%" stop-color="#22D3EE" stop-opacity="0.45"/>
    </linearGradient>
    <filter id="softGlow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="10" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <path id="orbitA" d="M 118,136 A 342,84 0 1,0 802,136 A 342,84 0 1,0 118,136"/>
    <path id="orbitB" d="M 220,136 A 240,56 0 1,0 700,136 A 240,56 0 1,0 220,136"/>
  </defs>

  <rect width="920" height="290" rx="20" fill="#0d1117"/>

  <!-- Background stars -->
  <circle cx="88" cy="48" r="1.8" fill="#67E8F9"><animate attributeName="opacity" values="0.2;0.95;0.2" dur="2.8s" repeatCount="indefinite"/></circle>
  <circle cx="834" cy="54" r="2.1" fill="#C4B5FD"><animate attributeName="opacity" values="0.85;0.15;0.85" dur="3.2s" repeatCount="indefinite"/></circle>
  <circle cx="146" cy="242" r="1.6" fill="#A78BFA"><animate attributeName="opacity" values="0.2;0.9;0.2" dur="2.4s" repeatCount="indefinite"/></circle>
  <circle cx="778" cy="236" r="1.8" fill="#22D3EE"><animate attributeName="opacity" values="0.9;0.2;0.9" dur="3.6s" repeatCount="indefinite"/></circle>

  <!-- Tilted dashed ellipses -->
  <ellipse cx="460" cy="136" rx="342" ry="84" fill="none" stroke="url(#ringOuter)" stroke-width="1.8" stroke-dasharray="9 9">
    <animate attributeName="stroke-dashoffset" from="0" to="-180" dur="12s" repeatCount="indefinite"/>
  </ellipse>
  <ellipse cx="460" cy="136" rx="240" ry="56" fill="none" stroke="url(#ringInner)" stroke-width="1.5" stroke-dasharray="6 8">
    <animate attributeName="stroke-dashoffset" from="0" to="140" dur="9s" repeatCount="indefinite"/>
  </ellipse>

  <!-- Ambient sphere aura -->
  <circle cx="460" cy="136" r="76" fill="#7C3AED" opacity="0.22" filter="url(#softGlow)"/>

  <!-- Central 3D-shaded sphere -->
  <circle cx="460" cy="136" r="56" fill="url(#coreSphere)">
    <animate attributeName="r" values="55;59;55" dur="4.8s" repeatCount="indefinite"/>
  </circle>
  <!-- Subtle crater / surface depth arcs -->
  <circle cx="442" cy="120" r="10" fill="#DDD6FE" opacity="0.16"/>
  <circle cx="484" cy="148" r="13" fill="#1E1B4B" opacity="0.24"/>
  <circle cx="472" cy="112" r="5" fill="#FFFFFF" opacity="0.28"/>
  <text x="460" y="149" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="38" font-weight="800" fill="#0d1117" opacity="0.88">S</text>

  <!-- Outer orbit pills (4) -->
  <g>
    <animateMotion dur="13s" repeatCount="indefinite" begin="0s"><mpath href="#orbitA"/></animateMotion>
    <rect x="-24" y="-13" width="48" height="26" rx="13" fill="#111827" stroke="#22D3EE" stroke-width="1.8"/>
    <text x="0" y="5" text-anchor="middle" font-family="Cascadia Mono, Consolas, monospace" font-size="12" font-weight="700" fill="#67E8F9">TS</text>
  </g>
  <g>
    <animateMotion dur="13s" repeatCount="indefinite" begin="-3.25s"><mpath href="#orbitA"/></animateMotion>
    <rect x="-24" y="-13" width="48" height="26" rx="13" fill="#111827" stroke="#B78AFF" stroke-width="1.8"/>
    <text x="0" y="5" text-anchor="middle" font-family="Cascadia Mono, Consolas, monospace" font-size="12" font-weight="700" fill="#DDD6FE">PY</text>
  </g>
  <g>
    <animateMotion dur="13s" repeatCount="indefinite" begin="-6.5s"><mpath href="#orbitA"/></animateMotion>
    <rect x="-24" y="-13" width="48" height="26" rx="13" fill="#111827" stroke="#F472B6" stroke-width="1.8"/>
    <text x="0" y="5" text-anchor="middle" font-family="Cascadia Mono, Consolas, monospace" font-size="12" font-weight="700" fill="#FBCFE8">3D</text>
  </g>
  <g>
    <animateMotion dur="13s" repeatCount="indefinite" begin="-9.75s"><mpath href="#orbitA"/></animateMotion>
    <rect x="-24" y="-13" width="48" height="26" rx="13" fill="#111827" stroke="#10B981" stroke-width="1.8"/>
    <text x="0" y="5" text-anchor="middle" font-family="Cascadia Mono, Consolas, monospace" font-size="12" font-weight="700" fill="#A7F3D0">AI</text>
  </g>

  <!-- Inner orbit pills (2) -->
  <g>
    <animateMotion dur="8.5s" repeatCount="indefinite" begin="-1.2s"><mpath href="#orbitB"/></animateMotion>
    <rect x="-25" y="-12" width="50" height="24" rx="12" fill="#0F172A" stroke="#38BDF8" stroke-width="1.6"/>
    <text x="0" y="4.5" text-anchor="middle" font-family="Cascadia Mono, Consolas, monospace" font-size="11" font-weight="700" fill="#BAE6FD">RTC</text>
  </g>
  <g>
    <animateMotion dur="8.5s" repeatCount="indefinite" begin="-5.45s"><mpath href="#orbitB"/></animateMotion>
    <rect x="-25" y="-12" width="50" height="24" rx="12" fill="#0F172A" stroke="#F59E0B" stroke-width="1.6"/>
    <text x="0" y="4.5" text-anchor="middle" font-family="Cascadia Mono, Consolas, monospace" font-size="11" font-weight="700" fill="#FDE68A">SQL</text>
  </g>

  <text x="460" y="266" text-anchor="middle" font-family="Cascadia Mono, Consolas, monospace" font-size="13" font-weight="600" letter-spacing="5" fill="#94A3B8">CORE SYSTEMS IN ORBIT</text>
</svg>
"""
    path = os.path.join(ASSETS, "orbit.svg")
    with open(path, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"[SAVED] {path}")


def build_skills_langs(snap):
    langs = snap["languagesBytes"]
    total = sum(langs.values()) or 1
    ordered = sorted(langs.items(), key=lambda kv: -kv[1])

    # Top 7 languages + Other
    top = ordered[:7]
    other_bytes = sum(v for _, v in ordered[7:])
    if other_bytes > 0:
        top.append(("HTML & Infra", other_bytes))

    # Build stacked horizontal bar segments (width 418)
    bar_w = 418
    stack_rects = []
    cx = 36
    for name, bval in top:
        seg_w = max(3.0, (bval / total) * bar_w)
        col = LANG_COLORS.get(name, "#64748B")
        stack_rects.append(f'<rect x="{cx:.1f}" y="78" width="{seg_w:.1f}" height="14" fill="{col}"/>')
        cx += seg_w

    # Left column language bars (true proportional widths + subtle shimmer, crisp on frame 0!)
    left_rows = []
    for i, (name, bval) in enumerate(top):
        pct = (bval / total) * 100.0
        y = 114 + i * 32
        col = LANG_COLORS.get(name, "#94A3B8")
        fill_w = max(5.0, (pct / 100.0) * 204.0)
        delay = round(i * 0.25, 2)
        left_rows.append(f"""
  <circle cx="42" cy="{y + 7}" r="4.5" fill="{col}"/>
  <text x="56" y="{y + 11}" font-family="Segoe UI, Arial, sans-serif" font-size="13" font-weight="600" fill="#E2E8F0">{escape(name)}</text>
  <rect x="166" y="{y + 1}" width="204" height="12" rx="6" fill="#1E293B"/>
  <rect x="166" y="{y + 1}" width="{fill_w:.1f}" height="12" rx="6" fill="{col}">
    <animate attributeName="opacity" values="0.82;1;0.82" dur="3.4s" begin="{delay}s" repeatCount="indefinite"/>
  </rect>
  <text x="454" y="{y + 11}" text-anchor="end" font-family="Cascadia Mono, Consolas, monospace" font-size="11.5" fill="#94A3B8">{pct:4.1f}% &#183; {fmt_kb(bval)}</text>""")

    # Right column domain capability bars (mapped to actual repo evidence; rendered full on frame 0 with liquid shimmer!)
    domains = [
        ("Full-Stack TS & React", 0.94, "tricard · musicckk · elex-vault"),
        ("AI / ML & Audio DSP", 0.86, "Echo Shield · everything-ai"),
        ("3D / WebGL / Three.js", 0.80, "tricard Viewport3D · Blender"),
        ("Realtime WebRTC & Edge", 0.82, "meetwithtripathi · CF Worker"),
        ("Offline-First & Android", 0.78, "kuber-vault · Dexie · Capacitor"),
        ("SQL & Schema Design", 0.76, "Supabase · PLpgSQL · jmvtc-bill"),
    ]
    right_rows = []
    for i, (label, ratio, hint) in enumerate(domains):
        y = 92 + i * 47
        tw = round(ratio * 424.0, 1)
        delay = round(i * 0.28, 2)
        right_rows.append(f"""
  <text x="530" y="{y}" font-family="Segoe UI, Arial, sans-serif" font-size="13.5" font-weight="600" fill="#E9D5FF">{escape(label)}</text>
  <text x="954" y="{y}" text-anchor="end" font-family="Cascadia Mono, Consolas, monospace" font-size="11" fill="#64748B">{escape(hint)}</text>
  <rect x="530" y="{y + 9}" width="424" height="12" rx="6" fill="#1E293B"/>
  <rect x="530" y="{y + 9}" width="{tw}" height="12" rx="6" fill="url(#shimmer)">
    <animate attributeName="opacity" values="0.88;1;0.88" dur="3.6s" begin="{delay}s" repeatCount="indefinite"/>
  </rect>""")

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="990" height="422" viewBox="0 0 990 422" role="img" aria-label="Skyhide real language breakdown and domain capabilities">
  <defs>
    <linearGradient id="shimmer" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#6366F1"/>
      <stop offset="50%" stop-color="#B78AFF"/>
      <stop offset="100%" stop-color="#22D3EE"/>
      <animate attributeName="x1" values="-0.3;0.2;-0.3" dur="4.2s" repeatCount="indefinite"/>
      <animate attributeName="x2" values="0.9;1.4;0.9" dur="4.2s" repeatCount="indefinite"/>
    </linearGradient>
    <clipPath id="stackClip"><rect x="36" y="78" width="418" height="14" rx="7"/></clipPath>
  </defs>

  <rect width="990" height="422" rx="20" fill="#0d1117"/>

  <!-- Left glass panel -->
  <rect x="14" y="14" width="468" height="394" rx="16" fill="#0A0E17" stroke="#1E293B" stroke-width="1.5"/>
  <text x="36" y="48" font-family="Cascadia Mono, Consolas, monospace" font-size="13" font-weight="700" letter-spacing="2" fill="#22D3EE">LANGUAGE TELEMETRY</text>
  <text x="454" y="48" text-anchor="end" font-family="Cascadia Mono, Consolas, monospace" font-size="11.5" fill="#64748B">{fmt_kb(total)} PUBLIC CODE</text>
  <g clip-path="url(#stackClip)">
    {"".join(stack_rects)}
  </g>
  {"".join(left_rows)}
  <text x="36" y="392" font-family="Cascadia Mono, Consolas, monospace" font-size="10.5" fill="#475569">Computed from GitHub API bytes across {snap["publicReposCount"]} public repos ({snap["generatedDate"]})</text>

  <!-- Right glass panel -->
  <rect x="504" y="14" width="472" height="394" rx="16" fill="#0A0E17" stroke="#1E293B" stroke-width="1.5"/>
  <text x="530" y="48" font-family="Cascadia Mono, Consolas, monospace" font-size="13" font-weight="700" letter-spacing="2" fill="#B78AFF">ENGINEERING DOMAINS</text>
  <text x="954" y="48" text-anchor="end" font-family="Cascadia Mono, Consolas, monospace" font-size="11.5" fill="#64748B">EVIDENCE-MAPPED</text>
  <line x1="530" y1="62" x2="954" y2="62" stroke="#1E293B" stroke-width="1"/>
  {"".join(right_rows)}
  <text x="530" y="392" font-family="Cascadia Mono, Consolas, monospace" font-size="10.5" fill="#475569">Auto-refreshed via .github/workflows/update-stats.yml</text>
</svg>
"""
    path = os.path.join(ASSETS, "skills-langs.svg")
    with open(path, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"[SAVED] {path}")


def build_repo_skyline(snap):
    """True 3-face isometric 3D SVG skyline of all non-empty public repos (log-scaled by KB)."""
    repos = sorted(snap["repos"], key=lambda r: r["pushed"])
    n = len(repos)
    W, H = 1040, 492

    def shade(hex_c, factor):
        hex_c = hex_c.lstrip("#")
        r, g, b = [int(hex_c[i:i+2], 16) for i in (0, 2, 4)]
        return f"#{max(0, min(255, int(r * factor))):02x}{max(0, min(255, int(g * factor))):02x}{max(0, min(255, int(b * factor))):02x}"

    max_log = max(math.log10(max(r["sizeKB"], 10)) for r in repos)
    min_log = min(math.log10(max(r["sizeKB"], 10)) for r in repos)

    towers = []
    for idx, r in enumerate(repos):
        row = idx // 7  # 0 = older (back row), 1 = newer (front row)
        col = idx % 7
        bx = 162 + col * 108 + (18 if row == 1 else -18)
        by = (262 if row == 0 else 408) + (col % 2) * 8

        norm = (math.log10(max(r["sizeKB"], 10)) - min_log) / max(max_log - min_log, 0.01)
        bh = 24 + norm * 92  # capped at 116px so back/front rows have clean vertical separation
        base_col = LANG_COLORS.get(r["primary"], "#8B5CF6")
        top_c = shade(base_col, 1.18)
        left_c = shade(base_col, 0.82)
        right_c = shade(base_col, 0.56)

        dx = 26
        dy = 13
        ty = by - bh
        top_pts = f"{bx},{ty - dy} {bx + dx},{ty} {bx},{ty + dy} {bx - dx},{ty}"
        left_pts = f"{bx - dx},{ty} {bx},{ty + dy} {bx},{by + dy} {bx - dx},{by}"
        right_pts = f"{bx},{ty + dy} {bx + dx},{ty} {bx + dx},{by} {bx},{by + dy}"

        short = r["name"].replace("meetwithtripathi-clean", "meet-clean").replace("meetwithtripathi", "meet-v1").replace("kuber-vault-main", "kuber-main").replace("elex-vault-admin", "elex-admin").replace("30-days-of-java", "30d-java")
        size_lbl = f"{r['sizeKB']/1000:.1f}M" if r["sizeKB"] >= 1000 else f"{r['sizeKB']}K"
        delay = round(idx * 0.35, 2)

        towers.append(f"""
  <g class="tower" style="animation-delay: -{delay}s;">
    <polygon points="{left_pts}" fill="{left_c}" stroke="#0d1117" stroke-width="1"/>
    <polygon points="{right_pts}" fill="{right_c}" stroke="#0d1117" stroke-width="1"/>
    <polygon points="{top_pts}" fill="{top_c}" stroke="#ffffff" stroke-opacity="0.22" stroke-width="0.9"/>
    <text x="{bx}" y="{ty - dy - 18}" text-anchor="middle" font-family="Cascadia Mono, Consolas, monospace" font-size="10.5" font-weight="700" fill="#E2E8F0">{escape(short)}</text>
    <text x="{bx}" y="{ty - dy - 6}" text-anchor="middle" font-family="Cascadia Mono, Consolas, monospace" font-size="9.5" fill="{top_c}">{size_lbl}</text>
  </g>""")

    legend_items = []
    leg_langs = [("TypeScript", "#3B82F6"), ("Python", "#22D3EE"), ("Shell", "#10B981"), ("Java", "#F59E0B")]
    for i, (ln, lc) in enumerate(leg_langs):
        lx = 36 + i * 116
        legend_items.append(
            f'<rect x="{lx}" y="454" width="10" height="10" rx="2" fill="{lc}"/>'
            f'<text x="{lx + 16}" y="463" font-family="Cascadia Mono, Consolas, monospace" font-size="11" fill="#94A3B8">{ln}</text>'
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Isometric 3D repository architecture skyline">
  <style>
    .tower {{
      animation: breathe 5.2s ease-in-out infinite;
    }}
    @keyframes breathe {{
      0%, 100% {{ transform: translateY(0px); }}
      50% {{ transform: translateY(-4px); }}
    }}
  </style>
  <defs>
    <radialGradient id="floorGlow" cx="50%" cy="62%" r="52%">
      <stop offset="0%" stop-color="#312E81" stop-opacity="0.38"/>
      <stop offset="100%" stop-color="#0d1117" stop-opacity="0"/>
    </radialGradient>
  </defs>

  <rect width="{W}" height="{H}" rx="20" fill="#0d1117" stroke="#1E293B" stroke-width="1.5"/>
  <ellipse cx="520" cy="316" rx="460" ry="132" fill="url(#floorGlow)"/>

  <!-- Header -->
  <text x="36" y="42" font-family="Cascadia Mono, Consolas, monospace" font-size="14" font-weight="700" letter-spacing="2.5" fill="#22D3EE">3D REPOSITORY SKYLINE</text>
  <text x="36" y="62" font-family="Segoe UI, Arial, sans-serif" font-size="12.5" fill="#94A3B8">All {n} non-empty public repositories · Height = log₁₀(repo size KB) · Back row = older, Front row = latest</text>
  <text x="1004" y="44" text-anchor="end" font-family="Cascadia Mono, Consolas, monospace" font-size="12" fill="#B78AFF">MAY 2026 &#8594; DEC 2026</text>

  <!-- Subtle isometric horizon stripes -->
  <line x1="88" y1="282" x2="952" y2="282" stroke="#1E293B" stroke-dasharray="4 6" stroke-width="1"/>
  <line x1="112" y1="416" x2="928" y2="416" stroke="#1E293B" stroke-dasharray="4 6" stroke-width="1"/>

  {"".join(towers)}

  <!-- Footer Legend -->
  <line x1="36" y1="440" x2="1004" y2="440" stroke="#1E293B" stroke-width="1"/>
  {"".join(legend_items)}
  <text x="1004" y="463" text-anchor="end" font-family="Cascadia Mono, Consolas, monospace" font-size="11" fill="#64748B">Live 365-day contrib skyline &amp; snake rendered below</text>
</svg>
"""
    path = os.path.join(CONTRIB, "skyhide-repo-skyline.svg")
    with open(path, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"[SAVED] {path}")


def build_wave():
    svg = """<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="176" viewBox="0 0 1200 176" role="img" aria-label="Skyhide wave footer">
  <defs>
    <clipPath id="waveClip"><rect x="1" y="1" width="1198" height="174" rx="22"/></clipPath>
    <linearGradient id="wBack" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#1E1B4B"/><stop offset="50%" stop-color="#4F46E5"/><stop offset="100%" stop-color="#1E1B4B"/>
    </linearGradient>
    <linearGradient id="wMid" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#6D28D9"/><stop offset="50%" stop-color="#B78AFF"/><stop offset="100%" stop-color="#6D28D9"/>
    </linearGradient>
    <linearGradient id="wFront" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0891B2"/><stop offset="50%" stop-color="#22D3EE"/><stop offset="100%" stop-color="#0891B2"/>
    </linearGradient>
  </defs>
  <g clip-path="url(#waveClip)">
    <rect width="1200" height="176" fill="#0d1117"/>

    <circle cx="140" cy="30" r="1.8" fill="#67E8F9"><animate attributeName="opacity" values="0.2;1;0.2" dur="2.5s" repeatCount="indefinite"/></circle>
    <circle cx="310" cy="18" r="1.5" fill="#C4B5FD"><animate attributeName="opacity" values="0.9;0.2;0.9" dur="3.1s" repeatCount="indefinite"/></circle>
    <circle cx="890" cy="22" r="1.8" fill="#B78AFF"><animate attributeName="opacity" values="0.25;0.95;0.25" dur="2.7s" repeatCount="indefinite"/></circle>
    <circle cx="1065" cy="34" r="1.6" fill="#22D3EE"><animate attributeName="opacity" values="0.85;0.2;0.85" dur="3.4s" repeatCount="indefinite"/></circle>

    <text x="600" y="54" text-anchor="middle" font-family="Bahnschrift, Segoe UI, Arial, sans-serif" font-size="25" font-weight="700" letter-spacing="6" fill="#F8FAFC">BUILT IN SILENCE  &#183;  SHIPPED TO SKY</text>

    <path fill="url(#wBack)" fill-opacity="0.72">
      <animate attributeName="d" dur="7.5s" repeatCount="indefinite" values="
        M0,96 C220,62 420,128 640,94 C860,60 1040,122 1200,88 L1200,176 L0,176 Z;
        M0,88 C200,126 430,60 660,100 C880,136 1050,68 1200,98 L1200,176 L0,176 Z;
        M0,96 C220,62 420,128 640,94 C860,60 1040,122 1200,88 L1200,176 L0,176 Z"/>
    </path>
    <path fill="url(#wMid)" fill-opacity="0.62">
      <animate attributeName="d" dur="5.8s" repeatCount="indefinite" values="
        M0,114 C240,144 450,82 680,116 C900,146 1060,92 1200,118 L1200,176 L0,176 Z;
        M0,122 C230,86 460,144 690,108 C920,76 1070,138 1200,110 L1200,176 L0,176 Z;
        M0,114 C240,144 450,82 680,116 C900,146 1060,92 1200,118 L1200,176 L0,176 Z"/>
    </path>
    <path fill="url(#wFront)" fill-opacity="0.54">
      <animate attributeName="d" dur="4.6s" repeatCount="indefinite" values="
        M0,136 C260,112 520,162 780,130 C980,108 1100,152 1200,132 L1200,176 L0,176 Z;
        M0,142 C250,162 500,112 760,142 C960,162 1100,118 1200,140 L1200,176 L0,176 Z;
        M0,136 C260,112 520,162 780,130 C980,108 1100,152 1200,132 L1200,176 L0,176 Z"/>
    </path>
  </g>
  <rect x="1" y="1" width="1198" height="174" rx="22" fill="none" stroke="#1E293B" stroke-width="1.5"/>
</svg>
"""
    path = os.path.join(ASSETS, "wave.svg")
    with open(path, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"[SAVED] {path}")


def main():
    snap = load_snapshot()
    build_hero_bar(snap)
    build_orbit()
    build_skills_langs(snap)
    build_repo_skyline(snap)
    build_wave()
    print("[SVGS] Complete.")


if __name__ == "__main__":
    main()
