"""Per-shot choreography, continuous living background animations, tropical golden lighting,
and 28 smoothly moving cameras for Mae Phosop — Thai & Lao Rice Goddess (exec'd inside build_scene.py).
Every shot keeps moving through the inter-sentence pause so no frame ever feels frozen.
"""


def hide_all_actors(f):
    for ac in ALL_ACTORS:
        ac.hide(f)


# ==============================================================================
# 1. CONTINUOUS LIVING BACKGROUND ANIMATIONS (entire 97.34s timeline)
# ==============================================================================
# Sway Thai Lanna silk lanterns smoothly
for piv, phase, amp_deg in SWING_LANTERNS:
    for fr in range(0, END + 1, 24):
        ang = math.radians(amp_deg) * math.sin(fr * 0.065 + phase)
        key(piv, 'rotation_euler', fr, Vector((ang * 0.35, ang, 0)), 'BEZIER')

# Sway tropical coconut palm crowns in warm breeze
for piv, phase, amp_deg in SWAY_PALMS:
    for fr in range(0, END + 1, 28):
        ang = math.radians(amp_deg) * math.sin(fr * 0.055 + phase)
        key(piv, 'rotation_euler', fr, Vector((ang * 0.35, ang, ang * 0.2)), 'BEZIER')

# Sway lush rice clumps gently across the fields!
for piv, phase, amp_deg in SWAY_STALKS:
    for fr in range(0, END + 1, 20):
        ang = math.radians(amp_deg) * math.sin(fr * 0.075 + phase)
        key(piv, 'rotation_euler', fr, Vector((ang * 0.3, ang, 0)), 'BEZIER')

# Floating golden pollen & fireflies at Set 1 (Paddy Sala) & Set 5 (Warm Thai Home)
for pool in (PD_SPARKS, HM_SPARKS):
    for sp, p0, spd, ph in pool:
        for fr in range(0, END + 1, 22):
            t = fr / FPS
            dx = 0.50 * math.sin(t * 0.85 * spd + ph)
            dz = ((p0.z + t * 0.30 * spd) % 4.0) + 0.3
            key(sp, 'location', fr, Vector((p0.x + dx, p0.y, dz)), 'LINEAR')

# Low drought dust mist drifting across Set 4 (Barren Field)
for ob, p0, spd, ph in DR_MIST:
    for fr in range(0, END + 1, 24):
        t = fr / FPS
        dx = 0.90 * math.sin(t * 0.60 * spd + ph)
        key(ob, 'location', fr, Vector((p0.x + dx, p0.y, p0.z)), 'BEZIER')

# ==============================================================================
# 2. BEAM VISIBILITY SWAPS
# ==============================================================================
key(pd_beam, 'hide_render', 0, True)
for sname in ('s02', 's03', 's05', 's28'):
    a, b = SH[sname]
    key(pd_beam, 'hide_render', a, False)
    key(pd_beam, 'hide_render', b, True)

key(hm_beam, 'hide_render', 0, True)
for sname in ('s20', 's26', 's27'):
    a, b = SH[sname]
    key(hm_beam, 'hide_render', a, False)
    key(hm_beam, 'hide_render', b, True)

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

# --- PART I: THE SOUL OF RICE (s01..s07) ---

# s01: "Across Thailand and Laos, rice is sacred." (Set 1 Golden Paddy Terraces & Thai Sala)
a, b = SH['s01']
hide_all_actors(a)
A_MAIN.place(a, (PX, 1.45, 0.08), 'rice_bundle_hero', scale=1.12)
A_MAIN.breathe(a, b, (PX, 1.45, 0.08), scale=1.12, bob=0.05, sway_deg=1.6, period=26)
cam_shot('s01', (PX - 1.15, -5.6, 1.85), (PX, 1.8, 1.55), (PX + 0.95, -4.5, 1.70), (PX, 1.6, 1.52), lens0=35, lens1=41)

