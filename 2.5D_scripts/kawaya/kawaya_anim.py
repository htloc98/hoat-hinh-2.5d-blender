"""Per-shot choreography, continuous living background animations, warm Shinto lighting,
and 28 smoothly moving cameras for Kawaya-no-kami — Shinto Toilet God (exec'd inside build_scene.py).
Every shot keeps moving through the inter-sentence pause so no frame ever feels frozen.
"""


def hide_all_actors(f):
    for ac in ALL_ACTORS:
        ac.hide(f)


# ==============================================================================
# 1. CONTINUOUS LIVING BACKGROUND ANIMATIONS (entire 96.43s timeline)
# ==============================================================================
# Sway Japanese paper chochin lanterns smoothly
for piv, phase, amp_deg in SWING_LANTERNS:
    for fr in range(0, END + 1, 24):
        ang = math.radians(amp_deg) * math.sin(fr * 0.065 + phase)
        key(piv, 'rotation_euler', fr, Vector((ang * 0.35, ang, 0)), 'BEZIER')

# Sway sakura cherry blossom tree crowns gently
for piv, phase, amp_deg in SWAY_TREES:
    for fr in range(0, END + 1, 28):
        ang = math.radians(amp_deg) * math.sin(fr * 0.055 + phase)
        key(piv, 'rotation_euler', fr, Vector((ang * 0.35, ang, ang * 0.2)), 'BEZIER')

# Flicker New Year's Eve warosoku candles continuously
for fl, p0 in CANDLE_FLAMES:
    for fr in range(0, END + 1, 8):
        k = 0.85 + 0.30 * math.sin(fr * 0.54 + p0.x)
        key(fl, 'scale', fr, Vector((0.72, 0.72, 1.75 * k)), 'BEZIER')

# Drifting sakura petals & golden sparkles at Set 1 (Shinto Shrine)
for sp, p0, spd, ph in SH_PETALS:
    for fr in range(0, END + 1, 20):
        t = fr / FPS
        dx = 0.70 * math.sin(t * 0.90 * spd + ph)
        dz = ((p0.z - t * 0.28 * spd) % 4.5) + 0.3
        key(sp, 'location', fr, Vector((p0.x + dx, p0.y, dz)), 'LINEAR')

# Floating purification sparkles at Set 2 (Clean Kawaya) & Set 5 (Modern Restroom)
for pool in (KW_SPARKS, MD_SPARKS):
    for sp, p0, spd, ph in pool:
        for fr in range(0, END + 1, 22):
            t = fr / FPS
            dx = 0.45 * math.sin(t * 0.88 * spd + ph)
            dz = ((p0.z + t * 0.30 * spd) % 3.8) + 0.3
            key(sp, 'location', fr, Vector((p0.x + dx, p0.y, dz)), 'LINEAR')

# Low eerie drifting mist at Set 3 (Dark Ancient Outhouse)
for ob, p0, spd, ph in DK_MIST:
    for fr in range(0, END + 1, 24):
        t = fr / FPS
        dx = 0.85 * math.sin(t * 0.55 * spd + ph)
        key(ob, 'location', fr, Vector((p0.x + dx, p0.y, p0.z)), 'BEZIER')

# Falling New Year's Eve snow outside Set 4 window (s18..s21)
for sp, p0, spd, ph in NY_SNOW:
    for fr in range(SH['s18'][0], SH['s21'][1] + 2, 18):
        t = fr / FPS
        dx = 0.42 * math.sin(t * 0.85 * spd + ph)
        dz = ((p0.z - t * 0.40 * spd) % 4.0) + 0.4
        key(sp, 'location', fr, Vector((p0.x + dx, p0.y, dz)), 'LINEAR')

