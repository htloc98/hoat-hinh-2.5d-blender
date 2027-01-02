"""Per-shot choreography, continuous living celestial particles, lightning flashes, drifting clouds,
and 28 smoothly moving cameras for Mayari & Apolaki — Tagalog Goddess of the Moon (exec'd inside build_scene.py).
Every shot keeps moving through the inter-sentence pause so no frame ever feels frozen.
"""


def hide_all_actors(f):
    for ac in ALL_ACTORS:
        ac.hide(f)


# ==============================================================================
# 1. CONTINUOUS LIVING BACKGROUND ANIMATIONS (entire 97.31s timeline)
# ==============================================================================
# Drifting celestial starlight / solar embers / battle sparks
for pool in (MN_STARS, SN_EMBERS, WR_SPARKS):
    for sp, p0, spd, ph in pool:
        for fr in range(0, END + 1, 20):
            t = fr / FPS
            dx = 0.52 * math.sin(t * 0.90 * spd + ph)
            dz = ((p0.z + t * 0.36 * spd) % 4.3) + 0.25
            key(sp, 'location', fr, Vector((p0.x + dx, p0.y, dz)), 'LINEAR')

# Drifting heaven clouds at Set 3
for i, (ob, p0) in enumerate(TH_CLOUDS):
    dir_x = 1.0 if i % 2 == 0 else -1.0
    key(ob, 'location', 0, p0, 'LINEAR')
    key(ob, 'location', END, p0 + Vector((dir_x * 4.5, 0, 0.2 * dir_x)), 'LINEAR')

