---
name: cinematic-lighting-9x16
description: Cinematic lighting, 9:16 vertical framing, depth-of-field, atmospheric parallax, and HD-2D color grading standards for Blender EEVEE 2.5D folklore scenes.
---

# Cinematic Lighting & 9:16 Vertical Framing (HD-2D Style)

Distilled from top cinematography, lighting, and HD-2D principles tailored specifically for 1080×1920 vertical 2.5D cut-out animation in Blender 5.x EEVEE.

## 1. The 3-Layer Depth Rule (Eliminate "Flat Box" Look)
Every shot MUST separate three depth planes along Y:
- **Foreground (FG, between camera and actor):** Out-of-focus framing elements — tree branches, lantern edge, wooden screen frame, hanging shimenawa rope, mist wisps, or drifting embers/petals (`Y ~ -1.8` to `-0.8`). Gives instant parallax during camera pushes/pans!
- **Midground (MG, `Y ~ 0.0`–`1.2`):** Hero 2D `Actor` sprite planes with grounded contact shadow (`z0 = -0.10 * h`), crisp silhouette separation, and zero foreground beam occlusion.
- **Background (BG, `Y ~ 3.0`–`18.0`):** Layered architectural silhouettes, warm glowing practicals (lanterns, candles, moon, shrine gates), volumetric light shafts placed **behind** actors (`Y ~ 2.4`–`3.2`, alpha `<= 0.22`), and atmospheric depth haze.

## 2. Motivated 3-Point + Practical Lighting
Never light a set with one flat overhead sun or high uniform ambient world light:
- **Low World Ambient:** Keep world background dark/moody (`strength ~ 0.12–0.35`, or tinted CC0 HDRI via `polyhaven_assets.load_hdri(..., strength=0.35–0.55)`) so practical lights carve real pools of light and shadow.
- **Key Light (Warm or Moonlit):** Directional `AREA` or `SPOT` light (`30°–50°` off camera axis) with warm tungsten/candle (`2800K–3800K`) or cool silver moonlight (`6500K–8000K`).
- **Color-Contrasting Fill / Bounce:** Opposite side, 3–4× dimmer, complementary hue (warm key -> cool indigo/teal fill; moonlit key -> warm amber candle fill).
- **Rim / Back Light:** Dedicated `SPOT` or `AREA` behind the set/props to pop beveled wood edges, roofs, and shrine frames from the background.
- **Practical Lights:** Every visible lantern, candle, hearth, or sacred halo MUST carry a real `POINT` light with warm color and modest radius (`0.25–0.5m`) to cast organic falloff onto nearby PBR wood/stone.

## 3. Subtle Depth of Field & Vertical 9:16 Safe Zones
- Enable subtle EEVEE Depth of Field on `Cam`: `cam.data.dof.use_dof = True`, `focus_distance = abs(cam_y - actor_y)`, `aperture_fstop = 4.0`–`5.6` (keeps hero 2D character tack-sharp while gently softening foreground framing leaves and distant backgrounds for true Octopath/HD-2D miniature diorama magic!).
- **Vertical 9:16 Safe Composition:**
  - Keep faces and key storytelling action in the **middle 22%–68%** vertical band.
  - Top 15% = breathing room / environment sky / architecture (avoids platform status bar).
  - Bottom 24% = reserved for animated ASS captions & TikTok/Shorts UI overlay.

## 4. Color Management & Compositing
- Use `AgX` view transform with `AgX - Medium High Contrast` (or `Punchy` for mystical night scenes) and subtle bloom/glare in the compositor (`CompositorNodeGlare`, `glare_type='FOG_GLOW'`, `threshold=1.2`, `mix=-0.65`) so halos, lanterns, and moons glow cinematically without washing out 2D sprites.