# ==============================================================================
# 2. BACKDROP, BEAM, CLUTTER & LIGHTING SWAPS
# ==============================================================================
# Set 1 sky: Radiant Dawn on s01..s02 & s10, Mystical Dusk on s04 & s07
key(sky_sh_dawn, 'hide_render', 0, False)
key(sky_sh_dusk, 'hide_render', 0, True)
for sname in ('s04', 's07'):
    a, b = SH[sname]
    key(sky_sh_dawn, 'hide_render', a, True)
    key(sky_sh_dusk, 'hide_render', a, False)
    key(sky_sh_dawn, 'hide_render', b, False)
    key(sky_sh_dusk, 'hide_render', b, True)

# Set 1 divine beam visible on deity shots (s04, s07, s10)
key(sh_beam, 'hide_render', 0, True)
for sname in ('s04', 's07', 's10'):
    a, b = SH[sname]
    key(sh_beam, 'hide_render', a, False)
    key(sh_beam, 'hide_render', b, True)

# Set 2 beam visible on deity & baby-blessing shots (s03, s13, s14, s25)
key(kw_beam, 'hide_render', 0, True)
for sname in ('s03', 's13', 's14', 's25'):
    a, b = SH[sname]
    key(kw_beam, 'hide_render', a, False)
    key(kw_beam, 'hide_render', b, True)

# Set 3 protective gold spotlight erupts on s09 ("protective spirit was deeply needed")
key(L_dk_gold.data, 'energy', 0, 0)
key(L_dk_gold.data, 'energy', SH['s09'][0], 460)
key(L_dk_gold.data, 'energy', SH['s09'][1], 0)

# Set 5 modern restroom: spotless sparkling on s22..s24, messy clutter on s26..s28!
for ob in MD_MESS:
    key(ob, 'hide_render', 0, True)
    key(ob, 'hide_render', SH['s26'][0], False)
for sp, _, _, _ in MD_SPARKS:
    key(sp, 'hide_render', 0, False)
    key(sp, 'hide_render', SH['s26'][0], True)
key(L_md_gold.data, 'energy', 0, 0)
key(L_md_gold.data, 'energy', SH['s27'][0], 480)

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

# --- PART I: THE UNEXPECTED DEITY (s01..s07) ---

# s01: "In Japan, every corner holds a spirit." (Set 1 Shinto Torii & Mt. Fuji sunrise)
a, b = SH['s01']
hide_all_actors(a)
A_MAIN.place(a, (SX, 1.35, 0.18), 'nature_kami_trio', scale=1.12)
A_MAIN.breathe(a, b, (SX, 1.35, 0.18), scale=1.12, bob=0.08, sway_deg=1.8, period=26, drift=(0.0, 0.0, 0.10))
cam_shot('s01', (SX - 1.15, -5.6, 1.75), (SX, 1.8, 1.55), (SX + 0.85, -4.5, 1.85), (SX, 1.6, 1.60), lens0=35, lens1=41)

# s02: "Mountains, rivers, trees—and even your bathroom." (Set 1 — nature spirits + playful modern bathroom peek)
a, b = SH['s02']
hide_all_actors(a)
A_MAIN.place(a, (SX - 0.72, 1.65, 0.18), 'nature_kami_trio', scale=0.98)
A_MAIN.breathe(a, b, (SX - 0.72, 1.65, 0.18), scale=0.98, bob=0.07, sway_deg=1.8, period=24)
A_SEC.place(a, (SX + 0.78, 1.35, 0.0), 'modern_spotless_shine', scale=0.96)
A_SEC.breathe(a, b, (SX + 0.78, 1.35, 0.0), scale=0.96, bob=0.04, sway_deg=1.5, period=26)
cam_shot('s02', (SX - 0.65, -4.6, 1.60), (SX - 0.25, 1.5, 1.42), (SX + 0.75, -3.9, 1.48), (SX + 0.35, 1.4, 1.32), lens0=36, lens1=42)

