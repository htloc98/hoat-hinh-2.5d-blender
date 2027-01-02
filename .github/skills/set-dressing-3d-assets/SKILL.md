---
name: set-dressing-3d-assets
description: Multi-tier 3D environment set-dressing using real CC0 Poly Haven PBR textures/HDRIs/models (tools/polyhaven_assets.py), architectural bevel detail, optional Blender MCP, and Painterly 2.5D ANIME CEL hybrid tuning.
---

# 3D Environment Set-Dressing & PBR / Painterly Hybrid

## 1. Eliminate Flat Boxy Walls With Real CC0 PBR & Multi-Tier Silhouettes
Use `2.5D_scripts/tools/polyhaven_assets.py` (100% free CC0, no API key, works headless in `blender -b`, cached in `2.5D_scripts/_assets_cache/`):
```python
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
import polyhaven_assets as ph

wood_mat  = ph.load_pbr_mat('dark_wood', res='1k', uv_scale=1.2, normal_strength=0.75)
stone_mat = ph.load_pbr_mat('stone_wall', res='1k', uv_scale=1.5, normal_strength=0.80)
tile_mat  = ph.load_pbr_mat('roof_tiles_14', res='1k', uv_scale=1.8)
ph.load_hdri('moonless_golf', res='1k', strength=0.32)
# Or import real 3D CC0 props:
# ph.import_model('wooden_lantern_01', loc=(2.0, 1.5, 0.0), scale=1.0)
```
Every set MUST include architectural relief rather than plain cubes:
- **Structural trim:** Baseboards, ceiling beams, corner posts, window mullions, overhanging roof eaves with rafters, stepped stone foundations.
- **Bevels (`BEVEL` modifier, `width=0.015–0.03`, `segments=2`)** on hero wood posts, altars, shelves, and stone steps so rim lights catch crisp specular edges!
- **Storytelling props:** Minimum 5–8 culturally grounded props per set (incense burners, pottery bowls, moss rocks, woven mats, paper lanterns, hanging talismans, foliage clusters) arranged in asymmetric natural groups (Rule of Odds: 3 or 5).

## 2. Optional Painterly 2.5D (`ANIME CEL`) Hybrid Lookdev
`kanaworks.painterly_25d` is installed in Blender 5.3.1. When applying it to a 2.5D episode:
- **Tag 2D & special objects BEFORE calling apply:** Set `obj['p25d_skip'] = True` on all `Actor` sprite planes, contact shadows, `sky_*`, plaques/scrolls, shoji screens, mirrors, volumetric beams, and emissive particles so 2D linework stays razor-sharp.
- **Never use `fit_on_apply=True`** on multi-set scenes (5 sets span ~180m on X, which breaks `fit_to_scene`).
- **Recommended `ANIME` preset values:** `p.style_mode = 'ANIME'`, `p.fit_on_apply = False`, `p.stroke_scale = 8.0`, `p.fog_enable = False`, `p.outline_enable = True`, `p.outline_ref_distance = 5.5`, `p.outline_thickness = 0.020`, `p.kuwahara_enable = True`, `p.kuwahara_size = 2`.
- Avoid `WATERCOLOR` / `OIL` on bright flat modern walls (causes blotchy noise); `ANIME` works cleanly on both traditional wood/stone and modern sets at ~0.8s/frame!

## 3. Optional Live Interactive Modeling via Blender MCP
`.vscode/mcp.json` is preconfigured for `ahujasid/mcp-for-blender` with `DISABLE_TELEMETRY=true`. If live interactive Blender GUI editing is desired later, install `uv` (`brew install uv`) and enable the `blender-mcp` addon in Blender GUI. For automated batch episode builds, prefer headless `polyhaven_assets.py` + `blender -b`.
