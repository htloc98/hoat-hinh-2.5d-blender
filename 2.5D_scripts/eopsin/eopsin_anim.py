"""Per-shot choreography, continuous living background animations, dramatic Korean lighting,
and 28 smoothly moving cameras for Eopsin — Korean Deity of Wealth (exec'd inside build_scene.py).
Every shot keeps moving through the inter-sentence pause so no frame ever feels frozen.
"""


def hide_all_actors(f):
    for ac in ALL_ACTORS:
        ac.hide(f)


# ==============================================================================
# 1. CONTINUOUS LIVING BACKGROUND ANIMATIONS (entire 104.35s timeline)
# ==============================================================================
# Sway Cheongsachorong silk lanterns smoothly
for piv, phase, amp_deg in SWING_LANTERNS:
    for fr in range(0, END + 1, 24):
        ang = math.radians(amp_deg) * math.sin(fr * 0.065 + phase)
        key(piv, 'rotation_euler', fr, Vector((ang * 0.35, ang, 0)), 'BEZIER')

# Sway Korean plum & pine tree crowns gently
for piv, phase, amp_deg in SWAY_TREES:
    for fr in range(0, END + 1, 28):
        ang = math.radians(amp_deg) * math.sin(fr * 0.055 + phase)
        key(piv, 'rotation_euler', fr, Vector((ang * 0.35, ang, ang * 0.2)), 'BEZIER')

# Flicker granary offering candles continuously
for fl, p0 in CANDLE_FLAMES:
    for fr in range(0, END + 1, 8):
        k = 0.86 + 0.28 * math.sin(fr * 0.52 + p0.x)
        key(fl, 'scale', fr, Vector((0.75, 0.75, 1.65 * k)), 'BEZIER')

# Drift courtyard clouds smoothly
for i, (ob, p0) in enumerate(CY_CLOUDS):
    dir_x = 1.0 if i % 2 == 0 else -1.0
    key(ob, 'location', 0, p0, 'LINEAR')
    key(ob, 'location', END, p0 + Vector((dir_x * 4.5, 0, 0.2 * dir_x)), 'LINEAR')

# Floating golden fortune sparkles (Set 1, Set 2, Set 3)
for pool in (HK_SPARKS, GR_SPARKS, CY_SPARKS):
    for sp, p0, spd, ph in pool:
        for fr in range(0, END + 1, 24):
            t = fr / FPS
            dx = 0.48 * math.sin(t * 0.85 * spd + ph)
            dz = ((p0.z + t * 0.30 * spd) % 4.0) + 0.25
            key(sp, 'location', fr, Vector((p0.x + dx, p0.y, dz)), 'LINEAR')

# Cold drifting mist at Set 4 (Barren Courtyard)
for sp, p0, spd, ph in BR_MIST:
    for fr in range(0, END + 1, 24):
        t = fr / FPS
        dx = 0.95 * math.sin(t * 0.55 * spd + ph)
        dz = 0.14 * math.cos(t * 0.75 * spd + ph)
        key(sp, 'location', fr, Vector((p0.x + dx, p0.y, p0.z + dz)), 'BEZIER')

# Drifting plum-blossom petals & moonlit fireflies at Set 5 (s24..s25)
for sp, p0, spd, ph in MN_PETALS:
    for fr in range(SH['s24'][0], SH['s25'][1] + 2, 18):
        t = fr / FPS
        dx = 0.65 * math.sin(t * 0.95 * spd + ph)
        dz = ((p0.z - t * 0.28 * spd) % 4.4) + 0.3
        key(sp, 'location', fr, Vector((p0.x + dx, p0.y, dz)), 'LINEAR')

# ==============================================================================
# 2. BACKDROP, BEAM & MOOD LIGHTING SWAPS
# ==============================================================================
# Set 1 divine beam & dramatic warning light
key(hk_beam, 'hide_render', 0, True)
key(L_hk_warn.data, 'energy', 0, 0)
key(L_hk_gold.data, 'energy', 0, 0)

# s04: Crimson warning pulse ("that's a massive mistake")
key(L_hk_warn.data, 'energy', SH['s04'][0], 340)
key(L_hk_warn.data, 'energy', SH['s04'][1], 0)

