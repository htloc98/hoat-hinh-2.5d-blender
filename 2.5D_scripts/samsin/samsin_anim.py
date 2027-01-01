"""Per-shot choreography, continuous living background animations, warm maternal lighting,
and 28 smoothly moving cameras for Samsin Halmoni — Korean Goddess of Childbirth (exec'd inside build_scene.py).
Every shot keeps moving through the inter-sentence pause so no frame ever feels frozen.
"""


def hide_all_actors(f):
    for ac in ALL_ACTORS:
        ac.hide(f)


# ==============================================================================
# 1. CONTINUOUS LIVING BACKGROUND ANIMATIONS (entire 101.87s timeline)
# ==============================================================================
# Sway Cheongsachorong lanterns smoothly
for piv, phase, amp_deg in SWING_LANTERNS:
    for fr in range(0, END + 1, 24):
        ang = math.radians(amp_deg) * math.sin(fr * 0.065 + phase)
        key(piv, 'rotation_euler', fr, Vector((ang * 0.35, ang, 0)), 'BEZIER')

# Sway blooming spring plum-blossom tree crowns
for piv, phase, amp_deg in SWAY_TREES:
    for fr in range(0, END + 1, 28):
        ang = math.radians(amp_deg) * math.sin(fr * 0.055 + phase)
        key(piv, 'rotation_euler', fr, Vector((ang * 0.35, ang, ang * 0.2)), 'BEZIER')

# Flicker Samsin-sang ritual candles continuously
for fl, p0 in CANDLE_FLAMES:
    for fr in range(0, END + 1, 8):
        k = 0.86 + 0.28 * math.sin(fr * 0.52 + p0.x)
        key(fl, 'scale', fr, Vector((0.75, 0.75, 1.70 * k)), 'BEZIER')

# Drift celestial clouds smoothly at Set 2
for i, (ob, p0) in enumerate(CL_CLOUDS):
    dir_x = 1.0 if i % 2 == 0 else -1.0
    key(ob, 'location', 0, p0, 'LINEAR')
    key(ob, 'location', END, p0 + Vector((dir_x * 4.5, 0, 0.2 * dir_x)), 'LINEAR')

# Floating warm sparkles at Set 1 (Nursery) & Set 2 (Celestial Cloud Sanctuary)
for pool in (NR_SPARKS, CL_STARS):
    for sp, p0, spd, ph in pool:
        for fr in range(0, END + 1, 22):
            t = fr / FPS
            dx = 0.48 * math.sin(t * 0.85 * spd + ph)
            dz = ((p0.z + t * 0.28 * spd) % 4.0) + 0.3
            key(sp, 'location', fr, Vector((p0.x + dx, p0.y, dz)), 'LINEAR')

# Drifting pink plum-blossom petals at Set 5 (Spring Courtyard, s22..s24)
for sp, p0, spd, ph in SP_PETALS:
    for fr in range(SH['s22'][0], SH['s24'][1] + 2, 18):
        t = fr / FPS
        dx = 0.65 * math.sin(t * 0.90 * spd + ph)
        dz = ((p0.z - t * 0.30 * spd) % 4.4) + 0.3
        key(sp, 'location', fr, Vector((p0.x + dx, p0.y, dz)), 'LINEAR')

# ==============================================================================
# 2. BEAM VISIBILITY SWAPS
# ==============================================================================
key(nr_beam, 'hide_render', 0, True)
for sname in ('s04', 's05', 's28'):
    a, b = SH[sname]
    key(nr_beam, 'hide_render', a, False)
    key(nr_beam, 'hide_render', b, True)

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

# --- PART I: THE MYSTERIOUS BLUE MARK (s01..s07) ---

# s01: "Have you ever seen a blue birthmark on a baby?" (Set 1 Warm Hanok Nursery)
a, b = SH['s01']
hide_all_actors(a)
A_MAIN.place(a, (NX, 1.25, 0.08), 'baby_blue_mark', scale=1.18)
A_MAIN.breathe(a, b, (NX, 1.25, 0.08), scale=1.18, bob=0.04, sway_deg=1.4, period=26)
cam_shot('s01', (NX - 0.65, -4.3, 1.55), (NX, 1.25, 1.20), (NX + 0.45, -3.3, 1.38), (NX, 1.25, 1.15), lens0=38, lens1=45)