# s03: "Yes, there is a literal Toilet God." (Set 2 — Edo Hinoki Kawaya radiant reveal!)
a, b = SH['s03']
hide_all_actors(a)
A_MAIN.place(a, (KX, 1.15, 0.0), 'kawaya_deity_reveal', scale=1.18)
A_MAIN.breathe(a, b, (KX, 1.15, 0.0), scale=1.18, bob=0.06, sway_deg=1.8, period=24, drift=(0.0, -0.08, 0.08))
cam_shot('s03', (KX - 0.75, -4.5, 1.45), (KX, 1.2, 1.50), (KX + 0.65, -3.4, 1.68), (KX, 1.2, 1.58), lens0=37, lens1=44)

# s04: "Meet Kawaya-no-kami, an ancient Shinto deity." (Set 1 — heroic dusk shrine Torii reveal!)
a, b = SH['s04']
hide_all_actors(a)
A_MAIN.place(a, (SX, 1.25, 0.05), 'kawaya_deity_reveal', scale=1.22)
A_MAIN.breathe(a, b, (SX, 1.25, 0.05), scale=1.22, bob=0.07, sway_deg=1.6, period=26, drift=(0.0, 0.0, 0.10))
cam_shot('s04', (SX + 0.95, -5.0, 1.35), (SX, 1.3, 1.55), (SX - 0.85, -3.9, 1.78), (SX, 1.3, 1.62), lens0=36, lens1=43)

# s05: "You might think this sounds like a joke." (Set 2 — laughing Edo villager)
a, b = SH['s05']
hide_all_actors(a)
A_SEC.place(a, (KX, 1.15, 0.0), 'villager_laugh_joke', scale=1.14)
A_SEC.breathe(a, b, (KX, 1.15, 0.0), scale=1.14, bob=0.08, sway_deg=3.4, period=12)
cam_shot('s05', (KX - 0.45, -3.8, 1.52), (KX, 1.15, 1.38), (KX + 0.45, -3.3, 1.48), (KX, 1.15, 1.38), lens0=38, lens1=43)

# s06: "But in old Japan, people took him seriously." (Set 2 — villagers bowing reverently to Kawaya-no-kami)
a, b = SH['s06']
hide_all_actors(a)
A_SEC.place(a, (KX - 0.62, 1.25, 0.0), 'villager_respect_bow', scale=1.02)
A_SEC.breathe(a, b, (KX - 0.62, 1.25, 0.0), scale=1.02, bob=0.03, sway_deg=1.4, period=28)
A_MAIN.place(a, (KX + 0.72, 1.45, 0.0), 'kawaya_deity_reveal', scale=1.06)
A_MAIN.breathe(a, b, (KX + 0.72, 1.45, 0.0), scale=1.06, bob=0.05, sway_deg=1.5, period=26)
cam_shot('s06', (KX + 0.75, -4.5, 1.58), (KX, 1.35, 1.38), (KX - 0.65, -3.8, 1.52), (KX, 1.35, 1.36), lens0=37, lens1=42)

# s07: "Because he held the power over beauty." (Set 1 — Kawaya holding glowing sacred mirror & sakura petals!)
a, b = SH['s07']
hide_all_actors(a)
A_MAIN.place(a, (SX, 1.15, 0.05), 'kawaya_beauty_mirror', scale=1.20)
A_MAIN.breathe(a, b, (SX, 1.15, 0.05), scale=1.20, bob=0.06, sway_deg=1.8, period=26, drift=(0.0, -0.08, 0.08))
cam_shot('s07', (SX - 0.75, -4.4, 1.42), (SX, 1.2, 1.48), (SX + 0.65, -3.3, 1.65), (SX, 1.2, 1.55), lens0=38, lens1=45)

# --- PART II: THE SECRET TO A BEAUTIFUL BABY (s08..s14) ---

# s08: "Long ago, toilets were dark, dangerous places." (Set 3 — eerie night outhouse & lurking shadows)
a, b = SH['s08']
hide_all_actors(a)
A_MAIN.place(a, (DX, 1.45, 0.0), 'dark_shadow_spirits', scale=1.18)
A_MAIN.breathe(a, b, (DX, 1.45, 0.0), scale=1.18, bob=0.07, sway_deg=2.4, period=24, drift=(0.0, -0.18, 0.0))
cam_shot('s08', (DX - 0.85, -4.8, 1.65), (DX, 1.5, 1.35), (DX + 0.65, -3.6, 1.48), (DX, 1.45, 1.32), lens0=36, lens1=43)