# s02: "It's not just food—it has a soul." (Set 1 — luminous glowing soul rising above golden rice bowl!)
a, b = SH['s02']
hide_all_actors(a)
A_MAIN.place(a, (PX, 1.25, 0.08), 'sacred_rice_soul', scale=1.18)
A_MAIN.breathe(a, b, (PX, 1.25, 0.08), scale=1.18, bob=0.06, sway_deg=1.4, period=24, drift=(0.0, -0.06, 0.08))
cam_shot('s02', (PX + 0.65, -4.4, 1.48), (PX, 1.25, 1.38), (PX - 0.55, -3.4, 1.62), (PX, 1.25, 1.48), lens0=38, lens1=45)

# s03: "Meet Mae Phosop, the ancient Rice Goddess." (Set 1 — radiant hero reveal under แม่โพสพ · MAE PHOSOP!)
a, b = SH['s03']
hide_all_actors(a)
A_MAIN.place(a, (PX, 1.25, 0.08), 'maephosop_reveal', scale=1.22)
A_MAIN.breathe(a, b, (PX, 1.25, 0.08), scale=1.22, bob=0.06, sway_deg=1.6, period=26, drift=(0.0, -0.08, 0.08))
cam_shot('s03', (PX - 0.85, -4.9, 1.38), (PX, 1.3, 1.56), (PX + 0.75, -3.8, 1.75), (PX, 1.3, 1.62), lens0=36, lens1=43)

# s04: "She is older than Buddhism in the region." (Set 2 — misty ancient Golden Stupa & Lotus Sanctuary!)
a, b = SH['s04']
hide_all_actors(a)
A_MAIN.place(a, (TX, 1.35, 0.25), 'maephosop_ancient', scale=1.18)
A_MAIN.breathe(a, b, (TX, 1.35, 0.25), scale=1.18, bob=0.07, sway_deg=1.5, period=28, drift=(0.0, 0.0, 0.10))
cam_shot('s04', (TX + 1.05, -5.2, 1.65), (TX, 1.6, 1.62), (TX - 0.95, -4.2, 1.85), (TX, 1.5, 1.68), lens0=35, lens1=41)

# s05: "Depicted as a graceful woman in golden silk." (Set 1 — close shimmering silk showcase!)
a, b = SH['s05']
hide_all_actors(a)
A_MAIN.place(a, (PX, 1.15, 0.08), 'maephosop_silk_grace', scale=1.20)
A_MAIN.breathe(a, b, (PX, 1.15, 0.08), scale=1.20, bob=0.05, sway_deg=1.8, period=26)
cam_shot('s05', (PX + 0.65, -4.2, 1.48), (PX, 1.15, 1.48), (PX - 0.55, -3.3, 1.62), (PX, 1.15, 1.54), lens0=38, lens1=45)

# s06: "Holding a bundle of freshly harvested grain." (Set 1 — glowing golden rice sheaf close-up!)
a, b = SH['s06']
hide_all_actors(a)
A_MAIN.place(a, (PX, 1.15, 0.08), 'rice_bundle_hero', scale=1.20)
A_MAIN.breathe(a, b, (PX, 1.15, 0.08), scale=1.20, bob=0.05, sway_deg=2.0, period=24)
cam_shot('s06', (PX - 0.55, -4.1, 1.42), (PX, 1.15, 1.32), (PX + 0.55, -3.2, 1.50), (PX, 1.15, 1.36), lens0=38, lens1=45)

# s07: "And farmers treat her like a pregnant mother." (Set 1 — gentle pregnant Mae Phosop & respectful farmers!)
a, b = SH['s07']
hide_all_actors(a)
A_MAIN.place(a, (PX - 0.62, 1.35, 0.08), 'maephosop_pregnant', scale=1.08)
A_MAIN.breathe(a, b, (PX - 0.62, 1.35, 0.08), scale=1.08, bob=0.05, sway_deg=1.5, period=28)
A_SEC.place(a, (PX + 0.72, 1.45, 0.08), 'farmers_bringing_gifts', scale=1.02)
A_SEC.breathe(a, b, (PX + 0.72, 1.45, 0.08), scale=1.02, bob=0.04, sway_deg=1.5, period=26)
cam_shot('s07', (PX + 0.75, -4.7, 1.58), (PX, 1.4, 1.42), (PX - 0.65, -3.9, 1.52), (PX, 1.4, 1.40), lens0=36, lens1=42)