# Dramatic lightning flashes on Set 4 (War in Heaven)
for fr in range(SH['s14'][0], SH['s19'][1] + 2, 10):
    flash = 780 if ((fr // 10) % 5 in (1, 3)) else 110
    key(L_wr_bolt.data, 'energy', fr, flash, 'CONSTANT')

# ==============================================================================
# 2. CAMERA HELPER (every shot gets its own smoothly moving camera on a marker)
# ==============================================================================
def cam_shot(name, p0, t0, p1, t1, lens0=38, lens1=None):
    a, b = SH[name]
    lens1 = lens0 if lens1 is None else lens1
    cd = bpy.data.cameras.new('C_' + name)
    cd.lens = lens0
    cd.clip_start = 0.1
    cd.clip_end = 120.0
    # Subtle HD-2D EEVEE Depth of Field focused squarely on the target actor plane!
    cd.dof.use_dof = True
    cd.dof.focus_distance = max(2.0, (Vector(p0) - Vector(t0)).length)
    cd.dof.aperture_fstop = 4.6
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
# 3. ALL 28 SHOTS CHOREOGRAPHY
# ==============================================================================

# --- PART I: THE DIMMER LIGHT (s01..s07) ---

# s01: "Have you ever wondered why moonlight is so soft?" (Set 1 Silver Moonlit Archipelago Terrace)
a, b = SH['s01']
hide_all_actors(a)
A_MAIN.place(a, (MX, 1.25, 0.10), 'soft_moon_orb', scale=1.18)
A_MAIN.breathe(a, b, (MX, 1.25, 0.10), scale=1.18, bob=0.06, sway_deg=1.4, period=28)
cam_shot('s01', (MX - 0.85, -4.8, 1.65), (MX, 1.3, 1.48), (MX + 0.75, -3.8, 1.55), (MX, 1.3, 1.45), lens0=36, lens1=42)

# s02: "While the sun burns bright and blinding?" (Set 2 Blazing Solar Sanctuary)
a, b = SH['s02']
hide_all_actors(a)
A_MAIN.place(a, (SX, 1.25, 0.10), 'blazing_sun_orb', scale=1.20)
A_MAIN.breathe(a, b, (SX, 1.25, 0.10), scale=1.20, bob=0.05, sway_deg=1.6, period=22)
cam_shot('s02', (SX + 0.75, -4.6, 1.55), (SX, 1.3, 1.48), (SX - 0.65, -3.5, 1.62), (SX, 1.3, 1.52), lens0=37, lens1=44)

# s03: "Philippine folklore has a tragic explanation." (Set 1 — wide moonlit terrace with sun-moon harmony contrast)
a, b = SH['s03']
hide_all_actors(a)
A_MAIN.place(a, (MX, 1.35, 0.08), 'sun_moon_harmony', scale=1.16)
A_MAIN.breathe(a, b, (MX, 1.35, 0.08), scale=1.16, bob=0.05, sway_deg=1.4, period=26)
cam_shot('s03', (MX - 0.95, -5.0, 1.68), (MX, 1.5, 1.48), (MX + 0.85, -4.0, 1.58), (MX, 1.4, 1.45), lens0=35, lens1=41)

# s04: "The moon goddess is missing an eye." (Set 1 — dramatic close-up portrait of Mayari's one luminous eye & scar!)
a, b = SH['s04']
hide_all_actors(a)
A_MAIN.place(a, (MX, 1.15, 0.05), 'mayari_one_eye_closeup', scale=1.22)
A_MAIN.breathe(a, b, (MX, 1.15, 0.05), scale=1.22, bob=0.04, sway_deg=1.4, period=26)
cam_shot('s04', (MX + 0.45, -4.0, 1.45), (MX, 1.15, 1.42), (MX - 0.45, -3.0, 1.52), (MX, 1.15, 1.46), lens0=40, lens1=48)

# s05: "Meet Mayari, the Tagalog Goddess of the Moon." (Set 1 — grand hero reveal under MAYARI plaque!)
a, b = SH['s05']
hide_all_actors(a)
A_MAIN.place(a, (MX, 1.25, 0.05), 'mayari_reveal', scale=1.22)
A_MAIN.breathe(a, b, (MX, 1.25, 0.05), scale=1.22, bob=0.06, sway_deg=1.5, period=26, drift=(0.0, -0.08, 0.08))
cam_shot('s05', (MX - 0.85, -4.8, 1.42), (MX, 1.3, 1.56), (MX + 0.75, -3.7, 1.72), (MX, 1.3, 1.62), lens0=36, lens1=43)

# s06: "She is the symbol of beauty and equality." (Set 1 — Mayari with cosmic balance beam!)
a, b = SH['s06']
hide_all_actors(a)
A_MAIN.place(a, (MX, 1.15, 0.05), 'mayari_equality_scales', scale=1.18)
A_MAIN.breathe(a, b, (MX, 1.15, 0.05), scale=1.18, bob=0.05, sway_deg=1.6, period=26)
cam_shot('s06', (MX + 0.65, -4.3, 1.50), (MX, 1.2, 1.48), (MX - 0.55, -3.4, 1.60), (MX, 1.2, 1.54), lens0=38, lens1=44)

# s07: "And her scar came from her own brother." (Set 1 — one-eyed Mayari beside towering solar silhouette of Apolaki)
a, b = SH['s07']
hide_all_actors(a)
A_MAIN.place(a, (MX - 0.62, 1.25, 0.05), 'mayari_one_eye_closeup', scale=1.06)
A_MAIN.breathe(a, b, (MX - 0.62, 1.25, 0.05), scale=1.06, bob=0.04, sway_deg=1.4, period=26)
A_SEC.place(a, (MX + 0.72, 1.55, 0.05), 'apolaki_demand', scale=1.06)
A_SEC.breathe(a, b, (MX + 0.72, 1.55, 0.05), scale=1.06, bob=0.05, sway_deg=1.6, period=22)
cam_shot('s07', (MX - 0.75, -4.6, 1.55), (MX, 1.4, 1.42), (MX + 0.65, -3.8, 1.50), (MX, 1.4, 1.40), lens0=36, lens1=42)

# --- PART II: A SIBLING RIVALRY (s08..s14) ---

# s08: "Mayari was the daughter of the supreme creator." (Set 3 — Bathala's Cloud Throne, young TWO-EYED Mayari!)
a, b = SH['s08']
hide_all_actors(a)
A_MAIN.place(a, (TX, 1.25, 0.05), 'mayari_two_eyes_young', scale=1.18)
A_MAIN.breathe(a, b, (TX, 1.25, 0.05), scale=1.18, bob=0.05, sway_deg=1.5, period=26)
cam_shot('s08', (TX - 0.85, -4.7, 1.58), (TX, 1.3, 1.48), (TX + 0.75, -3.8, 1.62), (TX, 1.3, 1.52), lens0=36, lens1=42)

# s09: "Her brother was Apolaki, the God of the Sun." (Set 2 — grand blazing Solar Sanctuary reveal of Apolaki!)
a, b = SH['s09']
hide_all_actors(a)
A_SEC.place(a, (SX, 1.25, 0.05), 'apolaki_sun_reveal', scale=1.22)
A_SEC.breathe(a, b, (SX, 1.25, 0.05), scale=1.22, bob=0.06, sway_deg=1.6, period=24, drift=(0.0, -0.08, 0.08))
cam_shot('s09', (SX - 0.85, -4.8, 1.40), (SX, 1.3, 1.55), (SX + 0.75, -3.7, 1.72), (SX, 1.3, 1.62), lens0=36, lens1=43)

# s10: "When their father died, he left no heir." (Set 3 — glowing empty supreme golden throne of Bathala!)
a, b = SH['s10']
hide_all_actors(a)
A_MAIN.place(a, (TX, 1.35, 0.05), 'bathala_empty_throne', scale=1.18)
A_MAIN.breathe(a, b, (TX, 1.35, 0.05), scale=1.18, bob=0.03, sway_deg=1.0, period=30)
cam_shot('s10', (TX + 0.75, -4.6, 1.62), (TX, 1.35, 1.40), (TX - 0.65, -3.6, 1.50), (TX, 1.35, 1.38), lens0=36, lens1=43)

# s11: "Apolaki demanded to rule the earth alone." (Set 3 — fierce Apolaki raising bamboo club by throne!)
a, b = SH['s11']
hide_all_actors(a)
A_SEC.place(a, (TX, 1.15, 0.05), 'apolaki_demand', scale=1.20)
A_SEC.breathe(a, b, (TX, 1.15, 0.05), scale=1.20, bob=0.06, sway_deg=2.2, period=20)
cam_shot('s11', (TX - 0.65, -4.3, 1.45), (TX, 1.2, 1.46), (TX + 0.55, -3.3, 1.58), (TX, 1.2, 1.52), lens0=38, lens1=45)

# s12: "Mayari refused—she wanted equal power." (Set 3 — defiant TWO-EYED Mayari standing strong!)
a, b = SH['s12']
hide_all_actors(a)
A_MAIN.place(a, (TX, 1.15, 0.05), 'mayari_refuse_equal', scale=1.20)
A_MAIN.breathe(a, b, (TX, 1.15, 0.05), scale=1.20, bob=0.05, sway_deg=2.0, period=22)
cam_shot('s12', (TX + 0.65, -4.3, 1.48), (TX, 1.2, 1.46), (TX - 0.55, -3.3, 1.56), (TX, 1.2, 1.50), lens0=38, lens1=45)

# s13: "Neither sibling was willing to back down." (Set 3 — tense face-off between Sun & Moon siblings!)
a, b = SH['s13']
hide_all_actors(a)
A_MAIN.place(a, (TX - 0.68, 1.25, 0.05), 'mayari_refuse_equal', scale=1.08)
A_MAIN.breathe(a, b, (TX - 0.68, 1.25, 0.05), scale=1.08, bob=0.05, sway_deg=1.8, period=20)
A_SEC.place(a, (TX + 0.68, 1.25, 0.05), 'apolaki_demand', scale=1.08)
A_SEC.breathe(a, b, (TX + 0.68, 1.25, 0.05), scale=1.08, bob=0.05, sway_deg=1.8, period=20)
cam_shot('s13', (TX - 0.85, -4.7, 1.55), (TX, 1.25, 1.42), (TX + 0.85, -3.9, 1.50), (TX, 1.25, 1.40), lens0=36, lens1=42)

# s14: "So, a brutal war broke out in heaven." (Set 4 — Shattered Celestial Battlefield clash!)
a, b = SH['s14']
hide_all_actors(a)
A_MAIN.place(a, (WX - 0.72, 1.25, 0.0), 'mayari_bamboo_fight', scale=1.08)
A_MAIN.breathe(a, b, (WX - 0.72, 1.25, 0.0), scale=1.08, bob=0.07, sway_deg=2.8, period=16, drift=(0.20, 0.0, 0.0))
A_SEC.place(a, (WX + 0.72, 1.25, 0.0), 'apolaki_bamboo_swing', scale=1.08)
A_SEC.breathe(a, b, (WX + 0.72, 1.25, 0.0), scale=1.08, bob=0.07, sway_deg=2.8, period=16, drift=(-0.20, 0.0, 0.0))
cam_shot('s14', (WX + 0.75, -4.8, 1.60), (WX, 1.25, 1.45), (WX - 0.75, -3.9, 1.52), (WX, 1.25, 1.42), lens0=36, lens1=42)

# --- PART III: THE BLINDING BLOW (s15..s21) ---

# s15: "Armed with bamboo clubs, they fought relentlessly." (Set 4 — crossed bamboo clubs exploding with sparks!)
a, b = SH['s15']
hide_all_actors(a)
A_MAIN.place(a, (WX, 1.15, 0.10), 'heaven_clash_sparks', scale=1.20)
A_MAIN.breathe(a, b, (WX, 1.15, 0.10), scale=1.20, bob=0.08, sway_deg=3.2, period=12)
cam_shot('s15', (WX - 0.65, -4.3, 1.45), (WX, 1.15, 1.40), (WX + 0.65, -3.2, 1.52), (WX, 1.15, 1.42), lens0=38, lens1=46)

# s16: "The sky shook with their divine fury." (Set 4 — wide dramatic lightning storm battle!)
a, b = SH['s16']
hide_all_actors(a)
A_MAIN.place(a, (WX - 0.68, 1.35, 0.0), 'mayari_bamboo_fight', scale=1.08)
A_MAIN.breathe(a, b, (WX - 0.68, 1.35, 0.0), scale=1.08, bob=0.08, sway_deg=3.0, period=14)
A_SEC.place(a, (WX + 0.68, 1.35, 0.0), 'apolaki_bamboo_swing', scale=1.08)
A_SEC.breathe(a, b, (WX + 0.68, 1.35, 0.0), scale=1.08, bob=0.08, sway_deg=3.0, period=14)
cam_shot('s16', (WX - 0.95, -5.2, 1.72), (WX, 1.4, 1.52), (WX + 0.85, -4.2, 1.58), (WX, 1.4, 1.48), lens0=34, lens1=40)

# s17: "Then, Apolaki swung a devastating blow." (Set 4 — intense close-up of Apolaki swinging bamboo club!)
a, b = SH['s17']
hide_all_actors(a)
A_SEC.place(a, (WX, 1.15, 0.0), 'apolaki_bamboo_swing', scale=1.22)
A_SEC.breathe(a, b, (WX, 1.15, 0.0), scale=1.22, bob=0.08, sway_deg=3.6, period=14, drift=(-0.18, -0.15, 0.0))
cam_shot('s17', (WX + 0.55, -4.2, 1.45), (WX, 1.15, 1.48), (WX - 0.45, -3.0, 1.58), (WX, 1.15, 1.52), lens0=39, lens1=48)

# s18: "It struck Mayari directly in the face." (Set 4 — blazing stylized impact shockwave flash!)
a, b = SH['s18']
hide_all_actors(a)
A_MAIN.place(a, (WX, 1.15, 0.12), 'blinding_blow_impact', scale=1.24)
A_MAIN.breathe(a, b, (WX, 1.15, 0.12), scale=1.24, bob=0.06, sway_deg=3.8, period=10)
cam_shot('s18', (WX - 0.45, -3.8, 1.45), (WX, 1.15, 1.45), (WX + 0.45, -2.7, 1.48), (WX, 1.15, 1.45), lens0=40, lens1=52)

# s19: "Instantly, one of her glowing eyes went dark." (Set 4 — heartbreaking Mayari shielding darkened eye!)
a, b = SH['s19']
hide_all_actors(a)
A_MAIN.place(a, (WX, 1.15, 0.0), 'mayari_eye_darkened', scale=1.20)
A_MAIN.breathe(a, b, (WX, 1.15, 0.0), scale=1.20, bob=0.03, sway_deg=1.4, period=28)
cam_shot('s19', (WX + 0.55, -4.2, 1.52), (WX, 1.15, 1.44), (WX - 0.45, -3.2, 1.48), (WX, 1.15, 1.44), lens0=38, lens1=46)

# s20: "Seeing his sister's pain, Apolaki froze in horror." (Set 5 — Eclipse Dusk Cloud Sea, shocked Apolaki!)
a, b = SH['s20']
hide_all_actors(a)
A_SEC.place(a, (EX - 0.58, 1.25, 0.08), 'apolaki_horror_freeze', scale=1.08)
A_SEC.breathe(a, b, (EX - 0.58, 1.25, 0.08), scale=1.08, bob=0.04, sway_deg=1.6, period=24)
A_MAIN.place(a, (EX + 0.68, 1.35, 0.08), 'mayari_eye_darkened', scale=1.06)
A_MAIN.breathe(a, b, (EX + 0.68, 1.35, 0.08), scale=1.06, bob=0.03, sway_deg=1.2, period=28)
cam_shot('s20', (EX - 0.75, -4.6, 1.55), (EX, 1.3, 1.42), (EX + 0.65, -3.8, 1.48), (EX, 1.3, 1.40), lens0=36, lens1=42)

# s21: "Regret finally ended their bloody battle." (Set 5 — dropped bamboo clubs & ashamed Apolaki under eclipse!)
a, b = SH['s21']
hide_all_actors(a)
A_SEC.place(a, (EX - 0.55, 1.35, 0.08), 'apolaki_ashamed_regret', scale=1.06)
A_SEC.breathe(a, b, (EX - 0.55, 1.35, 0.08), scale=1.06, bob=0.03, sway_deg=1.2, period=30)
A_MAIN.place(a, (EX + 0.65, 1.25, 0.08), 'dropped_bamboo_clubs', scale=1.02)
A_MAIN.breathe(a, b, (EX + 0.65, 1.25, 0.08), scale=1.02, bob=0.02, sway_deg=0.8, period=30)
cam_shot('s21', (EX + 0.65, -4.5, 1.55), (EX, 1.3, 1.32), (EX - 0.55, -3.7, 1.45), (EX, 1.3, 1.30), lens0=37, lens1=42)

# --- PART IV: SHARING THE SKY (s22..s28) ---

# s22: "Ashamed, Apolaki agreed to share the throne." (Set 3 — Bathala's Throne, reconciled siblings!)
a, b = SH['s22']
hide_all_actors(a)
A_SEC.place(a, (TX - 0.62, 1.25, 0.05), 'apolaki_ashamed_regret', scale=1.06)
A_SEC.breathe(a, b, (TX - 0.62, 1.25, 0.05), scale=1.06, bob=0.03, sway_deg=1.4, period=28)
A_MAIN.place(a, (TX + 0.68, 1.25, 0.05), 'mayari_reveal', scale=1.06)
A_MAIN.breathe(a, b, (TX + 0.68, 1.25, 0.05), scale=1.06, bob=0.05, sway_deg=1.4, period=26)
cam_shot('s22', (TX - 0.75, -4.6, 1.55), (TX, 1.25, 1.42), (TX + 0.65, -3.8, 1.50), (TX, 1.25, 1.40), lens0=36, lens1=42)

# s23: "He would rule the bright, fiery day." (Set 2 — Apolaki reigning over blazing golden day!)
a, b = SH['s23']
hide_all_actors(a)
A_SEC.place(a, (SX, 1.25, 0.05), 'apolaki_day_reign', scale=1.20)
A_SEC.breathe(a, b, (SX, 1.25, 0.05), scale=1.20, bob=0.06, sway_deg=1.6, period=24, drift=(0.0, 0.0, 0.08))
cam_shot('s23', (SX + 0.75, -4.6, 1.45), (SX, 1.3, 1.52), (SX - 0.65, -3.6, 1.68), (SX, 1.3, 1.58), lens0=37, lens1=43)

# s24: "While Mayari would reign over the peaceful night." (Set 1 — serene Mayari reigning under silver moon!)
a, b = SH['s24']
hide_all_actors(a)
A_MAIN.place(a, (MX, 1.25, 0.05), 'mayari_night_reign', scale=1.20)
A_MAIN.breathe(a, b, (MX, 1.25, 0.05), scale=1.20, bob=0.06, sway_deg=1.5, period=28, drift=(0.0, 0.0, 0.08))
cam_shot('s24', (MX - 0.75, -4.6, 1.48), (MX, 1.3, 1.52), (MX + 0.65, -3.6, 1.66), (MX, 1.3, 1.58), lens0=37, lens1=43)

# s25: "Because she only has one eye left..." (Set 1 — gentle close-up of Mayari's luminous lone eye & scar)
a, b = SH['s25']
hide_all_actors(a)
A_MAIN.place(a, (MX, 1.15, 0.05), 'mayari_one_eye_closeup', scale=1.22)
A_MAIN.breathe(a, b, (MX, 1.15, 0.05), scale=1.22, bob=0.04, sway_deg=1.2, period=28)
cam_shot('s25', (MX + 0.45, -4.0, 1.45), (MX, 1.15, 1.44), (MX - 0.45, -3.0, 1.52), (MX, 1.15, 1.48), lens0=40, lens1=47)

# s26: "Her moonlight shines gentler than the sun." (Set 1 — sun & crescent moon cosmic harmony!)
a, b = SH['s26']
hide_all_actors(a)
A_MAIN.place(a, (MX, 1.25, 0.08), 'sun_moon_harmony', scale=1.18)
A_MAIN.breathe(a, b, (MX, 1.25, 0.08), scale=1.18, bob=0.05, sway_deg=1.4, period=28)
cam_shot('s26', (MX - 0.65, -4.4, 1.50), (MX, 1.25, 1.42), (MX + 0.65, -3.5, 1.55), (MX, 1.25, 1.46), lens0=37, lens1=43)

# s27: "A timeless reminder in the night sky." (Set 1 — luminous soft silver full moon rising)
a, b = SH['s27']
hide_all_actors(a)
A_MAIN.place(a, (MX, 1.25, 0.10), 'soft_moon_orb', scale=1.20)
A_MAIN.breathe(a, b, (MX, 1.25, 0.10), scale=1.20, bob=0.06, sway_deg=1.2, period=28, drift=(0.0, 0.0, 0.10))
cam_shot('s27', (MX + 0.55, -4.3, 1.48), (MX, 1.25, 1.45), (MX - 0.55, -3.4, 1.60), (MX, 1.25, 1.52), lens0=38, lens1=44)

# s28: "That even a scar can still illuminate the dark." (Set 1 — radiant one-eyed Mayari lighting the night sky!)
a, b = SH['s28']
hide_all_actors(a)
A_MAIN.place(a, (MX, 1.25, 0.05), 'mayari_scar_light_finale', scale=1.20)
A_MAIN.breathe(a, b, (MX, 1.25, 0.05), scale=1.20, bob=0.06, sway_deg=1.5, period=28)
cam_shot('s28', (MX - 0.45, -4.0, 1.48), (MX, 1.25, 1.48), (MX + 0.45, -5.0, 1.78), (MX, 1.25, 1.54), lens0=39, lens1=34)