# s05: Golden divine reveal ("might actually be a god")
key(hk_beam, 'hide_render', SH['s05'][0], False)
key(L_hk_gold.data, 'energy', SH['s05'][0], 540)
key(hk_beam, 'hide_render', SH['s05'][1], True)
key(L_hk_gold.data, 'energy', SH['s05'][1], 0)

# s26: Moody dark shadow lighting ("looks a little terrifying")
key(L_hk_key.data, 'energy', SH['s26'][0], 95)
key(L_hk_key.data, 'energy', SH['s27'][0], 220)

# s28: Warm golden gratitude finale ("say thank you, and let it stay")
key(hk_beam, 'hide_render', SH['s28'][0], False)
key(L_hk_gold.data, 'energy', SH['s28'][0], 520)

# Set 1 golden sparkles only glow brightly on divine shots (s05, s27, s28)
for sp, _, _, _ in HK_SPARKS:
    key(sp, 'hide_render', 0, True)
    key(sp, 'hide_render', SH['s05'][0], False)
    key(sp, 'hide_render', SH['s05'][1], True)
    key(sp, 'hide_render', SH['s27'][0], False)

# Set 2 granary beam: strong on deity/fortune/royal shots
key(gr_beam, 'hide_render', 0, True)
for sname in ('s06', 's11', 's13', 's18'):
    a, b = SH[sname]
    key(gr_beam, 'hide_render', a, False)
    key(gr_beam, 'hide_render', b, True)

# Set 3 courtyard sky: Mystical dusk on s08..s09 & s15, Radiant Gold on s21 ("prosperous home")
key(sky_cy_dusk, 'hide_render', 0, False)
key(sky_cy_gold, 'hide_render', 0, True)
key(sky_cy_dusk, 'hide_render', SH['s21'][0], True)
key(sky_cy_gold, 'hide_render', SH['s21'][0], False)
key(L_cy_key.data, 'energy', SH['s21'][0], 390)

# ==============================================================================
# 3. CAMERA HELPER (every shot gets its own smoothly moving camera on a marker)
# ==============================================================================
def cam_shot(name, p0, t0, p1, t1, lens0=38, lens1=None):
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
# 4. ALL 28 SHOTS CHOREOGRAPHY
# ==============================================================================

# --- PART I: THE UNEXPECTED VISITOR (s01..s07) ---

# s01: "Imagine finding a black snake in your house." (Set 1 Hanok Living Room)
a, b = SH['s01']
hide_all_actors(a)
A_MAIN.place(a, (HX + 0.05, 1.35, 0.0), 'snake_visitor', scale=1.08)
A_MAIN.breathe(a, b, (HX + 0.05, 1.35, 0.0), scale=1.08, bob=0.04, sway_deg=2.2, period=26, drift=(-0.12, -0.10, 0.0))
cam_shot('s01', (HX - 0.65, -4.4, 1.75), (HX, 1.4, 1.28), (HX + 0.25, -3.2, 1.42), (HX, 1.35, 1.12), lens0=38, lens1=44)

# s02: "Your first instinct is probably to run." (Set 1 — startled homeowner jumping back)
a, b = SH['s02']
hide_all_actors(a)
A_SEC.place(a, (HX - 0.55, 0.55, 0.0), 'homeowner_panic', scale=1.06)
A_SEC.breathe(a, b, (HX - 0.55, 0.55, 0.0), scale=1.06, bob=0.08, sway_deg=3.2, period=14, drift=(-0.42, -0.15, 0.0))
A_MAIN.place(a, (HX + 0.78, 1.75, 0.0), 'snake_visitor', scale=0.88)
A_MAIN.breathe(a, b, (HX + 0.78, 1.75, 0.0), scale=0.88, bob=0.03, sway_deg=1.8, period=24)
cam_shot('s02', (HX - 0.15, -4.2, 1.55), (HX - 0.25, 0.8, 1.32), (HX - 0.85, -3.6, 1.65), (HX - 0.65, 0.7, 1.35), lens0=38, lens1=42)