# --- PART II: PAMPERING THE GODDESS (s08..s14) ---

# s08: "When rice stalks swell with new grain..." (Set 3 — emerald rice field swelling golden grain!)
a, b = SH['s08']
hide_all_actors(a)
A_MAIN.place(a, (AX, 1.35, 0.14), 'swollen_rice_stalks', scale=1.18)
A_MAIN.breathe(a, b, (AX, 1.35, 0.14), scale=1.18, bob=0.04, sway_deg=2.4, period=22)
cam_shot('s08', (AX - 0.85, -4.6, 1.60), (AX, 1.4, 1.35), (AX + 0.65, -3.6, 1.45), (AX, 1.35, 1.32), lens0=36, lens1=43)

# s09: "Locals believe Mae Phosop is expecting a child." (Set 3 — glowing expectant Mae Phosop in blooming field!)
a, b = SH['s09']
hide_all_actors(a)
A_MAIN.place(a, (AX, 1.25, 0.14), 'maephosop_pregnant', scale=1.20)
A_MAIN.breathe(a, b, (AX, 1.25, 0.14), scale=1.20, bob=0.06, sway_deg=1.5, period=26, drift=(0.0, 0.0, 0.08))
cam_shot('s09', (AX + 0.75, -4.5, 1.48), (AX, 1.3, 1.48), (AX - 0.65, -3.5, 1.62), (AX, 1.3, 1.54), lens0=37, lens1=44)

# s10: "Just like any mother, she has cravings." (Set 3 — Mae Phosop beside glowing sour fruit craving tray!)
a, b = SH['s10']
hide_all_actors(a)
A_MAIN.place(a, (AX - 0.58, 1.35, 0.14), 'maephosop_pregnant', scale=1.06)
A_MAIN.breathe(a, b, (AX - 0.58, 1.35, 0.14), scale=1.06, bob=0.05, sway_deg=1.6, period=26)
A_SEC.place(a, (AX + 0.72, 1.25, 0.14), 'sour_fruits_offering', scale=0.98)
A_SEC.breathe(a, b, (AX + 0.72, 1.25, 0.14), scale=0.98, bob=0.03, sway_deg=1.2, period=28)
cam_shot('s10', (AX - 0.65, -4.5, 1.52), (AX, 1.3, 1.36), (AX + 0.65, -3.8, 1.45), (AX + 0.10, 1.3, 1.34), lens0=37, lens1=42)

# s11: "So farmers bring gifts straight to the fields." (Set 3 — cheerful farmers arriving with gift baskets!)
a, b = SH['s11']
hide_all_actors(a)
A_SEC.place(a, (AX, 1.35, 0.14), 'farmers_bringing_gifts', scale=1.14)
A_SEC.breathe(a, b, (AX, 1.35, 0.14), scale=1.14, bob=0.06, sway_deg=2.0, period=20, drift=(0.25, -0.10, 0.0))
cam_shot('s11', (AX - 0.75, -4.6, 1.62), (AX, 1.35, 1.38), (AX + 0.65, -3.7, 1.52), (AX + 0.15, 1.35, 1.35), lens0=36, lens1=42)

# s12: "They offer sour fruits like tamarind and oranges." (Set 3 — hero close-up on golden phan with tamarind & oranges!)
a, b = SH['s12']
hide_all_actors(a)
A_MAIN.place(a, (AX, 1.15, 0.14), 'sour_fruits_offering', scale=1.22)
A_MAIN.breathe(a, b, (AX, 1.15, 0.14), scale=1.22, bob=0.03, sway_deg=1.2, period=28)
cam_shot('s12', (AX + 0.55, -4.0, 1.45), (AX, 1.15, 1.18), (AX - 0.55, -3.1, 1.35), (AX, 1.15, 1.15), lens0=39, lens1=46)