# s09: "So a protective spirit was deeply needed." (Set 3 — Kawaya-no-kami descending in golden light banishing shadows!)
a, b = SH['s09']
hide_all_actors(a)
A_MAIN.place(a, (DX, 1.15, 0.10), 'kawaya_protector_glow', scale=1.20)
A_MAIN.breathe(a, b, (DX, 1.15, 0.10), scale=1.20, bob=0.06, sway_deg=1.6, period=24, drift=(0.0, 0.0, 0.10))
cam_shot('s09', (DX + 0.75, -4.5, 1.32), (DX, 1.2, 1.48), (DX - 0.65, -3.4, 1.68), (DX, 1.2, 1.55), lens0=37, lens1=44)

# s10: "Kawaya-no-kami was linked to fertility and childbirth." (Set 1 — sakura shrine blessing mother & deity)
a, b = SH['s10']
hide_all_actors(a)
A_MAIN.place(a, (SX - 0.62, 1.35, 0.05), 'kawaya_blessing_aura', scale=1.08)
A_MAIN.breathe(a, b, (SX - 0.62, 1.35, 0.05), scale=1.08, bob=0.06, sway_deg=1.6, period=26)
A_SEC.place(a, (SX + 0.68, 1.35, 0.0), 'mother_expectant', scale=1.04)
A_SEC.breathe(a, b, (SX + 0.68, 1.35, 0.0), scale=1.04, bob=0.04, sway_deg=1.4, period=28)
cam_shot('s10', (SX - 0.95, -5.0, 1.65), (SX, 1.4, 1.45), (SX + 0.85, -4.1, 1.58), (SX, 1.4, 1.42), lens0=36, lens1=41)

# s11: "Expectant mothers had one crucial daily chore." (Set 2 — expectant mother in clean hinoki kawaya)
a, b = SH['s11']
hide_all_actors(a)
A_SEC.place(a, (KX, 1.15, 0.0), 'mother_expectant', scale=1.14)
A_SEC.breathe(a, b, (KX, 1.15, 0.0), scale=1.14, bob=0.04, sway_deg=1.6, period=28)
cam_shot('s11', (KX + 0.65, -4.2, 1.55), (KX, 1.15, 1.38), (KX - 0.55, -3.4, 1.48), (KX, 1.15, 1.35), lens0=38, lens1=44)

# s12: "They had to scrub the toilet spotless." (Set 2 — mother joyfully scrubbing with sparkling suds!)
a, b = SH['s12']
hide_all_actors(a)
A_SEC.place(a, (KX - 0.10, 1.15, 0.0), 'mother_scrubbing', scale=1.14)
A_SEC.breathe(a, b, (KX - 0.10, 1.15, 0.0), scale=1.14, bob=0.06, sway_deg=3.2, period=14, drift=(0.20, 0.0, 0.0))
cam_shot('s12', (KX - 0.65, -4.2, 1.50), (KX, 1.15, 1.32), (KX + 0.55, -3.4, 1.42), (KX + 0.10, 1.15, 1.28), lens0=38, lens1=43)

# s13: "People believed a clean toilet blessed the baby." (Set 2 — glowing mother cradling newborn + deity aura)
a, b = SH['s13']
hide_all_actors(a)
A_SEC.place(a, (KX - 0.55, 1.15, 0.0), 'mother_happy_baby', scale=1.08)
A_SEC.breathe(a, b, (KX - 0.55, 1.15, 0.0), scale=1.08, bob=0.04, sway_deg=1.8, period=26)
A_MAIN.place(a, (KX + 0.68, 1.45, 0.05), 'kawaya_blessing_aura', scale=1.06)
A_MAIN.breathe(a, b, (KX + 0.68, 1.45, 0.05), scale=1.06, bob=0.06, sway_deg=1.5, period=26)
cam_shot('s13', (KX + 0.75, -4.5, 1.55), (KX, 1.3, 1.40), (KX - 0.55, -3.6, 1.50), (KX - 0.10, 1.25, 1.38), lens0=37, lens1=43)

