---
name: storybook-2d-characters
description: Standards for creating high-detail, volume-shaded 2D storybook sprites using 2.5D_scripts/tools/char_art.py (or polished external illustrations) with strict back-to-front anatomical layering.
---

# Illustrated 2D Storybook Character Standards

Character sprites carry **~60% of the visual impression** in 2.5D cut-out shorts. Never ship flat unshaded geometric circles/triangles!

## 1. Use `2.5D_scripts/tools/char_art.py` (`StoryPen`)
Import the shared engine in `make_chars.py`:
```python
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
from char_art import StoryPen, draw_illustrated_face, draw_pleated_robe, draw_halo, draw_sparkle, polish_external_sprite
```
Key visual upgrades over flat PIL drawing:
- **`shaded_poly` / `shaded_circle` / `shaded_ellipse`:** Automatically paints cool-tinted directional cel-shading on the shadow side + crisp warm rim highlight along the lit edge inside the shape's alpha mask.
- **`draw_illustrated_face`:** Tapered oval jaw/chin, ears, shaded neck under chin, rosy cheek glow, delicate nose shadow, detailed eyes (sclera + colored iris + pupil + twin white catchlights + emotion-driven brows), bangs above eyebrows, and glossy hair highlight arc.
- **`draw_pleated_robe`:** Draped silhouette with painted shadow/highlight fabric pleats rather than flat color trapezoids.
- **`add_paper_grain`:** Automatic subtle watercolor/gouache paper tooth on save so sprites harmonize with painterly 3D sets.

## 2. Strict Back-to-Front Anatomical Layering (ZERO Overlap Bugs)
Always draw in strict painter's-algorithm order from farthest to closest:
1. Back divine halo / aura glow (`draw_halo`)
2. Back capes, flowing ribbons, tails, long back hair, **hair buns, and rear hairpins** — ALWAYS BEFORE the head/face!
3. Lower robe / skirt / legs / feet (`draw_pleated_robe`)
4. Torso, obi/sash, collar lapels, back arm
5. Head & face (`draw_illustrated_face`) — front bangs sit strictly above the eyebrows, NEVER across cheeks
6. Headwear / crown / hat resting cleanly on top of the forehead/hairline
7. Front arm, hands, and held props (scrolls, fans, rice bundles, lanterns, clubs)

## 3. Supporting External AI or Hand-Drawn PNG Characters
When an episode uses custom AI-illustrated or hand-drawn transparent PNG sprites, pass each through `polish_external_sprite(src, dst)` so feet align consistently at `y = 90%` (`z0 = -0.10 * h`) with our Blender `Actor` ground contact shadows.

## 4. Visual Continuity
Keep exact skin tones, hair palette, signature garment colors, and cultural motifs consistent across every pose/emotion sprite of the same character throughout all 4 acts.