# s03: "Or grab a broom and chase it out." (Set 1 — homeowner swinging broom at alert snake)
a, b = SH['s03']
hide_all_actors(a)
A_SEC.place(a, (HX - 0.62, 0.85, 0.0), 'homeowner_broom', scale=1.06)
A_SEC.breathe(a, b, (HX - 0.62, 0.85, 0.0), scale=1.06, bob=0.06, sway_deg=4.2, period=14, drift=(0.24, 0.05, 0.0))
A_MAIN.place(a, (HX + 0.72, 1.15, 0.0), 'snake_alert', scale=0.96)
A_MAIN.breathe(a, b, (HX + 0.72, 1.15, 0.0), scale=0.96, bob=0.05, sway_deg=2.8, period=18, drift=(0.12, 0.08, 0.0))
cam_shot('s03', (HX + 0.45, -4.4, 1.55), (HX, 1.0, 1.32), (HX - 0.25, -3.5, 1.48), (HX + 0.10, 1.0, 1.28), lens0=36, lens1=42)

# s04: "In Korean folklore, that's a massive mistake." (Set 1 — crimson warning dramatic zoom)
a, b = SH['s04']
hide_all_actors(a)
A_SEC.place(a, (HX - 0.35, 0.95, 0.0), 'homeowner_broom', scale=1.10)
A_SEC.breathe(a, b, (HX - 0.35, 0.95, 0.0), scale=1.10, bob=0.03, sway_deg=2.0, period=18)
A_MAIN.place(a, (HX + 0.68, 1.45, 0.0), 'snake_alert', scale=0.94)
A_MAIN.breathe(a, b, (HX + 0.68, 1.45, 0.0), scale=0.94, bob=0.04, sway_deg=2.2, period=20)
cam_shot('s04', (HX - 0.55, -3.8, 1.52), (HX - 0.15, 1.0, 1.42), (HX + 0.25, -2.9, 1.62), (HX - 0.10, 1.0, 1.45), lens0=40, lens1=48)

# s05: "That snake might actually be a god." (Set 1 — radiant golden halo & sunbeam reveal!)
a, b = SH['s05']
hide_all_actors(a)
A_MAIN.place(a, (HX, 1.15, 0.0), 'eopsin_deity_reveal', scale=1.16)
A_MAIN.breathe(a, b, (HX, 1.15, 0.0), scale=1.16, bob=0.07, sway_deg=1.8, period=26, drift=(0.0, 0.0, 0.10))
cam_shot('s05', (HX + 0.35, -4.3, 1.18), (HX, 1.15, 1.42), (HX - 0.35, -3.2, 1.58), (HX, 1.15, 1.52), lens0=38, lens1=45)

# s06: "Meet Eopsin, the Korean deity of wealth." (Set 2 — grand Granary hero reveal!)
a, b = SH['s06']
hide_all_actors(a)
A_MAIN.place(a, (GX, 1.15, 0.0), 'eopsin_deity_reveal', scale=1.22)
A_MAIN.breathe(a, b, (GX, 1.15, 0.0), scale=1.22, bob=0.06, sway_deg=1.8, period=26, drift=(0.0, -0.08, 0.06))
cam_shot('s06', (GX - 0.85, -4.5, 1.45), (GX, 1.2, 1.55), (GX + 0.75, -3.4, 1.72), (GX, 1.2, 1.62), lens0=36, lens1=43)

# s07: "And kicking him out could ruin your life." (Set 4 — barren courtyard, Eopsin leaving & despair)
a, b = SH['s07']
hide_all_actors(a)
A_MAIN.place(a, (BX - 0.55, 1.55, 0.0), 'eopsin_leaving', scale=1.02)
A_MAIN.breathe(a, b, (BX - 0.55, 1.55, 0.0), scale=1.02, bob=0.03, sway_deg=1.6, period=24, drift=(-0.55, 0.25, 0.0))
A_SEC.place(a, (BX + 0.65, 0.85, 0.0), 'family_despair', scale=1.04)
A_SEC.breathe(a, b, (BX + 0.65, 0.85, 0.0), scale=1.04, bob=0.03, sway_deg=1.5, period=28)
cam_shot('s07', (BX + 0.65, -4.6, 1.65), (BX + 0.15, 1.2, 1.25), (BX - 0.45, -3.8, 1.45), (BX, 1.2, 1.20), lens0=38, lens1=42)

# --- PART II: GUARDIAN OF THE GRANARY (s08..s14) ---