# s02: "Doctors call it a harmless Mongolian spot." (Set 1 — friendly pediatrician & baby)
a, b = SH['s02']
hide_all_actors(a)
A_SEC.place(a, (NX - 0.58, 1.15, 0.08), 'doctor_explaining', scale=1.06)
A_SEC.breathe(a, b, (NX - 0.58, 1.15, 0.08), scale=1.06, bob=0.04, sway_deg=1.6, period=24)
A_MAIN.place(a, (NX + 0.68, 1.45, 0.08), 'baby_blue_mark', scale=0.98)
A_MAIN.breathe(a, b, (NX + 0.68, 1.45, 0.08), scale=0.98, bob=0.03, sway_deg=1.2, period=28)
cam_shot('s02', (NX + 0.55, -4.4, 1.55), (NX, 1.3, 1.32), (NX - 0.45, -3.6, 1.48), (NX, 1.3, 1.30), lens0=37, lens1=42)

# s03: "But Korean folklore has a much sweeter explanation." (Set 1 — warm family & glowing baby)
a, b = SH['s03']
hide_all_actors(a)
A_SEC.place(a, (NX, 1.25, 0.08), 'family_happy_baby', scale=1.14)
A_SEC.breathe(a, b, (NX, 1.25, 0.08), scale=1.14, bob=0.04, sway_deg=1.5, period=26)
cam_shot('s03', (NX - 0.75, -4.4, 1.58), (NX, 1.25, 1.38), (NX + 0.65, -3.5, 1.48), (NX, 1.25, 1.35), lens0=37, lens1=43)

# s04: "It's actually the handprint of a goddess." (Set 1 — luminous glowing golden-blue goddess handprint!)
a, b = SH['s04']
hide_all_actors(a)
A_MAIN.place(a, (NX, 1.15, 0.12), 'goddess_handprint', scale=1.20)
A_MAIN.breathe(a, b, (NX, 1.15, 0.12), scale=1.20, bob=0.06, sway_deg=1.5, period=24, drift=(0.0, -0.08, 0.08))
cam_shot('s04', (NX + 0.55, -4.2, 1.42), (NX, 1.15, 1.38), (NX - 0.55, -3.1, 1.52), (NX, 1.15, 1.44), lens0=38, lens1=46)

# s05: "Meet Samsin Halmoni, the Goddess of Childbirth." (Set 1 — grand hero reveal under 삼신할머니 · SAMSIN!)
a, b = SH['s05']
hide_all_actors(a)
A_MAIN.place(a, (NX, 1.15, 0.08), 'samsin_reveal', scale=1.22)
A_MAIN.breathe(a, b, (NX, 1.15, 0.08), scale=1.22, bob=0.06, sway_deg=1.6, period=26, drift=(0.0, -0.08, 0.06))
cam_shot('s05', (NX - 0.75, -4.6, 1.42), (NX, 1.2, 1.52), (NX + 0.65, -3.5, 1.68), (NX, 1.2, 1.58), lens0=37, lens1=44)

# s06: "She is often depicted as three wise grandmothers." (Set 2 — Celestial Cloud Sanctuary Trio!)
a, b = SH['s06']
hide_all_actors(a)
A_MAIN.place(a, (CX, 1.25, 0.10), 'three_grandmothers', scale=1.20)
A_MAIN.breathe(a, b, (CX, 1.25, 0.10), scale=1.20, bob=0.06, sway_deg=1.4, period=28, drift=(0.0, 0.0, 0.08))
cam_shot('s06', (CX + 0.95, -5.0, 1.55), (CX, 1.3, 1.52), (CX - 0.85, -4.0, 1.72), (CX, 1.3, 1.58), lens0=35, lens1=41)

# s07: "And she's the reason babies finally enter the world." (Set 2 — Samsin welcoming glowing newborn!)
a, b = SH['s07']
hide_all_actors(a)
A_MAIN.place(a, (CX, 1.15, 0.12), 'baby_first_breath', scale=1.18)
A_MAIN.breathe(a, b, (CX, 1.15, 0.12), scale=1.18, bob=0.07, sway_deg=1.6, period=24, drift=(0.0, -0.06, 0.10))
cam_shot('s07', (CX - 0.65, -4.3, 1.45), (CX, 1.15, 1.42), (CX + 0.65, -3.4, 1.58), (CX, 1.15, 1.48), lens0=38, lens1=44)

