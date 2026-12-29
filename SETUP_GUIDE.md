# Skyhide Profile — Launch & Customization Guide

Everything for your redesigned **Skyhide** GitHub profile is built locally inside this folder (`skyhide-profile`). Because GitHub restricts account renames and repo pushes to authenticated owners, follow these quick steps to take it live in ~5 minutes.

---

## 1. Rebrand Your Profile Name to **Skyhide**

1. Go to **GitHub → Settings → Public profile** (`https://github.com/settings/profile`).
2. Change **Name** from `ANUJ TRIPATHI` to **`Skyhide`**.
3. Upload **`assets/avatar-skyhide.png`** (512×512 Blender 3D obsidian emblem) as your profile picture.
4. Suggested **Bio**:
   > `Building 3D circuit tools, defence AI, audio apps & realtime web systems. Previously @kingsareliveee.`
5. Pin your top 6 repos in **Overview → Customize your pins**:
   `Echo`, `tricard`, `musicckk`, `everything-ai`, `kuber-vault`, `elex-vault`.

> **Optional — Rename the URL username too (`kingsareliveee` → `Skyhide`):**
> Only do this if you want `github.com/Skyhide`. Renaming updates repo links, so if you rename later:
> 1. Do it at **Settings → Account → Change username**.
> 2. Name this profile repo **`Skyhide/Skyhide`**.
> 3. Find-and-replace `kingsareliveee` → `Skyhide` in `README.md`, `scripts/update_stats.py`, and re-run `scripts/compose_cards_and_gif.py` (for the hero eyebrow pill).

---

## 2. Create & Push the Profile Repository

1. Create a **new public repo** named **`kingsareliveee`** (exactly matching your GitHub username) with no template README/gitignore.
2. From inside `C:\Users\anuj\.gemini\antigravity\scratch\skyhide-profile`, run:
   ```powershell
   git init -b main
   git add .
   git commit -m "feat: launch Skyhide 3D GitHub profile"
   git remote add origin https://github.com/kingsareliveee/kingsareliveee.git
   git push -u origin main
   ```

---

## 3. Enable Live Daily 3D Actions

1. On GitHub, open **Settings → Actions → General → Workflow permissions** and select **Read and write permissions**.
2. Open the **Actions** tab and click **Run workflow** once on each of the 3 workflows:
   - **`GitHub-Profile-3D-Contrib`** — generates `profile-3d-contrib/profile-night-rainbow.svg` (your live 365-day isometric contribution skyline).
   - **`Update Contribution Snake`** — publishes `github-contribution-grid-snake-dark.svg` to the `output` branch.
   - **`Update Skyhide Language Telemetry`** — refreshes `data/repos_snapshot.json`, `assets/skills-langs.svg`, `assets/hero-bar.svg`, and `profile-3d-contrib/skyhide-repo-skyline.svg`.
3. Once the first runs turn green, uncomment the two live image tags inside `README.md` under **Activity & 3D Skyline**.

---

## 4. Optional Repo Hygiene (Makes Visitors See Only Your Best Work)

During the scan of your 17 public repos, a few empty/duplicate repos were spotted:
- **Empty (0 KB):** `kuber`, `kuber-`, `waveflo` → safe to delete or make private.
- **Earlier versions / duplicates:** `musicck`, `waveflow`, `kuber-vault-main`, `meetwithtripathi` → consider archiving or adding a short note pointing to `musicckk`, `kuber-vault`, and `meetwithtripathi-clean`.
- **Missing descriptions & topics:** Adding a 1-line description + 3 topics (`typescript`, `threejs`, `supabase`, etc.) on your pinned repos boosts GitHub search discovery and makes your pinned grid match the polish of this README.

---

## 5. Regenerating Any 3D Asset Locally

```powershell
# Re-render all Blender 3D scenes (or only specific ones with -- --only hero,tricard)
blender --background --python scripts/render_3d_assets.py

# Re-composite cards, hero typography, avatar & ecosystem GIF
python scripts/compose_cards_and_gif.py

# Rebuild animated SVGs & isometric skyline from data/repos_snapshot.json
python scripts/generate_svgs.py
```