# s08: "Eopsin is part of the Gashin, household gods." (Set 3 — wide Hanok courtyard pantheon)
a, b = SH['s08']
hide_all_actors(a)
A_MAIN.place(a, (CX - 0.72, 1.65, 0.15), 'eopsin_deity_reveal', scale=1.05)
A_MAIN.breathe(a, b, (CX - 0.72, 1.65, 0.15), scale=1.05, bob=0.06, sway_deg=1.6, period=26)
A_SEC.place(a, (CX + 0.82, 1.95, 0.22), 'gashin_kitchen_gate', scale=1.02)
A_SEC.breathe(a, b, (CX + 0.82, 1.95, 0.22), scale=1.02, bob=0.06, sway_deg=1.6, period=28)
cam_shot('s08', (CX - 1.15, -5.6, 1.95), (CX, 2.2, 1.62), (CX + 0.95, -4.8, 1.75), (CX, 2.0, 1.55), lens0=34, lens1=38)

# s09: "While other gods guard the kitchen or gate..." (Set 3 — focus on Kitchen & Gate Gashin spirits)
a, b = SH['s09']
hide_all_actors(a)
A_SEC.place(a, (CX, 1.55, 0.18), 'gashin_kitchen_gate', scale=1.18)
A_SEC.breathe(a, b, (CX, 1.55, 0.18), scale=1.18, bob=0.07, sway_deg=1.8, period=24, drift=(0.0, 0.0, 0.08))
cam_shot('s09', (CX + 0.75, -4.2, 1.55), (CX, 1.6, 1.52), (CX - 0.65, -3.5, 1.65), (CX, 1.6, 1.58), lens0=38, lens1=44)

# s10: "Eopsin hides deep inside the family granary." (Set 2 — peeking from behind rice sacks)
a, b = SH['s10']
hide_all_actors(a)
A_MAIN.place(a, (GX, 1.65, 0.0), 'eopsin_granary_peek', scale=1.14)
A_MAIN.breathe(a, b, (GX, 1.65, 0.0), scale=1.14, bob=0.04, sway_deg=1.8, period=26, drift=(0.0, -0.10, 0.0))
cam_shot('s10', (GX - 0.75, -4.6, 1.70), (GX, 1.8, 1.38), (GX + 0.25, -3.2, 1.35), (GX, 1.65, 1.25), lens0=36, lens1=44)

# s11: "He protects the harvest and multiplies your fortune." (Set 2 — Eopsin coiled on gold coins!)
a, b = SH['s11']
hide_all_actors(a)
A_MAIN.place(a, (GX, 1.15, 0.0), 'eopsin_fortune_coil', scale=1.20)
A_MAIN.breathe(a, b, (GX, 1.15, 0.0), scale=1.20, bob=0.06, sway_deg=2.0, period=24, drift=(0.0, -0.06, 0.05))
cam_shot('s11', (GX + 0.85, -4.2, 1.42), (GX, 1.2, 1.42), (GX - 0.75, -3.4, 1.65), (GX, 1.2, 1.48), lens0=38, lens1=44)

# s12: "Sometimes he appears as a weasel or toad." (Set 2 — golden weasel & fortune toad side by side!)
a, b = SH['s12']
hide_all_actors(a)
A_MAIN.place(a, (GX - 0.72, 1.25, 0.0), 'weasel_spirit', scale=1.08)
A_MAIN.breathe(a, b, (GX - 0.72, 1.25, 0.0), scale=1.08, bob=0.07, sway_deg=2.8, period=18)
A_SEC.place(a, (GX + 0.74, 1.25, 0.0), 'toad_spirit', scale=1.08)
A_SEC.breathe(a, b, (GX + 0.74, 1.25, 0.0), scale=1.08, bob=0.08, sway_deg=2.2, period=20)
cam_shot('s12', (GX - 0.55, -4.3, 1.38), (GX - 0.2, 1.25, 1.18), (GX + 0.55, -3.7, 1.32), (GX + 0.2, 1.25, 1.15), lens0=38, lens1=42)

# s13: "But his most famous form is a black snake." (Set 2 — dramatic hero zoom on Eopsin!)
a, b = SH['s13']
hide_all_actors(a)
A_MAIN.place(a, (GX, 1.05, 0.0), 'eopsin_fortune_coil', scale=1.22)
A_MAIN.breathe(a, b, (GX, 1.05, 0.0), scale=1.22, bob=0.05, sway_deg=2.0, period=24)
cam_shot('s13', (GX - 0.35, -3.9, 1.28), (GX, 1.05, 1.38), (GX + 0.35, -2.9, 1.56), (GX, 1.05, 1.50), lens0=40, lens1=48)

