"""Render one mid-frame preview still per shot (fast 40-50% size) and build a contact sheet.
Usage:
  blender -b tuer_shen.blend --python stills.py
  SHOTS=s01,s05,s12,s19,s27 blender -b tuer_shen.blend --python stills.py
"""
import bpy, os

sc = bpy.context.scene
sc.render.resolution_percentage = int(os.environ.get('PCT', '45'))
sc.eevee.taa_render_samples = 4
out = bpy.path.abspath('//renders/stills/')
os.makedirs(out, exist_ok=True)

ms = sorted(sc.timeline_markers, key=lambda m: m.frame)
ends = [m.frame for m in ms[1:]] + [sc.frame_end + 1]
only = [x.strip() for x in os.environ.get('SHOTS', '').split(',') if x.strip()]

for m, e in zip(ms, ends):
    if only and m.name not in only:
        continue
    f = int(os.environ.get('AT_' + m.name, (m.frame + e) // 2))
    sc.frame_set(f)
    sc.camera = m.camera
    sc.render.filepath = os.path.join(out, f'{m.name}_{f:04d}.png')
    bpy.ops.render.render(write_still=True)
    print(f'STILL OK {m.name} @ frame {f}')