# --- PART II: THE GENTLE PUSH (s08..s14) ---

# s08: "Legend says every baby is cozy in the womb." (Set 2 — sleeping baby inside rosy cloud cocoon!)
a, b = SH['s08']
hide_all_actors(a)
A_MAIN.place(a, (CX, 1.25, 0.15), 'baby_cozy_womb', scale=1.20)
A_MAIN.breathe(a, b, (CX, 1.25, 0.15), scale=1.20, bob=0.06, sway_deg=1.4, period=30)
cam_shot('s08', (CX + 0.75, -4.5, 1.52), (CX, 1.25, 1.38), (CX - 0.65, -3.6, 1.48), (CX, 1.25, 1.36), lens0=37, lens1=43)

# s09: "When it's time to be born, they hesitate." (Set 2 — shy stubborn baby hesitating inside cloud)
a, b = SH['s09']
hide_all_actors(a)
A_MAIN.place(a, (CX, 1.25, 0.15), 'baby_hesitating', scale=1.18)
A_MAIN.breathe(a, b, (CX, 1.25, 0.15), scale=1.18, bob=0.04, sway_deg=2.4, period=18)
cam_shot('s09', (CX - 0.55, -4.2, 1.48), (CX, 1.25, 1.35), (CX + 0.55, -3.3, 1.42), (CX, 1.25, 1.34), lens0=38, lens1=44)

# s10: "They don't want to leave their safe, warm home." (Set 2 — close-up cozy cloud cocoon hug)
a, b = SH['s10']
hide_all_actors(a)
A_MAIN.place(a, (CX, 1.15, 0.15), 'baby_cozy_womb', scale=1.22)
A_MAIN.breathe(a, b, (CX, 1.15, 0.15), scale=1.22, bob=0.05, sway_deg=1.4, period=28)
cam_shot('s10', (CX + 0.55, -4.0, 1.42), (CX, 1.15, 1.34), (CX - 0.45, -3.2, 1.48), (CX, 1.15, 1.38), lens0=39, lens1=46)

# s11: "That's when Samsin Halmoni steps in to help." (Set 2 — Samsin stepping kindly beside hesitating baby!)
a, b = SH['s11']
hide_all_actors(a)
A_MAIN.place(a, (CX - 0.62, 1.25, 0.10), 'samsin_reveal', scale=1.08)
A_MAIN.breathe(a, b, (CX - 0.62, 1.25, 0.10), scale=1.08, bob=0.05, sway_deg=1.5, period=26, drift=(0.18, 0.0, 0.0))
A_SEC.place(a, (CX + 0.68, 1.35, 0.12), 'baby_hesitating', scale=1.00)
A_SEC.breathe(a, b, (CX + 0.68, 1.35, 0.12), scale=1.00, bob=0.04, sway_deg=2.0, period=22)
cam_shot('s11', (CX - 0.75, -4.6, 1.55), (CX, 1.3, 1.42), (CX + 0.65, -3.8, 1.50), (CX, 1.3, 1.40), lens0=36, lens1=42)

# s12: "She gives the stubborn baby a gentle spank." (Set 2 — playful glowing loving pat!)
a, b = SH['s12']
hide_all_actors(a)
A_MAIN.place(a, (CX - 0.55, 1.15, 0.10), 'samsin_gentle_spank', scale=1.10)
A_MAIN.breathe(a, b, (CX - 0.55, 1.15, 0.10), scale=1.10, bob=0.06, sway_deg=2.8, period=16, drift=(0.15, 0.0, 0.0))
A_SEC.place(a, (CX + 0.72, 1.25, 0.12), 'baby_hesitating', scale=0.98)
A_SEC.breathe(a, b, (CX + 0.72, 1.25, 0.12), scale=0.98, bob=0.07, sway_deg=3.0, period=14, drift=(0.25, 0.0, 0.05))
cam_shot('s12', (CX + 0.55, -4.3, 1.48), (CX + 0.05, 1.2, 1.38), (CX - 0.45, -3.5, 1.46), (CX + 0.05, 1.2, 1.38), lens0=38, lens1=44)