# s14: "Quietly coiling among the sacks of rice." (Set 2 — serene peaceful rest among rice sacks)
a, b = SH['s14']
hide_all_actors(a)
A_MAIN.place(a, (GX, 1.55, 0.0), 'eopsin_rice_rest', scale=1.18)
A_MAIN.breathe(a, b, (GX, 1.55, 0.0), scale=1.18, bob=0.03, sway_deg=1.4, period=32)
cam_shot('s14', (GX + 0.75, -4.3, 1.62), (GX, 1.55, 1.22), (GX - 0.65, -3.5, 1.45), (GX, 1.55, 1.18), lens0=38, lens1=43)

# --- PART III: THE GOLDEN RULE (s15..s21) ---

# s15: "Ancient Koreans followed one strict, sacred rule." (Set 3 — wise Joseon elder & bowing family)
a, b = SH['s15']
hide_all_actors(a)
A_SEC.place(a, (CX - 0.55, 1.45, 0.0), 'elder_stop_rule', scale=1.12)
A_SEC.breathe(a, b, (CX - 0.55, 1.45, 0.0), scale=1.12, bob=0.04, sway_deg=1.5, period=28)
A_EXT.place(a, (CX + 0.85, 2.05, 0.0), 'family_bow_royal', scale=0.96)
A_EXT.breathe(a, b, (CX + 0.85, 2.05, 0.0), scale=0.96, bob=0.03, sway_deg=1.5, period=28)
cam_shot('s15', (CX - 0.95, -4.9, 1.72), (CX + 0.05, 1.7, 1.42), (CX + 0.45, -4.1, 1.58), (CX - 0.15, 1.6, 1.38), lens0=36, lens1=42)

# s16: "Never harm, yell at, or chase the snake." (Set 1 — elder firmly stopping homeowner with broom)
a, b = SH['s16']
hide_all_actors(a)
A_SEC.place(a, (HX - 0.62, 0.95, 0.0), 'elder_stop_rule', scale=1.06)
A_SEC.breathe(a, b, (HX - 0.62, 0.95, 0.0), scale=1.06, bob=0.04, sway_deg=1.8, period=24, drift=(0.12, 0.0, 0.0))
A_MAIN.place(a, (HX + 0.72, 1.35, 0.0), 'snake_alert', scale=0.98)
A_MAIN.breathe(a, b, (HX + 0.72, 1.35, 0.0), scale=0.98, bob=0.04, sway_deg=2.2, period=22)
cam_shot('s16', (HX + 0.55, -4.2, 1.55), (HX, 1.15, 1.35), (HX - 0.45, -3.5, 1.50), (HX + 0.05, 1.15, 1.32), lens0=38, lens1=43)

# s17: "If you drive it away, your wealth leaves too." (Set 4 — Eopsin gliding out through open gate)
a, b = SH['s17']
hide_all_actors(a)
A_MAIN.place(a, (BX + 0.55, 1.35, 0.0), 'eopsin_leaving', scale=1.14)
A_MAIN.breathe(a, b, (BX + 0.55, 1.35, 0.0), scale=1.14, bob=0.04, sway_deg=2.0, period=22, drift=(-1.15, 0.45, 0.0))
cam_shot('s17', (BX + 0.85, -4.3, 1.52), (BX + 0.35, 1.4, 1.18), (BX - 0.75, -3.9, 1.62), (BX - 0.35, 1.6, 1.22), lens0=38, lens1=42)

# s18: "Instead, families treated the reptile like royalty." (Set 2 — Eopsin on crimson-gold royal cushion!)
a, b = SH['s18']
hide_all_actors(a)
A_MAIN.place(a, (GX - 0.52, 1.35, 0.0), 'eopsin_royal_cushion', scale=1.12)
A_MAIN.breathe(a, b, (GX - 0.52, 1.35, 0.0), scale=1.12, bob=0.05, sway_deg=1.6, period=26)
A_SEC.place(a, (GX + 0.78, 1.65, 0.0), 'family_bow_royal', scale=1.00)
A_SEC.breathe(a, b, (GX + 0.78, 1.65, 0.0), scale=1.00, bob=0.04, sway_deg=1.8, period=28)
cam_shot('s18', (GX + 0.85, -4.6, 1.58), (GX + 0.1, 1.5, 1.35), (GX - 0.65, -3.7, 1.50), (GX - 0.15, 1.4, 1.38), lens0=36, lens1=42)