# s14: "Ensuring the child grew up healthy and beautiful." (Set 2 — radiant joyful child & golden light!)
a, b = SH['s14']
hide_all_actors(a)
A_SEC.place(a, (KX, 1.15, 0.0), 'child_healthy_radiant', scale=1.18)
A_SEC.breathe(a, b, (KX, 1.15, 0.0), scale=1.18, bob=0.08, sway_deg=2.6, period=18)
cam_shot('s14', (KX - 0.55, -4.0, 1.40), (KX, 1.15, 1.32), (KX + 0.55, -3.2, 1.52), (KX, 1.15, 1.36), lens0=38, lens1=45)

# --- PART III: STRANGE NEW YEAR RITUALS (s15..s21) ---

# s15: "A dirty toilet, however, brought the opposite." (Set 3 — grimy neglected outhouse & curse fumes)
a, b = SH['s15']
hide_all_actors(a)
A_MAIN.place(a, (DX, 1.25, 0.0), 'dirty_curse_cloud', scale=1.16)
A_MAIN.breathe(a, b, (DX, 1.25, 0.0), scale=1.16, bob=0.05, sway_deg=2.2, period=20)
cam_shot('s15', (DX + 0.75, -4.4, 1.55), (DX, 1.25, 1.30), (DX - 0.55, -3.5, 1.45), (DX, 1.25, 1.28), lens0=38, lens1=44)

# s16: "It was said to cause difficult births." (Set 3 — worried family beside ominous cloud)
a, b = SH['s16']
hide_all_actors(a)
A_SEC.place(a, (DX - 0.55, 1.15, 0.0), 'family_bad_luck', scale=1.06)
A_SEC.breathe(a, b, (DX - 0.55, 1.15, 0.0), scale=1.06, bob=0.03, sway_deg=1.4, period=28)
A_MAIN.place(a, (DX + 0.72, 1.55, 0.0), 'dirty_curse_cloud', scale=1.00)
A_MAIN.breathe(a, b, (DX + 0.72, 1.55, 0.0), scale=1.00, bob=0.05, sway_deg=2.0, period=22)
cam_shot('s16', (DX - 0.65, -4.4, 1.55), (DX, 1.3, 1.32), (DX + 0.45, -3.6, 1.45), (DX - 0.10, 1.3, 1.30), lens0=37, lens1=43)

# s17: "Or even curse the family with bad luck." (Set 3 — ominous close-up on gloom & bad luck)
a, b = SH['s17']
hide_all_actors(a)
A_SEC.place(a, (DX, 1.15, 0.0), 'family_bad_luck', scale=1.16)
A_SEC.breathe(a, b, (DX, 1.15, 0.0), scale=1.16, bob=0.03, sway_deg=1.6, period=30)
cam_shot('s17', (DX + 0.55, -4.1, 1.50), (DX, 1.15, 1.30), (DX - 0.45, -3.3, 1.38), (DX, 1.15, 1.24), lens0=38, lens1=45)

# s18: "In some regions, families went even further." (Set 4 — festive snowy New Year's Eve kawaya!)
a, b = SH['s18']
hide_all_actors(a)
A_SEC.place(a, (NX, 1.25, 0.0), 'newyear_candle_family', scale=1.12)
A_SEC.breathe(a, b, (NX, 1.25, 0.0), scale=1.12, bob=0.04, sway_deg=1.6, period=26)
cam_shot('s18', (NX - 0.85, -4.7, 1.65), (NX, 1.3, 1.40), (NX + 0.65, -3.8, 1.52), (NX, 1.3, 1.38), lens0=36, lens1=42)

