"""Per-shot choreography, continuous living background animations, dramatic lighting,
and 28 moving cameras for Doc Cuoc — The One-Legged God (exec'd inside build_scene.py).
Every shot keeps moving through the inter-sentence pause so no frame ever feels frozen.
"""

def hide_all_actors(f):
    for ac in ALL_ACTORS:
        ac.hide(f)

# ==============================================================================
# 1. CONTINUOUS LIVING BACKGROUND ANIMATIONS (entire 97.6s timeline)
# ==============================================================================
# Sway temple & village lanterns smoothly
for piv, phase, amp_deg in SWING_LANTERNS:
    for fr in range(0, END + 1, 24):
        ang = math.radians(amp_deg) * math.sin(fr * 0.065 + phase)
        key(piv, 'rotation_euler', fr, Vector((ang * 0.35, ang, 0)), 'BEZIER')

# Sway coastal coconut palm crowns in the sea breeze
for piv, phase, amp_deg in SWAY_PALMS:
    for fr in range(0, END + 1, 28):
        ang = math.radians(amp_deg) * math.sin(fr * 0.055 + phase)
        key(piv, 'rotation_euler', fr, Vector((ang * 0.4, ang, ang * 0.2)), 'BEZIER')

# Roll all ocean wave crest layers continuously!
for ob, p0, amp_x, amp_z, spd, ph in ROLL_WAVES:
    for fr in range(0, END + 1, 18):
        t = fr / FPS
        dx = amp_x * math.sin(t * spd + ph)
        dz = amp_z * math.cos(t * spd * 1.4 + ph)
        key(ob, 'location', fr, Vector((p0.x + dx, p0.y, p0.z + dz)), 'BEZIER')

# Drift coastal clouds (Set 1 & Set 5)
for i, (ob, p0) in enumerate(CL_CLOUDS + PK_CLOUDS):
    dir_x = 1.0 if i % 2 == 0 else -1.0
    key(ob, 'location', 0, p0, 'LINEAR')
    key(ob, 'location', END, p0 + Vector((dir_x * 4.8, 0, 0.25 * dir_x)), 'LINEAR')

# Rising incense smoke ribbons at Set 1 (s01..s07 & s23..s28)
for sp, p0, idx in CL_SMOKE:
    for fr in range(0, END + 1, 18):
        t = fr / FPS
        z = 0.78 + ((idx * 0.22 + t * 0.34) % 3.1)
        dx = 0.16 * math.sin(t * 1.3 + idx * 0.8)
        key(sp, 'location', fr, Vector((p0.x + dx, p0.y, z)), 'LINEAR')

# Floating golden divine sparkles at Set 1
for sp, p0, spd, ph in CL_SPARKS:
    for fr in range(0, END + 1, 24):
        t = fr / FPS
        dx = 0.55 * math.sin(t * 0.9 * spd + ph)
        dz = ((p0.z + t * 0.32 * spd) % 4.6) + 0.3
        key(sp, 'location', fr, Vector((p0.x + dx, p0.y, dz)), 'LINEAR')

# Storm sea spray & lightning flashes at Set 3 (s10..s11, s19..s20)
for sp, p0, spd, ph in SEA_SPRAY:
    for fr in range(SH['s10'][0], SH['s20'][1] + 2, 16):
        t = fr / FPS
        dx = 0.85 * math.sin(t * 1.6 * spd + ph)
        dz = ((p0.z + t * 0.65 * spd) % 4.0) + 0.25
        key(sp, 'location', fr, Vector((p0.x + dx, p0.y, dz)), 'LINEAR')