# s19: "They left out bowls of rice and offerings." (Set 2 — woman placing rice bowl & tteok offering)
a, b = SH['s19']
hide_all_actors(a)
A_SEC.place(a, (GX - 0.60, 1.25, 0.0), 'family_offering', scale=1.08)
A_SEC.breathe(a, b, (GX - 0.60, 1.25, 0.0), scale=1.08, bob=0.04, sway_deg=1.8, period=26, drift=(0.15, 0.0, 0.0))
A_MAIN.place(a, (GX + 0.68, 1.45, 0.0), 'eopsin_royal_cushion', scale=1.02)
A_MAIN.breathe(a, b, (GX + 0.68, 1.45, 0.0), scale=1.02, bob=0.04, sway_deg=1.5, period=26)
cam_shot('s19', (GX - 0.75, -4.3, 1.48), (GX - 0.15, 1.3, 1.28), (GX + 0.35, -3.5, 1.42), (GX + 0.05, 1.35, 1.26), lens0=38, lens1=43)

# s20: "They spoke softly and kept the storage clean." (Set 2 — gentle sweeping & peaceful sleeping Eopsin)
a, b = SH['s20']
hide_all_actors(a)
A_SEC.place(a, (GX - 0.65, 1.15, 0.0), 'family_clean_care', scale=1.06)
A_SEC.breathe(a, b, (GX - 0.65, 1.15, 0.0), scale=1.06, bob=0.04, sway_deg=2.4, period=22, drift=(0.18, 0.0, 0.0))
A_MAIN.place(a, (GX + 0.68, 1.65, 0.0), 'eopsin_rice_rest', scale=1.00)
A_MAIN.breathe(a, b, (GX + 0.68, 1.65, 0.0), scale=1.00, bob=0.03, sway_deg=1.2, period=30)
cam_shot('s20', (GX + 0.65, -4.4, 1.52), (GX, 1.35, 1.28), (GX - 0.55, -3.6, 1.45), (GX, 1.35, 1.25), lens0=38, lens1=42)

# s21: "A happy snake meant a prosperous home." (Set 3 — Golden Hour Courtyard, joyful family & Eopsin!)
a, b = SH['s21']
hide_all_actors(a)
A_SEC.place(a, (CX - 0.65, 1.45, 0.0), 'family_prosperous', scale=1.08)
A_SEC.breathe(a, b, (CX - 0.65, 1.45, 0.0), scale=1.08, bob=0.07, sway_deg=2.2, period=20)
A_MAIN.place(a, (CX + 0.72, 1.65, 0.08), 'eopsin_deity_reveal', scale=1.06)
A_MAIN.breathe(a, b, (CX + 0.72, 1.65, 0.08), scale=1.06, bob=0.06, sway_deg=1.6, period=24)
cam_shot('s21', (CX - 1.05, -5.4, 1.55), (CX, 1.8, 1.48), (CX + 0.85, -4.4, 1.82), (CX, 1.8, 1.55), lens0=35, lens1=40)

# --- PART IV: FORTUNE IN DISGUISE (s22..s28) ---

# s22: "If Eopsin ever vanished, disaster soon followed." (Set 4 — gloomy deserted gate, Eopsin fading)
a, b = SH['s22']
hide_all_actors(a)
A_MAIN.place(a, (BX - 0.15, 2.25, 0.0), 'eopsin_leaving', scale=1.06)
A_MAIN.breathe(a, b, (BX - 0.15, 2.25, 0.0), scale=1.06, bob=0.03, sway_deg=1.6, period=26, drift=(-0.95, 0.75, 0.0))
cam_shot('s22', (BX + 0.75, -4.6, 1.75), (BX, 2.2, 1.32), (BX - 0.65, -3.7, 1.55), (BX - 0.35, 2.4, 1.28), lens0=36, lens1=43)

# s23: "Crops would fail, and money would disappear." (Set 4 — despairing family, empty broken jars)
a, b = SH['s23']
hide_all_actors(a)
A_SEC.place(a, (BX, 1.15, 0.0), 'family_despair', scale=1.16)
A_SEC.breathe(a, b, (BX, 1.15, 0.0), scale=1.16, bob=0.03, sway_deg=1.6, period=30)
cam_shot('s23', (BX - 0.75, -4.3, 1.55), (BX, 1.15, 1.25), (BX + 0.55, -3.4, 1.38), (BX, 1.15, 1.18), lens0=38, lens1=44)