# s19: "On New Year's Eve, they lit candles inside." (Set 4 — warm candlelit close-up with falling snow!)
a, b = SH['s19']
hide_all_actors(a)
A_SEC.place(a, (NX - 0.55, 1.15, 0.0), 'newyear_candle_family', scale=1.08)
A_SEC.breathe(a, b, (NX - 0.55, 1.15, 0.0), scale=1.08, bob=0.04, sway_deg=1.6, period=24)
A_EXT.place(a, (NX + 0.72, 1.55, 0.05), 'kawaya_deity_reveal', scale=1.02)
A_EXT.breathe(a, b, (NX + 0.72, 1.55, 0.05), scale=1.02, bob=0.05, sway_deg=1.5, period=26)
cam_shot('s19', (NX + 0.75, -4.5, 1.55), (NX, 1.3, 1.38), (NX - 0.55, -3.6, 1.48), (NX, 1.3, 1.38), lens0=37, lens1=43)

# s20: "They placed fresh rice cakes on the floor." (Set 4 — glowing kagami-mochi & twin warosoku candles!)
a, b = SH['s20']
hide_all_actors(a)
A_MAIN.place(a, (NX, 1.15, 0.0), 'mochi_offering_floor', scale=1.18)
A_MAIN.breathe(a, b, (NX, 1.15, 0.0), scale=1.18, bob=0.03, sway_deg=1.2, period=30)
cam_shot('s20', (NX - 0.55, -4.1, 1.42), (NX, 1.15, 1.15), (NX + 0.45, -3.2, 1.28), (NX, 1.15, 1.12), lens0=39, lens1=46)

# s21: "And everyone ate a bite to honor him." (Set 4 — joyful family eating mochi together!)
a, b = SH['s21']
hide_all_actors(a)
A_SEC.place(a, (NX - 0.58, 1.15, 0.0), 'family_eating_mochi', scale=1.06)
A_SEC.breathe(a, b, (NX - 0.58, 1.15, 0.0), scale=1.06, bob=0.06, sway_deg=2.2, period=20)
A_EXT.place(a, (NX + 0.75, 1.45, 0.0), 'mochi_offering_floor', scale=0.94)
A_EXT.breathe(a, b, (NX + 0.75, 1.45, 0.0), scale=0.94, bob=0.03, sway_deg=1.2, period=28)
cam_shot('s21', (NX + 0.75, -4.6, 1.55), (NX, 1.3, 1.32), (NX - 0.65, -3.8, 1.48), (NX - 0.10, 1.25, 1.30), lens0=37, lens1=42)

# --- PART IV: A SPOTLESS LEGACY (s22..s28) ---

# s22: "Centuries later, this belief still echoes today." (Set 5 — sleek modern restroom + spirit echo!)
a, b = SH['s22']
hide_all_actors(a)
A_MAIN.place(a, (MX - 0.58, 1.35, 0.05), 'kawaya_clean_grace', scale=1.06)
A_MAIN.breathe(a, b, (MX - 0.58, 1.35, 0.05), scale=1.06, bob=0.06, sway_deg=1.6, period=26)
A_SEC.place(a, (MX + 0.72, 1.25, 0.0), 'modern_spotless_shine', scale=1.02)
A_SEC.breathe(a, b, (MX + 0.72, 1.25, 0.0), scale=1.02, bob=0.04, sway_deg=1.2, period=28)
cam_shot('s22', (MX - 0.85, -4.7, 1.60), (MX, 1.3, 1.38), (MX + 0.75, -3.8, 1.50), (MX, 1.3, 1.36), lens0=36, lens1=42)

# s23: "It's one reason Japanese restrooms are famously spotless." (Set 5 — hero gleaming washlet shine!)
a, b = SH['s23']
hide_all_actors(a)
A_MAIN.place(a, (MX, 1.15, 0.0), 'modern_spotless_shine', scale=1.20)
A_MAIN.breathe(a, b, (MX, 1.15, 0.0), scale=1.20, bob=0.04, sway_deg=1.4, period=26)
cam_shot('s23', (MX + 0.65, -4.2, 1.48), (MX, 1.15, 1.22), (MX - 0.55, -3.3, 1.38), (MX, 1.15, 1.20), lens0=38, lens1=45)