# s13: "They even lay out mirrors, combs, and perfume." (Set 3 — close-up golden vanity mirror, comb & lotus perfume!)
a, b = SH['s13']
hide_all_actors(a)
A_MAIN.place(a, (AX, 1.15, 0.14), 'vanity_gifts_offering', scale=1.22)
A_MAIN.breathe(a, b, (AX, 1.15, 0.14), scale=1.22, bob=0.03, sway_deg=1.2, period=28)
cam_shot('s13', (AX - 0.55, -4.0, 1.45), (AX, 1.15, 1.20), (AX + 0.55, -3.1, 1.38), (AX, 1.15, 1.18), lens0=39, lens1=46)

# s14: "All to keep the goddess happy and calm." (Set 3 — smiling radiant Mae Phosop enjoying offerings!)
a, b = SH['s14']
hide_all_actors(a)
A_MAIN.place(a, (AX, 1.25, 0.14), 'maephosop_blessing_home', scale=1.20)
A_MAIN.breathe(a, b, (AX, 1.25, 0.14), scale=1.20, bob=0.06, sway_deg=1.6, period=26, drift=(0.0, 0.0, 0.08))
cam_shot('s14', (AX + 0.65, -4.4, 1.45), (AX, 1.25, 1.48), (AX - 0.65, -3.5, 1.62), (AX, 1.25, 1.54), lens0=38, lens1=44)

# --- PART III: A FRAGILE SPIRIT (s15..s21) ---

# s15: "Because Mae Phosop is famously gentle and shy." (Set 2 — serene twilight lotus pond, shy blushing goddess)
a, b = SH['s15']
hide_all_actors(a)
A_MAIN.place(a, (TX, 1.25, 0.25), 'maephosop_shy', scale=1.18)
A_MAIN.breathe(a, b, (TX, 1.25, 0.25), scale=1.18, bob=0.04, sway_deg=1.8, period=28)
cam_shot('s15', (TX - 0.85, -4.7, 1.62), (TX, 1.3, 1.55), (TX + 0.75, -3.8, 1.58), (TX, 1.3, 1.52), lens0=37, lens1=43)

# s16: "Loud noises or anger can scare her away." (Set 4 — angry shouting farmer scaring Mae Phosop away!)
a, b = SH['s16']
hide_all_actors(a)
A_SEC.place(a, (DX - 0.62, 1.15, 0.0), 'angry_shouting_farmer', scale=1.06)
A_SEC.breathe(a, b, (DX - 0.62, 1.15, 0.0), scale=1.06, bob=0.08, sway_deg=3.6, period=12)
A_MAIN.place(a, (DX + 0.62, 1.35, 0.05), 'maephosop_fleeing', scale=1.04)
A_MAIN.breathe(a, b, (DX + 0.62, 1.35, 0.05), scale=1.04, bob=0.06, sway_deg=2.6, period=16, drift=(0.55, 0.35, 0.15))
cam_shot('s16', (DX - 0.55, -4.5, 1.55), (DX, 1.25, 1.35), (DX + 0.65, -3.7, 1.52), (DX + 0.15, 1.3, 1.38), lens0=37, lens1=43)

# s17: "If she flees, the entire harvest fails." (Set 4 — barren cracked field with withered stalks & empty basket)
a, b = SH['s17']
hide_all_actors(a)
A_MAIN.place(a, (DX, 1.25, 0.0), 'withered_harvest_fail', scale=1.18)
A_MAIN.breathe(a, b, (DX, 1.25, 0.0), scale=1.18, bob=0.03, sway_deg=1.6, period=28)
cam_shot('s17', (DX + 0.75, -4.5, 1.62), (DX, 1.25, 1.22), (DX - 0.65, -3.6, 1.42), (DX, 1.25, 1.16), lens0=37, lens1=44)