# s13: "Pushing them out to take their first breath." (Set 2 — joyful radiant newborn taking first breath!)
a, b = SH['s13']
hide_all_actors(a)
A_MAIN.place(a, (CX, 1.15, 0.14), 'baby_first_breath', scale=1.22)
A_MAIN.breathe(a, b, (CX, 1.15, 0.14), scale=1.22, bob=0.08, sway_deg=1.8, period=22, drift=(0.0, -0.10, 0.12))
cam_shot('s13', (CX - 0.55, -4.1, 1.38), (CX, 1.15, 1.38), (CX + 0.55, -3.2, 1.56), (CX, 1.15, 1.46), lens0=38, lens1=45)

# s14: "Her loving slap leaves behind that famous blue bruise." (Set 2 — glowing blue Mongolian spot & golden handprint!)
a, b = SH['s14']
hide_all_actors(a)
A_MAIN.place(a, (CX - 0.58, 1.25, 0.12), 'goddess_handprint', scale=1.04)
A_MAIN.breathe(a, b, (CX - 0.58, 1.25, 0.12), scale=1.04, bob=0.06, sway_deg=1.4, period=26)
A_SEC.place(a, (CX + 0.65, 1.25, 0.10), 'baby_blue_mark', scale=1.06)
A_SEC.breathe(a, b, (CX + 0.65, 1.25, 0.10), scale=1.06, bob=0.04, sway_deg=1.2, period=26)
cam_shot('s14', (CX + 0.65, -4.4, 1.48), (CX, 1.25, 1.32), (CX - 0.55, -3.6, 1.44), (CX + 0.05, 1.25, 1.30), lens0=37, lens1=43)

# --- PART III: THE FIRST GUARDIAN (s15..s21) ---

# s15: "Her job doesn't end in the delivery room." (Set 1 — warm nursery, Samsin watching over cradle)
a, b = SH['s15']
hide_all_actors(a)
A_MAIN.place(a, (NX, 1.25, 0.08), 'samsin_guardian_cradle', scale=1.16)
A_MAIN.breathe(a, b, (NX, 1.25, 0.08), scale=1.16, bob=0.04, sway_deg=1.5, period=26)
cam_shot('s15', (NX - 0.65, -4.4, 1.55), (NX, 1.25, 1.38), (NX + 0.55, -3.6, 1.48), (NX, 1.25, 1.35), lens0=37, lens1=43)

# s16: "She stays by the newborn's side as a guardian." (Set 1 — close loving guardian glow!)
a, b = SH['s16']
hide_all_actors(a)
A_MAIN.place(a, (NX, 1.15, 0.08), 'samsin_guardian_cradle', scale=1.20)
A_MAIN.breathe(a, b, (NX, 1.15, 0.08), scale=1.20, bob=0.05, sway_deg=1.4, period=28)
cam_shot('s16', (NX + 0.55, -4.1, 1.48), (NX, 1.15, 1.36), (NX - 0.45, -3.2, 1.44), (NX, 1.15, 1.34), lens0=38, lens1=45)

# s17: "Protecting them from evil spirits and childhood illness." (Set 3 — Moonlit Courtyard golden barrier!)
a, b = SH['s17']
hide_all_actors(a)
A_MAIN.place(a, (WX - 0.52, 1.25, 0.0), 'samsin_protective_ward', scale=1.10)
A_MAIN.breathe(a, b, (WX - 0.52, 1.25, 0.0), scale=1.10, bob=0.05, sway_deg=1.4, period=24)
A_SEC.place(a, (WX + 0.78, 1.65, 0.0), 'evil_spirit_shadows', scale=1.02)
A_SEC.breathe(a, b, (WX + 0.78, 1.65, 0.0), scale=1.02, bob=0.06, sway_deg=2.6, period=18, drift=(0.45, 0.35, 0.0))
cam_shot('s17', (WX - 0.75, -4.8, 1.62), (WX, 1.4, 1.40), (WX + 0.65, -3.9, 1.52), (WX, 1.4, 1.38), lens0=36, lens1=42)