# s24: "Cleanliness isn't just a habit—it's sacred respect." (Set 5 — serene radiant Kawaya-no-kami grace!)
a, b = SH['s24']
hide_all_actors(a)
A_MAIN.place(a, (MX, 1.15, 0.05), 'kawaya_clean_grace', scale=1.18)
A_MAIN.breathe(a, b, (MX, 1.15, 0.05), scale=1.18, bob=0.06, sway_deg=1.6, period=26, drift=(0.0, 0.0, 0.08))
cam_shot('s24', (MX - 0.65, -4.3, 1.42), (MX, 1.2, 1.46), (MX + 0.65, -3.4, 1.62), (MX, 1.2, 1.52), lens0=38, lens1=44)

# s25: "Even the humblest room deserves a little grace." (Set 2 — warm sunlit Edo hinoki room & respectful bow)
a, b = SH['s25']
hide_all_actors(a)
A_SEC.place(a, (KX, 1.25, 0.0), 'villager_respect_bow', scale=1.12)
A_SEC.breathe(a, b, (KX, 1.25, 0.0), scale=1.12, bob=0.04, sway_deg=1.5, period=28)
cam_shot('s25', (KX + 0.75, -4.5, 1.58), (KX, 1.25, 1.38), (KX - 0.65, -3.7, 1.48), (KX, 1.25, 1.36), lens0=37, lens1=42)

# s26: "So the next time you skip cleaning yours..." (Set 5 — messy floor clutter + casual shrugging person)
a, b = SH['s26']
hide_all_actors(a)
A_SEC.place(a, (MX - 0.25, 1.15, 0.0), 'modern_skip_cleaning', scale=1.12)
A_SEC.breathe(a, b, (MX - 0.25, 1.15, 0.0), scale=1.12, bob=0.04, sway_deg=2.2, period=22, drift=(-0.22, 0.0, 0.0))
cam_shot('s26', (MX - 0.55, -4.3, 1.52), (MX, 1.2, 1.32), (MX + 0.55, -3.6, 1.42), (MX + 0.15, 1.2, 1.28), lens0=38, lens1=43)

# s27: "Remember, a god might be watching." (Set 5 — dramatic zoom on stern golden-eyed Kawaya-no-kami!)
a, b = SH['s27']
hide_all_actors(a)
A_MAIN.place(a, (MX, 1.15, 0.05), 'kawaya_watching_stern', scale=1.22)
A_MAIN.breathe(a, b, (MX, 1.15, 0.05), scale=1.22, bob=0.05, sway_deg=1.5, period=24, drift=(0.0, -0.15, 0.0))
cam_shot('s27', (MX + 0.55, -4.1, 1.48), (MX, 1.15, 1.46), (MX - 0.45, -2.9, 1.58), (MX, 1.15, 1.52), lens0=40, lens1=50)

# s28: "And he definitely notices the mess." (Set 5 — stern god pointing + startled person grabbing scrub brush!)
a, b = SH['s28']
hide_all_actors(a)
A_MAIN.place(a, (MX - 0.62, 1.25, 0.05), 'kawaya_watching_stern', scale=1.10)
A_MAIN.breathe(a, b, (MX - 0.62, 1.25, 0.05), scale=1.10, bob=0.04, sway_deg=1.5, period=22)
A_SEC.place(a, (MX + 0.68, 1.15, 0.0), 'modern_mess_shock', scale=1.08)
A_SEC.breathe(a, b, (MX + 0.68, 1.15, 0.0), scale=1.08, bob=0.08, sway_deg=3.4, period=12)
cam_shot('s28', (MX - 0.45, -4.2, 1.52), (MX, 1.2, 1.38), (MX + 0.35, -4.8, 1.65), (MX, 1.2, 1.36), lens0=38, lens1=34)