# s18: "Before cutting a single stalk, farmers apologize." (Set 3 — humble farmer holding lowered sickle & bowing in wai)
a, b = SH['s18']
hide_all_actors(a)
A_SEC.place(a, (AX - 0.58, 1.25, 0.14), 'farmer_apologize_harvest', scale=1.08)
A_SEC.breathe(a, b, (AX - 0.58, 1.25, 0.14), scale=1.08, bob=0.03, sway_deg=1.4, period=28)
A_MAIN.place(a, (AX + 0.68, 1.45, 0.14), 'swollen_rice_stalks', scale=1.02)
A_MAIN.breathe(a, b, (AX + 0.68, 1.45, 0.14), scale=1.02, bob=0.03, sway_deg=2.0, period=24)
cam_shot('s18', (AX - 0.65, -4.5, 1.55), (AX, 1.35, 1.38), (AX + 0.55, -3.7, 1.48), (AX, 1.35, 1.35), lens0=37, lens1=42)

# s19: "They whisper sweet words to invite her home." (Set 3 — farmers whispering gently in wai beside goddess)
a, b = SH['s19']
hide_all_actors(a)
A_SEC.place(a, (AX - 0.62, 1.35, 0.14), 'farmer_whisper_invite', scale=1.04)
A_SEC.breathe(a, b, (AX - 0.62, 1.35, 0.14), scale=1.04, bob=0.03, sway_deg=1.4, period=28)
A_MAIN.place(a, (AX + 0.72, 1.45, 0.18), 'maephosop_blessing_home', scale=1.06)
A_MAIN.breathe(a, b, (AX + 0.72, 1.45, 0.18), scale=1.06, bob=0.05, sway_deg=1.5, period=26)
cam_shot('s19', (AX + 0.75, -4.6, 1.55), (AX, 1.4, 1.40), (AX - 0.55, -3.8, 1.50), (AX, 1.4, 1.38), lens0=36, lens1=42)

# s20: "Guiding her spirit safely into the barn." (Set 5 — glowing Mae Phosop welcomed into warm teak rice barn!)
a, b = SH['s20']
hide_all_actors(a)
A_MAIN.place(a, (HX, 1.25, 0.02), 'maephosop_blessing_home', scale=1.18)
A_MAIN.breathe(a, b, (HX, 1.25, 0.02), scale=1.18, bob=0.06, sway_deg=1.5, period=26, drift=(0.0, 0.15, 0.06))
cam_shot('s20', (HX - 0.65, -4.4, 1.50), (HX, 1.25, 1.46), (HX + 0.55, -3.5, 1.62), (HX, 1.3, 1.52), lens0=37, lens1=43)

# s21: "So the family won't starve next year." (Set 5 — overflowing rice sacks & golden sheaves in barn!)
a, b = SH['s21']
hide_all_actors(a)
A_MAIN.place(a, (HX, 1.25, 0.02), 'abundant_rice_barn', scale=1.18)
A_MAIN.breathe(a, b, (HX, 1.25, 0.02), scale=1.18, bob=0.03, sway_deg=1.4, period=28)
cam_shot('s21', (HX + 0.65, -4.3, 1.52), (HX, 1.25, 1.28), (HX - 0.55, -3.4, 1.42), (HX, 1.25, 1.25), lens0=38, lens1=44)

# --- PART IV: GRATITUDE IN EVERY GRAIN (s22..s28) ---

# s22: "Even today, her quiet legacy lives on." (Set 5 — warm Thai home, family & glowing spirit echo)
a, b = SH['s22']
hide_all_actors(a)
A_SEC.place(a, (HX - 0.58, 1.25, 0.02), 'family_wai_meal', scale=1.04)
A_SEC.breathe(a, b, (HX - 0.58, 1.25, 0.02), scale=1.04, bob=0.04, sway_deg=1.4, period=28)
A_EXT.place(a, (HX + 0.72, 1.55, 0.06), 'maephosop_blessing_home', scale=1.02)
A_EXT.breathe(a, b, (HX + 0.72, 1.55, 0.06), scale=1.02, bob=0.06, sway_deg=1.4, period=26)
cam_shot('s22', (HX - 0.75, -4.6, 1.58), (HX, 1.35, 1.38), (HX + 0.65, -3.8, 1.50), (HX, 1.35, 1.36), lens0=37, lens1=42)