# s18: "To thank her, Korean families hold sacred rituals." (Set 4 — Samsin-sang Ritual Hall family bow!)
a, b = SH['s18']
hide_all_actors(a)
A_SEC.place(a, (RX - 0.58, 1.25, 0.0), 'family_ritual_bow', scale=1.04)
A_SEC.breathe(a, b, (RX - 0.58, 1.25, 0.0), scale=1.04, bob=0.03, sway_deg=1.4, period=28)
A_MAIN.place(a, (RX + 0.72, 1.55, 0.05), 'samsin_blessing_hands', scale=1.06)
A_MAIN.breathe(a, b, (RX + 0.72, 1.55, 0.05), scale=1.06, bob=0.05, sway_deg=1.4, period=26)
cam_shot('s18', (RX + 0.75, -4.6, 1.58), (RX, 1.4, 1.40), (RX - 0.65, -3.8, 1.50), (RX, 1.4, 1.38), lens0=36, lens1=42)

# s19: "They set a table with white rice and water." (Set 4 — hero close-up Samsin-sang soban table!)
a, b = SH['s19']
hide_all_actors(a)
A_MAIN.place(a, (RX, 1.15, 0.0), 'samsin_rice_water_table', scale=1.20)
A_MAIN.breathe(a, b, (RX, 1.15, 0.0), scale=1.20, bob=0.03, sway_deg=1.2, period=28)
cam_shot('s19', (RX - 0.55, -4.1, 1.45), (RX, 1.15, 1.18), (RX + 0.55, -3.2, 1.36), (RX, 1.15, 1.15), lens0=38, lens1=46)

# s20: "And a steaming bowl of nutritious seaweed soup." (Set 4 — hero steaming brass bowl of miyeokguk!)
a, b = SH['s20']
hide_all_actors(a)
A_MAIN.place(a, (RX, 1.15, 0.0), 'seaweed_soup_hero', scale=1.22)
A_MAIN.breathe(a, b, (RX, 1.15, 0.0), scale=1.22, bob=0.04, sway_deg=1.2, period=28)
cam_shot('s20', (RX + 0.55, -4.0, 1.44), (RX, 1.15, 1.22), (RX - 0.45, -3.1, 1.38), (RX, 1.15, 1.20), lens0=39, lens1=46)

# s21: "Praying she keeps the little one healthy and strong." (Set 4 — joyful grateful family holding baby!)
a, b = SH['s21']
hide_all_actors(a)
A_SEC.place(a, (RX, 1.25, 0.0), 'family_happy_baby', scale=1.16)
A_SEC.breathe(a, b, (RX, 1.25, 0.0), scale=1.16, bob=0.04, sway_deg=1.5, period=26)
cam_shot('s21', (RX - 0.65, -4.3, 1.52), (RX, 1.25, 1.36), (RX + 0.55, -3.5, 1.46), (RX, 1.25, 1.34), lens0=37, lens1=43)

# --- PART IV: A FADING BLESSING (s22..s28) ---

# s22: "As the child grows, the blue mark slowly fades." (Set 5 — Spring Courtyard, softly fading blue mark)
a, b = SH['s22']
hide_all_actors(a)
A_MAIN.place(a, (SX, 1.25, 0.0), 'baby_fading_mark', scale=1.18)
A_MAIN.breathe(a, b, (SX, 1.25, 0.0), scale=1.18, bob=0.04, sway_deg=1.4, period=28)
cam_shot('s22', (SX + 0.75, -4.5, 1.55), (SX, 1.25, 1.22), (SX - 0.65, -3.6, 1.42), (SX, 1.25, 1.18), lens0=37, lens1=43)

# s23: "Folklore says Samsin Halmoni watches until age seven." (Set 5 — joyful 7-year-old waving & smiling Samsin!)
a, b = SH['s23']
hide_all_actors(a)
A_SEC.place(a, (SX - 0.58, 1.25, 0.0), 'child_growing_seven', scale=1.08)
A_SEC.breathe(a, b, (SX - 0.58, 1.25, 0.0), scale=1.08, bob=0.07, sway_deg=2.4, period=18)
A_MAIN.place(a, (SX + 0.68, 1.55, 0.05), 'samsin_blessing_hands', scale=1.08)
A_MAIN.breathe(a, b, (SX + 0.68, 1.55, 0.05), scale=1.08, bob=0.05, sway_deg=1.4, period=26)
cam_shot('s23', (SX - 0.85, -4.8, 1.60), (SX, 1.4, 1.42), (SX + 0.75, -3.9, 1.52), (SX, 1.4, 1.40), lens0=36, lens1=42)

