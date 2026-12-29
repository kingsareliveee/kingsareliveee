# Skyhide GitHub Profile Design

**Owner:** Anuj Tripathi (`kingsareliveee` → branded as **Skyhide**)
**Reference:** [oakawol](https://github.com/oakawol/) + 2025–2026 isometric/animated SVG GitHub profiles
**Workspace:** `C:\Users\anuj\.gemini\antigravity\scratch\skyhide-profile`

## Intent & Goals
Transform `kingsareliveee`'s empty GitHub profile into **Skyhide** — a cohesive dark-mode developer showcase featuring genuine **3D rendered visuals** tailored to every flagship repository, exact code language analytics, animated SVG diagrams, and automated GitHub Actions updates.

## Non-Goals & Constraints
- **Platform limit:** Cannot rename the GitHub account or push without GitHub auth; `kingsareliveee` remains the URL handle until the owner renames it in GitHub settings (display name set to `Skyhide`).
- **Public repos only:** Showcases the 9 distinct non-empty public project tracks (skips 0 KB repos `kuber`, `kuber-`, `waveflo` and older duplicate variants like `musicck`, `waveflow`, `kuber-vault-main`, `meetwithtripathi`).
- **GitHub Markdown sanitization:** No JavaScript or raw WebGL in `README.md`; relies on pre-rendered Blender 3D visuals, animated GIFs, SMIL/CSS SVGs, and GitHub Actions.

## Approaches Considered
1. **Pure SVG/CSS only (like `oakawol`):** Crisp and tiny, fast to regenerate, but limited flat vector depth compared to true 3D lighting and materials.
2. **External WebGL Portfolio only:** Interactive Three.js site, but GitHub visitors landing on the profile see nothing 3D inline.
3. **Hybrid Blender 3D + Animated SVGs + Live Actions *(Picked)*:** Real **Blender 4.3.2** studio renders for the **Skyhide** emblem, hero monolith, and **9 unique 3D repo dioramas** (paired with razor-sharp Pillow card overlays), combined with animated SMIL SVGs (HUD ticker, orbital stack sphere, real-byte language bars, wave footer), an animated hub-and-spoke ecosystem GIF, `streak-stats`, and daily GitHub Actions (`github-profile-3d-contrib`, `Platane/snk`, `update_stats.py`).

## Visual System ("Skyhide Obsidian")
- **Canvas:** `#0d1117` (GitHub Dark seamless) / `#08090D` (matching `tricard`)
- **Primary accents:** Violet `#B78AFF` / `#7C3AED`, Electric Cyan `#22D3EE` / `#06B6D4`, Sky Indigo `#6366F1`
- **Secondary highlights:** Amber `#F59E0B` (Java), Emerald `#10B981` (Kuber Vault finance), Rose `#F472B6` (Musick accent)
- **Typography:** Clean geometric sans (`Segoe UI` / `Bahnschrift` / `Inter`) + monospace (`Consolas` / `Cascadia Mono`) for telemetry labels and chips.

## Flagship Repositories Mapped to 3D Models
| Repo | Category | Primary Stack | 3D Diorama Motif |
|---|---|---|---|
| `Echo` | Defence AI / ANC | Python, JS, Docker | Tactical acoustic shield + glowing sine wave rings + compute die |
| `tricard` | 2D/3D Circuit IDE | TypeScript, Three.js | Isometric PCB slab + violet traces + IC chip + wireframe prism |
| `musicckk` | Music Streaming | TypeScript, PLpgSQL, CF | Floating obsidian vinyl disc + glass prism + 3D equalizer bars |
| `everything-ai` | AI Skills Pack | Shell, Python, JS, TS | 3×3×3 glowing glass neural cube + orbiting skill satellites |
| `kuber-vault` | Offline Finance | TypeScript, Capacitor | Armored hexagonal vault cube + glowing dial + metric bars |
| `elex-vault` | Academic Portal | TypeScript, Supabase | Fanned glowing crystal paper slabs + electronics wafer emblem |
| `meetwithtripathi-clean` | WebRTC Video | TypeScript, WebRTC | Twin glass camera lenses linked by a glowing P2P light helix |
| `jmvtc-bill` | GST Billing | TypeScript, PLpgSQL | Precision titanium invoice slab + teal bars + route prism |
| `30-days-of-java` | Java & OOP | Java | 30-block isometric spiral/stepped tower + glowing amber cube |

## Day-1 Zero-Broken-Images Strategy
Every asset referenced in `README.md` exists immediately in the repo. `.github/workflows/profile-3d.yml` and `.github/workflows/update-stats.yml` overwrite initial SVGs on schedule once pushed, and `.github/workflows/snake.yml` generates the contribution snake onto the `output` branch (`SETUP_GUIDE.md` notes the one-line embed toggle after first run).