# s23: "Children are taught never to waste rice." (Set 5 — mother offering bowl & child responding in respectful wai)
a, b = SH['s23']
hide_all_actors(a)
A_SEC.place(a, (HX, 1.25, 0.02), 'child_respect_rice', scale=1.14)
A_SEC.breathe(a, b, (HX, 1.25, 0.02), scale=1.14, bob=0.04, sway_deg=1.6, period=26)
cam_shot('s23', (HX + 0.65, -4.3, 1.50), (HX, 1.25, 1.32), (HX - 0.55, -3.4, 1.44), (HX, 1.25, 1.30), lens0=38, lens1=44)

# s24: "Stepping on a grain is a deep disrespect." (Set 5 — close-up on single glowing rice grain on teak floor!)
a, b = SH['s24']
hide_all_actors(a)
A_MAIN.place(a, (HX, 1.15, 0.02), 'single_grain_warning', scale=1.18)
A_MAIN.breathe(a, b, (HX, 1.15, 0.02), scale=1.18, bob=0.03, sway_deg=1.4, period=28)
cam_shot('s24', (HX - 0.55, -4.1, 1.48), (HX, 1.15, 1.20), (HX + 0.45, -3.1, 1.28), (HX, 1.15, 1.14), lens0=39, lens1=47)

# s25: "Some still press their palms together before eating." (Set 5 — family pressing palms in wai over rice bowl!)
a, b = SH['s25']
hide_all_actors(a)
A_SEC.place(a, (HX, 1.15, 0.02), 'family_wai_meal', scale=1.18)
A_SEC.breathe(a, b, (HX, 1.15, 0.02), scale=1.18, bob=0.04, sway_deg=1.5, period=28)
cam_shot('s25', (HX + 0.65, -4.2, 1.48), (HX, 1.15, 1.32), (HX - 0.55, -3.3, 1.42), (HX, 1.15, 1.30), lens0=38, lens1=44)

# s26: "Silently thanking the mother who feeds them." (Set 5 — serene glowing Mae Phosop smiling down in warm light!)
a, b = SH['s26']
hide_all_actors(a)
A_MAIN.place(a, (HX, 1.15, 0.04), 'maephosop_blessing_home', scale=1.20)
A_MAIN.breathe(a, b, (HX, 1.15, 0.04), scale=1.20, bob=0.06, sway_deg=1.5, period=26, drift=(0.0, 0.0, 0.08))
cam_shot('s26', (HX - 0.55, -4.2, 1.42), (HX, 1.15, 1.46), (HX + 0.55, -3.3, 1.58), (HX, 1.15, 1.52), lens0=38, lens1=45)

# s27: "A reminder that our daily meals are precious." (Set 5 — glowing steaming rice bowl cradled in grateful hands!)
a, b = SH['s27']
hide_all_actors(a)
A_MAIN.place(a, (HX, 1.15, 0.02), 'gratitude_rice_bowl', scale=1.20)
A_MAIN.breathe(a, b, (HX, 1.15, 0.02), scale=1.20, bob=0.04, sway_deg=1.2, period=28)
cam_shot('s27', (HX + 0.55, -4.1, 1.45), (HX, 1.15, 1.28), (HX - 0.45, -3.2, 1.40), (HX, 1.15, 1.26), lens0=39, lens1=46)

# s28: "And every single grain deserves our gratitude." (Set 1 — grand golden sunrise finale over Thai rice terraces!)
a, b = SH['s28']
hide_all_actors(a)
A_MAIN.place(a, (PX - 0.58, 1.25, 0.08), 'maephosop_reveal', scale=1.10)
A_MAIN.breathe(a, b, (PX - 0.58, 1.25, 0.08), scale=1.10, bob=0.06, sway_deg=1.5, period=26)
A_SEC.place(a, (PX + 0.68, 1.35, 0.08), 'family_wai_meal', scale=1.02)
A_SEC.breathe(a, b, (PX + 0.68, 1.35, 0.08), scale=1.02, bob=0.04, sway_deg=1.4, period=28)
cam_shot('s28', (PX - 0.45, -4.3, 1.50), (PX, 1.3, 1.42), (PX + 0.45, -5.2, 1.82), (PX, 1.3, 1.48), lens0=38, lens1=34)