# s24: "Once the child is strong, she quietly moves on." (Set 5 — gentle farewell wave rising softly into spring light!)
a, b = SH['s24']
hide_all_actors(a)
A_MAIN.place(a, (SX, 1.25, 0.08), 'samsin_farewell_wave', scale=1.18)
A_MAIN.breathe(a, b, (SX, 1.25, 0.08), scale=1.18, bob=0.06, sway_deg=1.6, period=28, drift=(0.25, 0.40, 0.35))
cam_shot('s24', (SX + 0.75, -4.6, 1.55), (SX, 1.3, 1.48), (SX - 0.65, -4.0, 1.78), (SX + 0.10, 1.4, 1.65), lens0=36, lens1=41)

# s25: "Even today, new mothers still eat seaweed soup." (Set 4 — modern Korean mother enjoying miyeokguk!)
a, b = SH['s25']
hide_all_actors(a)
A_SEC.place(a, (RX, 1.15, 0.0), 'modern_mom_seaweed_soup', scale=1.16)
A_SEC.breathe(a, b, (RX, 1.15, 0.0), scale=1.16, bob=0.04, sway_deg=1.5, period=26)
cam_shot('s25', (RX - 0.65, -4.2, 1.50), (RX, 1.15, 1.36), (RX + 0.55, -3.4, 1.45), (RX, 1.15, 1.34), lens0=38, lens1=44)

# s26: "A quiet nod to the grandmother who brought them here." (Set 4 — mother & smiling grandmother spirit!)
a, b = SH['s26']
hide_all_actors(a)
A_SEC.place(a, (RX - 0.58, 1.15, 0.0), 'modern_mom_seaweed_soup', scale=1.04)
A_SEC.breathe(a, b, (RX - 0.58, 1.15, 0.0), scale=1.04, bob=0.04, sway_deg=1.4, period=26)
A_MAIN.place(a, (RX + 0.68, 1.45, 0.05), 'samsin_reveal', scale=1.06)
A_MAIN.breathe(a, b, (RX + 0.68, 1.45, 0.05), scale=1.06, bob=0.05, sway_deg=1.4, period=28)
cam_shot('s26', (RX + 0.75, -4.5, 1.55), (RX, 1.3, 1.38), (RX - 0.65, -3.7, 1.48), (RX, 1.3, 1.36), lens0=37, lens1=42)

# s27: "So that little blue mark isn't just a birthmark." (Set 1 — warm glowing close-up on baby's blue blessing!)
a, b = SH['s27']
hide_all_actors(a)
A_MAIN.place(a, (NX, 1.15, 0.08), 'baby_blue_mark', scale=1.20)
A_MAIN.breathe(a, b, (NX, 1.15, 0.08), scale=1.20, bob=0.04, sway_deg=1.2, period=28)
cam_shot('s27', (NX - 0.55, -4.1, 1.48), (NX, 1.15, 1.18), (NX + 0.55, -3.2, 1.38), (NX, 1.15, 1.16), lens0=38, lens1=45)

# s28: "It's a goddess's very first welcome to the world." (Set 1 — radiant golden nursery finale!)
a, b = SH['s28']
hide_all_actors(a)
A_MAIN.place(a, (NX - 0.58, 1.25, 0.08), 'baby_welcome_finale', scale=1.06)
A_MAIN.breathe(a, b, (NX - 0.58, 1.25, 0.08), scale=1.06, bob=0.06, sway_deg=1.4, period=26)
A_SEC.place(a, (NX + 0.65, 1.35, 0.08), 'samsin_reveal', scale=1.08)
A_SEC.breathe(a, b, (NX + 0.65, 1.35, 0.08), scale=1.08, bob=0.05, sway_deg=1.5, period=28)
cam_shot('s28', (NX - 0.45, -4.2, 1.48), (NX, 1.3, 1.40), (NX + 0.45, -5.0, 1.72), (NX, 1.3, 1.44), lens0=38, lens1=34)