for fr in range(SH['s10'][0], SH['s20'][1] + 2, 12):
    flash = 720 if ((fr // 12) % 7 in (2, 5)) else 70
    key(L_sea_bolt.data, 'energy', fr, flash, 'CONSTANT')

# Flickering battle fires & rising embers at Set 4 (s12..s14, s18, s21..s22)
for fl, p0, sc_ in BT_FLAMES:
    for fr in range(SH['s12'][0], SH['s21'][1] + 2, 6):
        k = 0.82 + 0.36 * math.sin(fr * 0.62 + p0.x)
        key(fl, 'scale', fr, Vector((0.78, 0.78, 1.55 * k)), 'BEZIER')
for fr in range(SH['s12'][0], SH['s21'][1] + 2, 6):
    k = 1.0 + 0.25 * math.sin(fr * 0.58)
    key(L_bt_fire.data, 'energy', fr, 310 * k, 'BEZIER')
    key(L_bt_back.data, 'energy', fr, 340 * (2.0 - k), 'BEZIER')

for sp, p0, spd, ph in BT_EMBERS:
    for fr in range(SH['s12'][0], SH['s22'][1] + 2, 18):
        t = fr / FPS
        dx = 0.60 * math.sin(t * 1.2 * spd + ph)
        dz = ((p0.z + t * 0.52 * spd) % 4.6) + 0.2
        key(sp, 'location', fr, Vector((p0.x + dx, p0.y, dz)), 'LINEAR')

# Rising divine golden sparks at Set 5 (s15..s17)
for sp, p0, spd, ph in PK_SPARKS:
    for fr in range(SH['s15'][0], SH['s17'][1] + 2, 14):
        t = fr / FPS
        dx = 0.65 * math.sin(t * 1.4 * spd + ph)
        dz = ((p0.z + t * 0.85 * spd) % 5.0) + 0.4
        key(sp, 'location', fr, Vector((p0.x + dx, p0.y, dz)), 'LINEAR')

# ==============================================================================
# 2. BACKDROP & DIVINE BEAM VISIBILITY SWAPS
# ==============================================================================
# Set 1: Dusk in Part I (s01..s07), Golden Sunrise in Part IV (s23..s28)
key(sky_cl_dusk, 'hide_render', 0, False)
key(sky_cl_dawn, 'hide_render', 0, True)
key(sky_cl_dusk, 'hide_render', SH['s23'][0], True)
key(sky_cl_dawn, 'hide_render', SH['s23'][0], False)

# Set 1 sunbeam: visible on s05 (God reveal), s27 & s28 (Divinity & Whole Heart)
key(cl_beam, 'hide_render', 0, True)
for sname in ('s05', 's27', 's28'):
    a, b = SH[sname]
    key(cl_beam, 'hide_render', a, False)
    key(cl_beam, 'hide_render', b, True)

# Set 4: Fiery sky in battle (s12..s21), Peaceful sunrise sky in s22!
key(sky_bt_peace, 'hide_render', 0, True)
key(sky_bt_peace, 'hide_render', SH['s22'][0], False)
# Hide battle flames in peaceful s22
for fl, _, _ in BT_FLAMES:
    key(fl, 'hide_render', 0, False)
    key(fl, 'hide_render', SH['s22'][0], True)

# Set 5: Splitting beam erupts dramatically on s17!
key(pk_beam, 'hide_render', 0, True)
key(pk_beam, 'hide_render', SH['s16'][0], False)
key(pk_beam, 'scale', SH['s16'][0], Vector((0.35, 0.35, 1.0)), 'BEZIER')
key(pk_beam, 'scale', SH['s17'][0], Vector((1.25, 1.25, 1.0)), 'BEZIER')
key(pk_beam, 'scale', SH['s17'][1] - 1, Vector((1.55, 1.55, 1.0)), 'BEZIER')
key(L_pk_gold.data, 'energy', SH['s15'][0], 180, 'BEZIER')
key(L_pk_gold.data, 'energy', SH['s16'][0], 420, 'BEZIER')
key(L_pk_gold.data, 'energy', SH['s17'][0], 980, 'BEZIER')

# ==============================================================================
# 3. CAMERA HELPER (every shot gets its own smoothly moving camera on a marker)
# ==============================================================================
def cam_shot(name, p0, t0, p1, t1, lens0=38, lens1=None, roll0=0.0, roll1=0.0):
    a, b = SH[name]
    lens1 = lens0 if lens1 is None else lens1
    cd = bpy.data.cameras.new('C_' + name)
    cd.lens = lens0
    cd.clip_start = 0.1
    cd.clip_end = 120.0
    co = bpy.data.objects.new('C_' + name, cd)
    link(co, True)
    tgt = empty('T_' + name, t0)
    tr = co.constraints.new('TRACK_TO')
    tr.target = tgt
    tr.track_axis = 'TRACK_NEGATIVE_Z'
    tr.up_axis = 'UP_Y'

    LINEAR_IDS.add(co.name)
    LINEAR_IDS.add(tgt.name)
    LINEAR_IDS.add(cd.name)

    key(co, 'location', a, Vector(p0), 'BEZIER')
    key(co, 'location', b - 1, Vector(p1), 'BEZIER')
    key(tgt, 'location', a, Vector(t0), 'BEZIER')
    key(tgt, 'location', b - 1, Vector(t1), 'BEZIER')
    if lens1 != lens0:
        key(cd, 'lens', a, lens0, 'BEZIER')
        key(cd, 'lens', b - 1, lens1, 'BEZIER')

    m = sc.timeline_markers.new(name, frame=a)
    m.camera = co
    return co, tgt

# ==============================================================================
# 4. PER-SHOT CHOREOGRAPHY & MOVING CAMERAS (28 shots)
# ==============================================================================

# --- PART I: THE HALF-BODIED GIANT (Set 1 — Sacred Cliff Dusk) ---
# s01: In Vietnamese folklore, there is a striking deity.
a, b = SH['s01']
hide_all_actors(a)
A_MAIN.place(a, (TX, 3.4, 0.0), 'doccuoc_deity', scale=1.22)
A_MAIN.breathe(a, b, (TX, 3.4, 0.0), scale=1.22, bob=0.045, sway_deg=1.5)
cam_shot('s01', (TX - 1.1, -2.5, 1.05), (TX, 3.6, 1.85), (TX + 0.7, -1.6, 1.95), (TX, 3.6, 1.65), 34, 38)

# s02: He doesn't look majestic or complete.
a, b = SH['s02']
hide_all_actors(a)
A_MAIN.place(a, (TX + 0.1, 3.6, 0.0), 'doccuoc_half_detail', scale=1.26)
A_MAIN.breathe(a, b, (TX + 0.1, 3.6, 0.0), scale=1.26, bob=0.035, sway_deg=1.8)
key(L_cl_key.data, 'energy', a, 210, 'BEZIER')
cam_shot('s02', (TX + 1.4, -0.8, 1.65), (TX + 0.1, 3.6, 1.65), (TX + 0.5, 0.4, 1.75), (TX + 0.1, 3.6, 1.62), 42, 48)

# s03: He is a giant with only half a body.
a, b = SH['s03']
hide_all_actors(a)
A_MAIN.place(a, (TX, 3.8, 0.0), 'doccuoc_deity', scale=1.38)
A_MAIN.breathe(a, b, (TX, 3.8, 0.0), scale=1.38, bob=0.04, sway_deg=1.4)
key(L_cl_key.data, 'energy', a, 270, 'BEZIER')
cam_shot('s03', (TX - 2.2, -2.6, 0.85), (TX, 3.8, 1.65), (TX + 1.6, -2.1, 1.45), (TX, 3.8, 1.75), 32, 34)

# s04: One leg, one arm, and half a face. (Vertical upward reveal from single foot to half-face!)
a, b = SH['s04']
hide_all_actors(a)
A_MAIN.place(a, (TX, 3.5, 0.0), 'doccuoc_half_detail', scale=1.32)
A_MAIN.breathe(a, b, (TX, 3.5, 0.0), scale=1.32, bob=0.03, sway_deg=1.2)
cam_shot('s04', (TX - 0.3, 0.1, 0.65), (TX + 0.1, 3.5, 0.72), (TX + 0.35, 0.2, 2.38), (TX + 0.1, 3.5, 2.22), 50, 54)

# s05: Meet Doc Cuoc, the One-Legged God. (Heroic reveal with golden sunbeam!)
a, b = SH['s05']
hide_all_actors(a)
A_MAIN.place(a, (TX, 3.6, 0.0), 'doccuoc_deity', scale=1.30)
A_MAIN.breathe(a, b, (TX, 3.6, 0.0), scale=1.30, bob=0.05, sway_deg=1.6)
key(L_cl_gold.data, 'energy', a, 380, 'BEZIER')
cam_shot('s05', (TX, -0.8, 1.20), (TX, 3.6, 1.55), (TX + 0.45, -2.8, 1.85), (TX, 3.6, 1.68), 40, 34)

# s06: He is worshipped along the coast of Sam Son. (Temple plaque + gilded statue + praying locals)
a, b = SH['s06']
hide_all_actors(a)
A_MAIN.place(a, (TX, 7.6, 0.42), 'doccuoc_temple_statue', scale=1.18)
A_MAIN.breathe(a, b, (TX, 7.6, 0.42), scale=1.18, bob=0.02, sway_deg=0.6)
A_SEC.place(a, (TX - 1.35, 4.2, 0.0), 'villagers_pray', scale=0.92)
A_SEC.breathe(a, b, (TX - 1.35, 4.2, 0.0), scale=0.92, bob=0.03, sway_deg=1.5)
A_EXT1.place(a, (TX + 1.40, 4.3, 0.0), 'villagers_pray', scale=0.88)
A_EXT1.breathe(a, b, (TX + 1.40, 4.3, 0.0), scale=0.88, bob=0.03, sway_deg=1.5)
key(L_cl_gold.data, 'energy', a, 200, 'BEZIER')
cam_shot('s06', (TX - 1.6, -1.8, 1.75), (TX, 6.8, 2.05), (TX + 1.3, -1.1, 2.05), (TX, 6.8, 2.15), 32, 35)

# s07: And his missing half tells a brutal story. (Moody crimson-shadow push-in before flashback)
a, b = SH['s07']
hide_all_actors(a)
A_MAIN.place(a, (TX, 3.5, 0.0), 'doccuoc_deity', scale=1.28)
A_MAIN.breathe(a, b, (TX, 3.5, 0.0), scale=1.28, bob=0.035, sway_deg=1.5)
key(L_cl_key.data, 'energy', a, 170, 'BEZIER')
key(L_cl_gold.data, 'energy', a, 280, 'BEZIER')
cam_shot('s07', (TX - 0.8, -1.5, 1.55), (TX, 3.5, 1.60), (TX - 0.15, 0.65, 1.85), (TX - 0.05, 3.5, 1.75), 38, 52)

# --- PART II: AN IMPOSSIBLE CHOICE (Set 2 Village -> Set 3 Sea -> Set 4 Burning Shore) ---
# s08: Long ago, a giant lived among coastal villagers. (Set 2 — warm sunlit Sam Son village)
a, b = SH['s08']
hide_all_actors(a)
A_MAIN.place(a, (VX, 4.8, 0.0), 'giant_friendly', scale=1.32)
A_MAIN.breathe(a, b, (VX, 4.8, 0.0), scale=1.32, bob=0.05, sway_deg=2.0)
A_SEC.place(a, (VX - 1.32, 3.6, 0.0), 'villagers_happy', scale=0.84)
A_SEC.breathe(a, b, (VX - 1.32, 3.6, 0.0), scale=0.84, bob=0.04, sway_deg=2.2)
A_EXT1.place(a, (VX + 1.32, 3.8, 0.0), 'villagers_happy', scale=0.82)
A_EXT1.breathe(a, b, (VX + 1.32, 3.8, 0.0), scale=0.82, bob=0.04, sway_deg=2.2)
cam_shot('s08', (VX - 1.5, -3.0, 1.55), (VX, 4.5, 1.60), (VX + 1.1, -2.2, 1.80), (VX, 4.5, 1.65), 30, 34)

# s09: He was their fiercest protector and friend. (Set 2 — heroic proud guardian)
a, b = SH['s09']
hide_all_actors(a)
A_MAIN.place(a, (VX, 4.2, 0.0), 'giant_protector', scale=1.38)
A_MAIN.breathe(a, b, (VX, 4.2, 0.0), scale=1.38, bob=0.045, sway_deg=1.6)
A_SEC.place(a, (VX - 1.65, 5.4, 0.0), 'villagers_happy', scale=0.82)
A_SEC.breathe(a, b, (VX - 1.65, 5.4, 0.0), scale=0.82, bob=0.03, sway_deg=1.8)
cam_shot('s09', (VX + 1.2, -1.4, 1.05), (VX, 4.2, 1.75), (VX - 0.6, -0.3, 1.55), (VX, 4.2, 1.78), 36, 42)

# s10: Then, disaster struck from two sides at once. (Set 3 — Stormy Sea + dual threats!)
a, b = SH['s10']
hide_all_actors(a)
A_SEC.place(a, (SX - 1.55, 6.2, 0.35), 'sea_monster_roar', scale=1.32, shadow=False)
A_SEC.breathe(a, b, (SX - 1.55, 6.2, 0.35), scale=1.32, bob=0.14, sway_deg=3.5, period=18, drift=(0.35, -0.4, 0.0))
A_EXT1.place(a, (SX + 1.75, 6.6, 0.30), 'invaders_attack', scale=1.12, shadow=False)
A_EXT1.breathe(a, b, (SX + 1.75, 6.6, 0.30), scale=1.12, bob=0.08, sway_deg=2.8, period=18, drift=(-0.3, -0.4, 0.0))
cam_shot('s10', (SX, -3.2, 1.90), (SX, 6.4, 1.75), (SX + 0.55, -1.2, 1.55), (SX, 6.4, 1.85), 30, 38)

# s11: Fierce sea monsters terrorized fishermen at sea. (Set 3 — monster looming over panicking boat!)
a, b = SH['s11']
hide_all_actors(a)
A_SEC.place(a, (SX - 0.65, 6.5, 0.50), 'sea_monster_roar', scale=1.55, shadow=False)
A_SEC.breathe(a, b, (SX - 0.65, 6.5, 0.50), scale=1.55, bob=0.16, sway_deg=4.2, period=16, drift=(0.4, -0.45, 0.0))
A_EXT1.place(a, (SX + 0.95, 3.3, 0.12), 'fishermen_panic', scale=0.95, shadow=False)
A_EXT1.breathe(a, b, (SX + 0.95, 3.3, 0.12), scale=0.95, bob=0.18, sway_deg=6.0, period=14, drift=(-0.2, 0.15, 0.0))
cam_shot('s11', (SX + 1.6, -2.1, 1.35), (SX + 0.1, 4.8, 1.65), (SX - 1.1, -1.2, 1.95), (SX - 0.1, 5.2, 1.85), 34, 38)

# s12: Meanwhile, ruthless invaders attacked the village on land. (Set 4 — burning village & raiders)
a, b = SH['s12']
hide_all_actors(a)
A_SEC.place(a, (BX - 0.3, 4.8, 0.0), 'invaders_attack', scale=1.22)
A_SEC.breathe(a, b, (BX - 0.3, 4.8, 0.0), scale=1.22, bob=0.07, sway_deg=3.0, period=16, drift=(0.35, -0.65, 0.0))
A_EXT1.place(a, (BX + 1.85, 6.4, 0.0), 'invaders_attack', scale=1.02)
A_EXT1.breathe(a, b, (BX + 1.85, 6.4, 0.0), scale=1.02, bob=0.06, sway_deg=2.8, period=16, drift=(-0.25, -0.5, 0.0))
cam_shot('s12', (BX - 1.8, -1.8, 1.15), (BX + 0.1, 5.2, 1.35), (BX + 1.2, -0.6, 1.55), (BX, 4.8, 1.30), 34, 40)

# s13: The giant was strong, but he was only one. (Set 4 — torn giant alone on fiery ridge)
a, b = SH['s13']
hide_all_actors(a)
A_MAIN.place(a, (BX, 4.0, 0.0), 'giant_dilemma', scale=1.34)
A_MAIN.breathe(a, b, (BX, 4.0, 0.0), scale=1.34, bob=0.045, sway_deg=2.4, period=20)
cam_shot('s13', (BX + 1.4, -1.8, 1.45), (BX, 4.0, 1.65), (BX - 0.9, -0.7, 1.80), (BX, 4.0, 1.72), 36, 44)

# s14: He couldn't be in two places at once. (Set 4 — sea monster left, invaders right, giant torn in middle!)
a, b = SH['s14']
hide_all_actors(a)
A_MAIN.place(a, (BX, 3.8, 0.0), 'giant_dilemma', scale=1.28)
A_MAIN.breathe(a, b, (BX, 3.8, 0.0), scale=1.28, bob=0.05, sway_deg=3.5, period=16)
A_SEC.place(a, (BX - 2.25, 6.8, 0.35), 'sea_monster_roar', scale=1.08, shadow=False)
A_SEC.breathe(a, b, (BX - 2.25, 6.8, 0.35), scale=1.08, bob=0.12, sway_deg=3.2, period=16)
A_EXT1.place(a, (BX + 2.15, 6.2, 0.0), 'invaders_attack', scale=1.02)
A_EXT1.breathe(a, b, (BX + 2.15, 6.2, 0.0), scale=1.02, bob=0.06, sway_deg=2.5, period=16)
cam_shot('s14', (BX, -3.4, 1.70), (BX, 4.8, 1.65), (BX, -1.2, 1.90), (BX, 4.2, 1.72), 28, 36)

# --- PART III: THE ULTIMATE SACRIFICE (Set 5 Splitting Peak -> Set 4 Land -> Set 3 Sea -> Set 4 Dual Victory) ---
# s15: Refusing to abandon anyone, he made a choice. (Set 5 — windswept cliff resolve)
a, b = SH['s15']
hide_all_actors(a)
A_MAIN.place(a, (PX, 4.0, 0.52), 'giant_protector', scale=1.34)
A_MAIN.breathe(a, b, (PX, 4.0, 0.52), scale=1.34, bob=0.04, sway_deg=1.6)
cam_shot('s15', (PX - 2.0, -2.0, 1.35), (PX, 4.0, 2.05), (PX + 1.4, -1.2, 1.95), (PX, 4.0, 2.15), 34, 40)

# s16: He grabbed a massive axe and swung it. (Set 5 — giant raises glowing axe skyward!)
a, b = SH['s16']
hide_all_actors(a)
A_MAIN.place(a, (PX, 4.0, 0.52), 'giant_axe_raise', scale=1.38)
A_MAIN.breathe(a, b, (PX, 4.0, 0.52), scale=1.38, bob=0.06, sway_deg=2.5, period=16, drift=(0.0, -0.15, 0.05))
cam_shot('s16', (PX + 1.0, -1.8, 1.15), (PX, 4.0, 2.00), (PX - 0.5, -0.5, 2.35), (PX, 4.0, 2.35), 36, 44)

# s17: He literally split his own body in half. (Set 5 — LEGENDARY CLIMAX!)
a, b = SH['s17']
hide_all_actors(a)
A_MAIN.place(a, (PX, 4.0, 0.52), 'giant_split_climax', scale=1.42)
A_MAIN.breathe(a, b, (PX, 4.0, 0.52), scale=1.42, bob=0.08, sway_deg=3.2, period=12)
cam_shot('s17', (PX, -0.4, 2.10), (PX, 4.0, 2.15), (PX + 0.35, -3.2, 1.85), (PX, 4.0, 2.10), 46, 32)

# s18: One half stayed ashore to crush the invaders. (Set 4 — right-half Doc Cuoc axe smash!)
a, b = SH['s18']
hide_all_actors(a)
A_MAIN.place(a, (BX - 0.68, 3.8, 0.0), 'doccuoc_land_smash', scale=1.26)
A_MAIN.breathe(a, b, (BX - 0.68, 3.8, 0.0), scale=1.26, bob=0.08, sway_deg=3.5, period=14, drift=(0.25, -0.20, 0.0))
A_SEC.place(a, (BX + 0.85, 4.6, 0.0), 'invaders_crushed', scale=1.12)
A_SEC.breathe(a, b, (BX + 0.85, 4.6, 0.0), scale=1.12, bob=0.14, sway_deg=5.5, period=12, drift=(0.45, 0.45, 0.12))
cam_shot('s18', (BX - 1.2, -2.8, 1.20), (BX + 0.1, 4.2, 1.55), (BX + 0.9, -2.0, 1.75), (BX + 0.1, 4.2, 1.55), 30, 35)

# s19: The other leaped into the ocean waves. (Set 3 — left-half Doc Cuoc heroic ocean leap!)
a, b = SH['s19']
hide_all_actors(a)
key(L_sea_gold.data, 'energy', a, 280, 'BEZIER')
A_MAIN.place(a, (SX + 0.8, 4.2, 1.15), 'doccuoc_sea_leap', scale=1.36, shadow=False)
A_MAIN.breathe(a, b, (SX + 0.8, 4.2, 1.15), scale=1.36, bob=0.12, sway_deg=4.5, period=14, drift=(-1.45, -0.35, -0.55))
cam_shot('s19', (SX + 1.8, -2.0, 2.25), (SX + 0.2, 4.2, 2.15), (SX - 1.4, -1.6, 1.35), (SX - 0.3, 4.0, 1.65), 34, 38)

# s20: There, he fought the sea monsters relentlessly. (Set 3 — epic sea slash vs Thuồng Luồng!)
a, b = SH['s20']
hide_all_actors(a)
key(L_sea_gold.data, 'energy', a, 380, 'BEZIER')
A_MAIN.place(a, (SX + 1.05, 4.0, 0.35), 'doccuoc_sea_battle', scale=1.34, shadow=False)
A_MAIN.breathe(a, b, (SX + 1.05, 4.0, 0.35), scale=1.34, bob=0.14, sway_deg=4.5, period=14, drift=(-0.45, -0.15, 0.08))
A_SEC.place(a, (SX - 1.15, 5.4, 0.45), 'sea_monster_struck', scale=1.42, shadow=False)
A_SEC.breathe(a, b, (SX - 1.15, 5.4, 0.45), scale=1.42, bob=0.18, sway_deg=5.5, period=12, drift=(-0.45, 0.35, 0.0))
cam_shot('s20', (SX - 1.6, -2.2, 1.40), (SX, 4.6, 1.75), (SX + 1.3, -1.3, 1.95), (SX - 0.1, 4.6, 1.80), 33, 39)

# s21: Both halves battled until peace was restored. (Set 4 — BOTH halves fighting side-by-side!)
a, b = SH['s21']
hide_all_actors(a)
A_MAIN.place(a, (BX + 0.72, 4.1, 0.0), 'doccuoc_land_smash', scale=1.18)
A_MAIN.breathe(a, b, (BX + 0.72, 4.1, 0.0), scale=1.18, bob=0.07, sway_deg=3.0, period=14)
A_SEC.place(a, (BX - 0.76, 4.4, 0.20), 'doccuoc_sea_battle', scale=1.18, shadow=False)
A_SEC.breathe(a, b, (BX - 0.76, 4.4, 0.20), scale=1.18, bob=0.10, sway_deg=3.4, period=14)
cam_shot('s21', (BX - 1.1, -3.3, 1.45), (BX, 4.2, 1.65), (BX + 1.1, -2.5, 1.95), (BX, 4.2, 1.75), 28, 32)

# --- PART IV: PROTECTOR OF THE SEA (Set 4 Dawn Peace -> Set 1 Sunrise Sam Son Temple) ---
# s22: His sacrifice saved the entire coastal region. (Set 4 — flames gone, golden sunrise peace!)
a, b = SH['s22']
hide_all_actors(a)
key(L_bt_fire.data, 'energy', a, 300, 'BEZIER')
key(L_bt_fire.data, 'color',  a, (1.0, 0.88, 0.68), 'BEZIER')
key(L_bt_back.data, 'color',  a, (1.0, 0.82, 0.56), 'BEZIER')
A_MAIN.place(a, (BX, 5.2, 0.0), 'doccuoc_deity', scale=1.34)
A_MAIN.breathe(a, b, (BX, 5.2, 0.0), scale=1.34, bob=0.04, sway_deg=1.4)
A_SEC.place(a, (BX - 1.75, 3.6, 0.0), 'villagers_happy', scale=0.86)
A_SEC.breathe(a, b, (BX - 1.75, 3.6, 0.0), scale=0.86, bob=0.035, sway_deg=1.8)
A_EXT1.place(a, (BX + 1.75, 3.8, 0.0), 'villagers_pray', scale=0.84)
A_EXT1.breathe(a, b, (BX + 1.75, 3.8, 0.0), scale=0.84, bob=0.035, sway_deg=1.8)
cam_shot('s22', (BX, -2.8, 1.50), (BX, 4.6, 1.65), (BX + 0.9, -1.8, 2.15), (BX, 4.8, 1.75), 31, 35)

# s23: Grateful locals built a temple on a cliff. (Set 1 — Golden sunrise, villagers carrying beams!)
a, b = SH['s23']
hide_all_actors(a)
key(L_cl_key.data,  'energy', a, 340, 'BEZIER')
key(L_cl_key.data,  'color',  a, (1.0, 0.90, 0.74), 'BEZIER')
key(L_cl_rim.data,  'energy', a, 480, 'BEZIER')
key(L_cl_gold.data, 'energy', a, 240, 'BEZIER')
A_SEC.place(a, (TX - 1.15, 4.0, 0.0), 'villagers_build', scale=0.96)
A_SEC.breathe(a, b, (TX - 1.15, 4.0, 0.0), scale=0.96, bob=0.045, sway_deg=2.2, drift=(0.35, 0.25, 0.0))
A_EXT1.place(a, (TX + 1.35, 4.8, 0.0), 'villagers_pray', scale=0.88)
A_EXT1.breathe(a, b, (TX + 1.35, 4.8, 0.0), scale=0.88, bob=0.03, sway_deg=1.6)
cam_shot('s23', (TX - 2.0, -2.2, 1.45), (TX, 6.2, 1.85), (TX + 1.4, -1.6, 2.15), (TX, 6.8, 2.10), 31, 34)

# s24: Today, Doc Cuoc Temple overlooks Sam Son beach. (Set 1 — Grand sunrise temple establishing sweep!)
a, b = SH['s24']
hide_all_actors(a)
A_MAIN.place(a, (TX, 7.6, 0.42), 'doccuoc_temple_statue', scale=1.20)
A_MAIN.breathe(a, b, (TX, 7.6, 0.42), scale=1.20, bob=0.02, sway_deg=0.6)
A_SEC.place(a, (TX - 1.55, 4.5, 0.0), 'villagers_pray', scale=0.84)
A_SEC.breathe(a, b, (TX - 1.55, 4.5, 0.0), scale=0.84, bob=0.03, sway_deg=1.4)
A_EXT1.place(a, (TX + 1.65, 4.6, 0.0), 'villagers_pray', scale=0.82)
A_EXT1.breathe(a, b, (TX + 1.65, 4.6, 0.0), scale=0.82, bob=0.03, sway_deg=1.4)
cam_shot('s24', (TX + 2.3, -2.8, 1.55), (TX, 7.4, 2.25), (TX - 1.8, -1.8, 2.45), (TX, 7.6, 2.30), 29, 33)

# s25: Fishermen still pray to him before every voyage. (Set 1 — prayer boat on golden sea + incense altar)
a, b = SH['s25']
hide_all_actors(a)
A_MAIN.place(a, (TX, 7.6, 0.42), 'doccuoc_temple_statue', scale=1.14)
A_MAIN.breathe(a, b, (TX, 7.6, 0.42), scale=1.14, bob=0.02, sway_deg=0.5)
A_SEC.place(a, (TX - 0.15, 3.2, -0.05), 'fishermen_pray_boat', scale=1.08, shadow=False)
A_SEC.breathe(a, b, (TX - 0.15, 3.2, -0.05), scale=1.08, bob=0.09, sway_deg=2.8, period=22, drift=(0.45, 0.1, 0.0))
cam_shot('s25', (TX - 1.4, -1.9, 1.45), (TX, 4.0, 1.35), (TX + 1.1, -1.2, 1.85), (TX, 4.6, 1.50), 34, 38)

# s26: He proves a god doesn't need perfection. (Set 1 — serene sunlit portrait of Doc Cuoc)
a, b = SH['s26']
hide_all_actors(a)
A_MAIN.place(a, (TX, 3.6, 0.0), 'doccuoc_deity', scale=1.30)
A_MAIN.breathe(a, b, (TX, 3.6, 0.0), scale=1.30, bob=0.04, sway_deg=1.5)
cam_shot('s26', (TX - 1.3, -1.5, 1.50), (TX, 3.6, 1.65), (TX + 1.1, -0.8, 1.85), (TX, 3.6, 1.72), 38, 44)

# s27: True divinity is measured by sacrifice. (Set 1 — divine sunrise light shaft descending!)
a, b = SH['s27']
hide_all_actors(a)
key(L_cl_gold.data, 'energy', a, 460, 'BEZIER')
A_MAIN.place(a, (TX, 3.6, 0.0), 'doccuoc_deity', scale=1.32)
A_MAIN.breathe(a, b, (TX, 3.6, 0.0), scale=1.32, bob=0.045, sway_deg=1.4)
cam_shot('s27', (TX + 0.9, -2.0, 1.15), (TX, 3.6, 1.75), (TX - 0.5, -1.1, 2.05), (TX, 3.6, 1.80), 36, 42)

# s28: Half a body, but a whole heart. (Set 1 — ICONIC EMOTIONAL FINALE!)
a, b = SH['s28']
hide_all_actors(a)
key(L_cl_gold.data, 'energy', a, 540, 'BEZIER')
A_MAIN.place(a, (TX, 3.6, 0.0), 'doccuoc_heart_glow', scale=1.34)
A_MAIN.breathe(a, b, (TX, 3.6, 0.0), scale=1.34, bob=0.05, sway_deg=1.2)
cam_shot('s28', (TX, -0.2, 1.65), (TX, 3.6, 1.68), (TX, -2.6, 2.05), (TX, 3.6, 1.78), 46, 34)