# s24: "Even today, his legend carries a quiet lesson." (Set 5 — Moonlit Plum-Blossom Sanctuary!)
a, b = SH['s24']
hide_all_actors(a)
A_MAIN.place(a, (MX, 1.35, 0.05), 'eopsin_moon_spirit', scale=1.18)
A_MAIN.breathe(a, b, (MX, 1.35, 0.05), scale=1.18, bob=0.06, sway_deg=1.6, period=28, drift=(0.0, 0.0, 0.08))
cam_shot('s24', (MX - 1.05, -5.2, 1.65), (MX, 1.6, 1.55), (MX + 0.95, -4.3, 1.85), (MX, 1.5, 1.62), lens0=35, lens1=41)

# s25: "Good fortune doesn't always look glamorous." (Set 5 — close moonlit silhouette & golden eyes)
a, b = SH['s25']
hide_all_actors(a)
A_MAIN.place(a, (MX, 1.15, 0.0), 'eopsin_moon_spirit', scale=1.22)
A_MAIN.breathe(a, b, (MX, 1.15, 0.0), scale=1.22, bob=0.05, sway_deg=1.8, period=26)
cam_shot('s25', (MX + 0.65, -4.1, 1.52), (MX, 1.15, 1.48), (MX - 0.55, -3.2, 1.62), (MX, 1.15, 1.54), lens0=40, lens1=46)

# s26: "Sometimes, it looks a little terrifying." (Set 1 — dramatic shadow close-up of glowing golden eyes!)
a, b = SH['s26']
hide_all_actors(a)
A_MAIN.place(a, (HX, 1.05, 0.0), 'eopsin_eyes_dramatic', scale=1.24)
A_MAIN.breathe(a, b, (HX, 1.05, 0.0), scale=1.24, bob=0.05, sway_deg=1.8, period=22, drift=(0.0, -0.18, 0.0))
cam_shot('s26', (HX - 0.45, -3.7, 1.42), (HX, 1.05, 1.42), (HX + 0.40, -2.6, 1.52), (HX, 1.05, 1.48), lens0=42, lens1=52)

# s27: "So if a black snake visits your home..." (Set 1 — calm reconciliation across moonlit floor)
a, b = SH['s27']
hide_all_actors(a)
A_MAIN.place(a, (HX - 0.62, 1.25, 0.0), 'snake_visitor', scale=1.04)
A_MAIN.breathe(a, b, (HX - 0.62, 1.25, 0.0), scale=1.04, bob=0.04, sway_deg=1.8, period=26, drift=(0.18, -0.05, 0.0))
A_SEC.place(a, (HX + 0.68, 1.15, 0.0), 'homeowner_thankyou', scale=1.04)
A_SEC.breathe(a, b, (HX + 0.68, 1.15, 0.0), scale=1.04, bob=0.04, sway_deg=1.6, period=26)
cam_shot('s27', (HX + 0.65, -4.4, 1.58), (HX, 1.2, 1.32), (HX - 0.45, -3.6, 1.50), (HX, 1.2, 1.30), lens0=37, lens1=42)

# s28: "Maybe just say thank you, and let it stay." (Set 1 — warm golden blessing finale!)
a, b = SH['s28']
hide_all_actors(a)
A_SEC.place(a, (HX - 0.58, 1.15, 0.0), 'homeowner_thankyou', scale=1.08)
A_SEC.breathe(a, b, (HX - 0.58, 1.15, 0.0), scale=1.08, bob=0.05, sway_deg=1.5, period=26)
A_MAIN.place(a, (HX + 0.62, 1.35, 0.0), 'eopsin_rice_rest', scale=1.06)
A_MAIN.breathe(a, b, (HX + 0.62, 1.35, 0.0), scale=1.06, bob=0.04, sway_deg=1.4, period=28)
cam_shot('s28', (HX - 0.55, -4.0, 1.48), (HX, 1.25, 1.36), (HX + 0.45, -4.8, 1.75), (HX, 1.25, 1.42), lens0=38, lens1=34)
