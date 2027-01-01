"""Per-shot choreography, continuous living ocean waves, rising underwater bubbles, storm lightning,
and 28 smoothly moving cameras for Nyai Roro Kidul — Queen of the Southern Sea (exec'd inside build_scene.py).
Every shot keeps moving through the inter-sentence pause so no frame ever feels frozen.
"""


def hide_all_actors(f):
    for ac in ALL_ACTORS:
        ac.hide(f)


# ==============================================================================
# 1. CONTINUOUS LIVING BACKGROUND ANIMATIONS (entire 98.90s timeline)
# ==============================================================================
# Sway coastal coconut palm crowns in the ocean breeze
for piv, phase, amp_deg in SWAY_PALMS:
    for fr in range(0, END + 1, 26):
        ang = math.radians(amp_deg) * math.sin(fr * 0.060 + phase)
        key(piv, 'rotation_euler', fr, Vector((ang * 0.4, ang, ang * 0.2)), 'BEZIER')

# Sway ornate Javanese lamps smoothly
for piv, phase, amp_deg in SWING_LAMPS:
    for fr in range(0, END + 1, 24):
        ang = math.radians(amp_deg) * math.sin(fr * 0.065 + phase)
        key(piv, 'rotation_euler', fr, Vector((ang * 0.35, ang, 0)), 'BEZIER')

# Roll all emerald ocean wave layers continuously!
for ob, p0, amp_x, amp_z, spd, ph in ROLL_WAVES:
    for fr in range(0, END + 1, 18):
        t = fr / FPS
        dx = amp_x * math.sin(t * spd + ph)
        dz = amp_z * math.cos(t * spd * 1.4 + ph)
        key(ob, 'location', fr, Vector((p0.x + dx, p0.y, p0.z + dz)), 'BEZIER')

# Rising underwater bubbles & glowing emerald sparkles at Set 2 (Underwater Palace)
for sp, p0, spd, ph in UW_BUBBLES:
    for fr in range(0, END + 1, 20):
        t = fr / FPS
        dx = 0.46 * math.sin(t * 0.90 * spd + ph)
        dz = ((p0.z + t * 0.42 * spd) % 4.3) + 0.25
        key(sp, 'location', fr, Vector((p0.x + dx, p0.y, dz)), 'LINEAR')

# Storm sea spray & lightning flashes at Set 3 (Storm Cliff)
for sp, p0, spd, ph in ST_SPRAY:
    for fr in range(0, END + 1, 16):
        t = fr / FPS
        dx = 0.80 * math.sin(t * 1.5 * spd + ph)
        dz = ((p0.z + t * 0.55 * spd) % 3.9) + 0.25
        key(sp, 'location', fr, Vector((p0.x + dx, p0.y, dz)), 'LINEAR')

for fr in range(0, END + 1, 12):
    flash = 720 if ((fr // 12) % 7 in (2, 5)) else 90
    key(L_st_bolt.data, 'energy', fr, flash, 'CONSTANT')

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

# --- PART I: THE FORBIDDEN COLOR (s01..s07) ---

# s01: "If you visit the beaches of southern Java..." (Set 1 Parangtritis Beach & rolling emerald waves)
a, b = SH['s01']
hide_all_actors(a)
A_SEC.place(a, (BX, 1.35, 0.0), 'tourist_green_shirt', scale=1.08)
A_SEC.breathe(a, b, (BX, 1.35, 0.0), scale=1.08, bob=0.04, sway_deg=1.6, period=26, drift=(0.20, 0.0, 0.0))
cam_shot('s01', (BX - 1.15, -5.4, 1.78), (BX, 1.6, 1.48), (BX + 0.85, -4.4, 1.65), (BX + 0.15, 1.5, 1.42), lens0=35, lens1=40)

# s02: "Locals will give you one chilling warning." (Set 1 — serious local Javanese elder warning tourist!)
a, b = SH['s02']
hide_all_actors(a)
A_SEC.place(a, (BX, 1.15, 0.0), 'local_warning', scale=1.16)
A_SEC.breathe(a, b, (BX, 1.15, 0.0), scale=1.16, bob=0.04, sway_deg=1.8, period=24)
cam_shot('s02', (BX + 0.65, -4.3, 1.55), (BX, 1.15, 1.38), (BX - 0.55, -3.4, 1.48), (BX, 1.15, 1.36), lens0=38, lens1=44)

# s03: "Never, ever wear the color green." (Set 1 — bold crossed-out bright green shirt!)
a, b = SH['s03']
hide_all_actors(a)
A_MAIN.place(a, (BX, 1.15, 0.08), 'forbidden_green_shirt', scale=1.18)
A_MAIN.breathe(a, b, (BX, 1.15, 0.08), scale=1.18, bob=0.05, sway_deg=1.6, period=20)
cam_shot('s03', (BX - 0.55, -4.2, 1.48), (BX, 1.15, 1.32), (BX + 0.55, -3.2, 1.42), (BX, 1.15, 1.30), lens0=38, lens1=46)

# s04: "It's not a fashion rule—it's about survival." (Set 1 — looming rogue wave behind green-shirt tourist!)
a, b = SH['s04']
hide_all_actors(a)
A_SEC.place(a, (BX - 0.58, 1.15, 0.0), 'tourist_panic_wave', scale=1.02)
A_SEC.breathe(a, b, (BX - 0.58, 1.15, 0.0), scale=1.02, bob=0.07, sway_deg=3.0, period=14)
A_MAIN.place(a, (BX + 0.65, 1.65, 0.0), 'giant_rogue_wave', scale=1.06)
A_MAIN.breathe(a, b, (BX + 0.65, 1.65, 0.0), scale=1.06, bob=0.06, sway_deg=2.2, period=18, drift=(-0.22, -0.15, 0.0))
cam_shot('s04', (BX + 0.65, -4.6, 1.55), (BX, 1.35, 1.35), (BX - 0.55, -3.8, 1.48), (BX, 1.35, 1.32), lens0=36, lens1=42)

# s05: "Because green belongs to one terrifying deity." (Set 1 — Nyai rising with fierce glowing emerald aura!)
a, b = SH['s05']
hide_all_actors(a)
A_MAIN.place(a, (BX, 1.15, 0.08), 'nyai_jealous_glare', scale=1.20)
A_MAIN.breathe(a, b, (BX, 1.15, 0.08), scale=1.20, bob=0.06, sway_deg=1.6, period=24, drift=(0.0, -0.10, 0.08))
cam_shot('s05', (BX - 0.65, -4.4, 1.35), (BX, 1.2, 1.46), (BX + 0.55, -3.3, 1.62), (BX, 1.2, 1.52), lens0=38, lens1=45)

# s06: "Meet Nyai Roro Kidul, Queen of the Southern Sea." (Set 2 — grand Underwater Emerald Palace hero reveal!)
a, b = SH['s06']
hide_all_actors(a)
A_MAIN.place(a, (UX, 1.25, 0.05), 'nyai_reveal', scale=1.22)
A_MAIN.breathe(a, b, (UX, 1.25, 0.05), scale=1.22, bob=0.06, sway_deg=1.5, period=26, drift=(0.0, -0.08, 0.08))
cam_shot('s06', (UX - 0.85, -4.8, 1.42), (UX, 1.3, 1.56), (UX + 0.75, -3.7, 1.72), (UX, 1.3, 1.62), lens0=36, lens1=43)

# s07: "And she does not like sharing her color." (Set 1 — fierce emerald glare zooming close!)
a, b = SH['s07']
hide_all_actors(a)
A_MAIN.place(a, (BX, 1.15, 0.05), 'nyai_jealous_glare', scale=1.22)
A_MAIN.breathe(a, b, (BX, 1.15, 0.05), scale=1.22, bob=0.05, sway_deg=1.6, period=22)
cam_shot('s07', (BX + 0.45, -4.0, 1.48), (BX, 1.15, 1.46), (BX - 0.45, -2.9, 1.58), (BX, 1.15, 1.52), lens0=40, lens1=48)

# --- PART II: THE UNDERWATER KINGDOM (s08..s14) ---

# s08: "Legend says she was once a cursed princess." (Set 5 — Ancient Javanese Kraton Court, sad princess)
a, b = SH['s08']
hide_all_actors(a)
A_MAIN.place(a, (KX, 1.25, 0.0), 'cursed_princess', scale=1.16)
A_MAIN.breathe(a, b, (KX, 1.25, 0.0), scale=1.16, bob=0.03, sway_deg=1.5, period=28)
cam_shot('s08', (KX - 0.85, -4.7, 1.62), (KX, 1.3, 1.42), (KX + 0.65, -3.8, 1.50), (KX, 1.3, 1.38), lens0=36, lens1=42)

# s09: "Banished from her kingdom, she leaped into the ocean." (Set 3 — Storm Cliff leap into emerald waves!)
a, b = SH['s09']
hide_all_actors(a)
A_MAIN.place(a, (SX, 1.15, 0.45), 'princess_ocean_leap', scale=1.14)
A_MAIN.breathe(a, b, (SX, 1.15, 0.45), scale=1.14, bob=0.06, sway_deg=2.2, period=20, drift=(0.0, 0.35, -0.35))
cam_shot('s09', (SX + 0.75, -4.5, 1.72), (SX, 1.2, 1.52), (SX - 0.65, -3.7, 1.45), (SX, 1.3, 1.30), lens0=37, lens1=43)

# s10: "The sea healed her and crowned her its queen." (Set 3 — crowned Nyai rising from raging emerald sea!)
a, b = SH['s10']
hide_all_actors(a)
A_MAIN.place(a, (SX, 1.15, 0.35), 'nyai_crowned_sea', scale=1.20)
A_MAIN.breathe(a, b, (SX, 1.15, 0.35), scale=1.20, bob=0.07, sway_deg=1.6, period=24, drift=(0.0, 0.0, 0.16))
cam_shot('s10', (SX - 0.75, -4.6, 1.38), (SX, 1.2, 1.62), (SX + 0.65, -3.5, 1.82), (SX, 1.2, 1.72), lens0=37, lens1=44)

# s11: "She now rules a palace beneath the Indian Ocean." (Set 2 — grand wide shot of Sunken Emerald Palace!)
a, b = SH['s11']
hide_all_actors(a)
A_MAIN.place(a, (UX, 1.35, 0.05), 'nyai_reveal', scale=1.16)
A_MAIN.breathe(a, b, (UX, 1.35, 0.05), scale=1.16, bob=0.06, sway_deg=1.5, period=26)
cam_shot('s11', (UX + 1.05, -5.4, 1.78), (UX, 1.6, 1.58), (UX - 0.95, -4.3, 1.62), (UX, 1.4, 1.52), lens0=34, lens1=40)

# s12: "Dressed in flowing silk of emerald green." (Set 2 — shimmering close-up on emerald silk & gold crown!)
a, b = SH['s12']
hide_all_actors(a)
A_MAIN.place(a, (UX, 1.15, 0.05), 'nyai_emerald_silk', scale=1.22)
A_MAIN.breathe(a, b, (UX, 1.15, 0.05), scale=1.22, bob=0.05, sway_deg=1.8, period=26)
cam_shot('s12', (UX - 0.55, -4.0, 1.45), (UX, 1.15, 1.46), (UX + 0.55, -3.1, 1.60), (UX, 1.15, 1.54), lens0=39, lens1=46)

# s13: "Commanding massive waves, storms, and ocean spirits." (Set 3 — Nyai unleashing storms + ocean spirits!)
a, b = SH['s13']
hide_all_actors(a)
A_MAIN.place(a, (SX - 0.52, 1.15, 0.35), 'nyai_command_storms', scale=1.10)
A_MAIN.breathe(a, b, (SX - 0.52, 1.15, 0.35), scale=1.10, bob=0.07, sway_deg=2.2, period=18)
A_SEC.place(a, (SX + 0.75, 1.55, 0.35), 'ocean_spirits_trio', scale=1.04)
A_SEC.breathe(a, b, (SX + 0.75, 1.55, 0.35), scale=1.04, bob=0.08, sway_deg=2.6, period=18)
cam_shot('s13', (SX + 0.85, -4.8, 1.68), (SX, 1.35, 1.62), (SX - 0.75, -3.8, 1.82), (SX, 1.35, 1.68), lens0=36, lens1=42)

# s14: "Even ancient Javanese kings sought her mystical protection." (Set 5 — Kraton Court, Javanese king bowing!)
a, b = SH['s14']
hide_all_actors(a)
A_SEC.place(a, (KX - 0.58, 1.25, 0.0), 'javanese_king_bow', scale=1.08)
A_SEC.breathe(a, b, (KX - 0.58, 1.25, 0.0), scale=1.08, bob=0.03, sway_deg=1.4, period=28)
A_MAIN.place(a, (KX + 0.72, 1.45, 0.05), 'nyai_reveal', scale=1.08)
A_MAIN.breathe(a, b, (KX + 0.72, 1.45, 0.05), scale=1.08, bob=0.05, sway_deg=1.4, period=26)
cam_shot('s14', (KX - 0.85, -4.7, 1.58), (KX, 1.35, 1.42), (KX + 0.75, -3.9, 1.52), (KX, 1.35, 1.40), lens0=36, lens1=42)

# --- PART III: THE DEADLY MISTAKE (s15..s21) ---

# s15: "So what happens if you wear green there?" (Set 1 — unsuspecting tourist in bright green on dark beach)
a, b = SH['s15']
hide_all_actors(a)
A_SEC.place(a, (BX, 1.25, 0.0), 'tourist_green_shirt', scale=1.14)
A_SEC.breathe(a, b, (BX, 1.25, 0.0), scale=1.14, bob=0.04, sway_deg=1.8, period=24)
cam_shot('s15', (BX + 0.65, -4.3, 1.52), (BX, 1.25, 1.36), (BX - 0.55, -3.4, 1.44), (BX, 1.25, 1.34), lens0=38, lens1=44)

# s16: "Locals believe the Queen will spot you instantly." (Set 1 — fierce Nyai spotting tourist from waves!)
a, b = SH['s16']
hide_all_actors(a)
A_MAIN.place(a, (BX - 0.58, 1.45, 0.08), 'nyai_jealous_glare', scale=1.10)
A_MAIN.breathe(a, b, (BX - 0.58, 1.45, 0.08), scale=1.10, bob=0.06, sway_deg=1.8, period=20)
A_SEC.place(a, (BX + 0.68, 1.15, 0.0), 'tourist_panic_wave', scale=1.02)
A_SEC.breathe(a, b, (BX + 0.68, 1.15, 0.0), scale=1.02, bob=0.07, sway_deg=3.0, period=14)
cam_shot('s16', (BX - 0.65, -4.5, 1.55), (BX, 1.3, 1.38), (BX + 0.55, -3.6, 1.48), (BX, 1.3, 1.36), lens0=37, lens1=43)

# s17: "She'll send a rogue wave to drag you under." (Set 3 — towering crashing emerald rogue wave!)
a, b = SH['s17']
hide_all_actors(a)
A_MAIN.place(a, (SX - 0.35, 1.25, 0.30), 'giant_rogue_wave', scale=1.16)
A_MAIN.breathe(a, b, (SX - 0.35, 1.25, 0.30), scale=1.16, bob=0.08, sway_deg=2.6, period=16, drift=(0.45, -0.15, 0.0))
A_SEC.place(a, (SX + 0.68, 1.15, 0.30), 'tourist_panic_wave', scale=0.98)
A_SEC.breathe(a, b, (SX + 0.68, 1.15, 0.30), scale=0.98, bob=0.08, sway_deg=3.4, period=12)
cam_shot('s17', (SX + 0.75, -4.7, 1.65), (SX, 1.2, 1.55), (SX - 0.55, -3.6, 1.50), (SX + 0.15, 1.2, 1.48), lens0=36, lens1=43)

# s18: "Pulling you down into her sunken kingdom forever." (Set 2 — tourist pulled down through underwater bubbles!)
a, b = SH['s18']
hide_all_actors(a)
A_MAIN.place(a, (UX, 1.15, 0.35), 'underwater_drag', scale=1.16)
A_MAIN.breathe(a, b, (UX, 1.15, 0.35), scale=1.16, bob=0.07, sway_deg=3.2, period=16, drift=(0.0, 0.0, -0.35))
cam_shot('s18', (UX - 0.65, -4.4, 1.78), (UX, 1.15, 1.58), (UX + 0.55, -3.5, 1.25), (UX, 1.15, 1.22), lens0=37, lens1=44)

# s19: "Not to drown you—but to claim you." (Set 2 — Nyai beckoning powerfully in underwater palace!)
a, b = SH['s19']
hide_all_actors(a)
A_MAIN.place(a, (UX, 1.15, 0.05), 'nyai_jealous_glare', scale=1.20)
A_MAIN.breathe(a, b, (UX, 1.15, 0.05), scale=1.20, bob=0.05, sway_deg=1.6, period=24)
cam_shot('s19', (UX + 0.55, -4.1, 1.48), (UX, 1.15, 1.46), (UX - 0.45, -3.1, 1.56), (UX, 1.15, 1.52), lens0=39, lens1=46)

# s20: "Forcing you to serve as her eternal servant." (Set 2 — bowing emerald servant beneath her throne)
a, b = SH['s20']
hide_all_actors(a)
A_SEC.place(a, (UX - 0.55, 1.15, 0.0), 'eternal_servant', scale=1.06)
A_SEC.breathe(a, b, (UX - 0.55, 1.15, 0.0), scale=1.06, bob=0.03, sway_deg=1.4, period=28)
A_MAIN.place(a, (UX + 0.68, 1.45, 0.05), 'nyai_reveal', scale=1.08)
A_MAIN.breathe(a, b, (UX + 0.68, 1.45, 0.05), scale=1.08, bob=0.05, sway_deg=1.4, period=26)
cam_shot('s20', (UX - 0.75, -4.5, 1.55), (UX, 1.3, 1.38), (UX + 0.65, -3.7, 1.48), (UX, 1.3, 1.36), lens0=37, lens1=42)

# s21: "Or, if you're unlucky, her captive consort." (Set 2 — captive royal consort kneeling beside Queen!)
a, b = SH['s21']
hide_all_actors(a)
A_MAIN.place(a, (UX, 1.25, 0.05), 'captive_consort', scale=1.18)
A_MAIN.breathe(a, b, (UX, 1.25, 0.05), scale=1.18, bob=0.04, sway_deg=1.5, period=26)
cam_shot('s21', (UX + 0.65, -4.4, 1.52), (UX, 1.25, 1.38), (UX - 0.55, -3.5, 1.46), (UX, 1.25, 1.36), lens0=37, lens1=43)

# --- PART IV: A LIVING LEGEND (s22..s28) ---

# s22: "Even today, the taboo is taken seriously." (Set 4 — Hotel Room 308 emerald suite entrance!)
a, b = SH['s22']
hide_all_actors(a)
A_MAIN.place(a, (HX, 1.25, 0.0), 'room308_door', scale=1.14)
A_MAIN.breathe(a, b, (HX, 1.25, 0.0), scale=1.14, bob=0.02, sway_deg=1.0, period=30)
cam_shot('s22', (HX - 0.75, -4.6, 1.58), (HX, 1.25, 1.42), (HX + 0.55, -3.7, 1.50), (HX, 1.25, 1.40), lens0=36, lens1=42)

# s23: "A famous local hotel keeps Room 308 permanently empty." (Set 4 — mysterious empty emerald Room 308 throne!)
a, b = SH['s23']
hide_all_actors(a)
A_MAIN.place(a, (HX, 1.25, 0.0), 'room308_throne', scale=1.16)
A_MAIN.breathe(a, b, (HX, 1.25, 0.0), scale=1.16, bob=0.03, sway_deg=1.2, period=30)
cam_shot('s23', (HX + 0.65, -4.4, 1.55), (HX, 1.25, 1.38), (HX - 0.55, -3.5, 1.46), (HX, 1.25, 1.36), lens0=37, lens1=43)

# s24: "Decorated entirely in green, reserved just for her." (Set 4 — Nyai's glowing presence inside Room 308!)
a, b = SH['s24']
hide_all_actors(a)
A_MAIN.place(a, (HX - 0.55, 1.35, 0.0), 'room308_throne', scale=1.04)
A_MAIN.breathe(a, b, (HX - 0.55, 1.35, 0.0), scale=1.04, bob=0.03, sway_deg=1.0, period=30)
A_SEC.place(a, (HX + 0.68, 1.25, 0.05), 'nyai_reveal', scale=1.06)
A_SEC.breathe(a, b, (HX + 0.68, 1.25, 0.05), scale=1.06, bob=0.05, sway_deg=1.5, period=26)
cam_shot('s24', (HX - 0.65, -4.5, 1.52), (HX, 1.3, 1.40), (HX + 0.65, -3.6, 1.50), (HX, 1.3, 1.40), lens0=37, lens1=43)

# s25: "Science blames the drownings on deadly rip currents." (Set 1 — swirling ocean rip current diagram!)
a, b = SH['s25']
hide_all_actors(a)
A_MAIN.place(a, (BX, 1.25, 0.08), 'rip_current_diagram', scale=1.18)
A_MAIN.breathe(a, b, (BX, 1.25, 0.08), scale=1.18, bob=0.05, sway_deg=1.8, period=22)
cam_shot('s25', (BX + 0.65, -4.3, 1.52), (BX, 1.25, 1.26), (BX - 0.55, -3.4, 1.40), (BX, 1.25, 1.24), lens0=38, lens1=45)

# s26: "Locals know better than to test the Queen." (Set 1 — respectful Javanese locals bowing toward the sea!)
a, b = SH['s26']
hide_all_actors(a)
A_SEC.place(a, (BX, 1.25, 0.0), 'locals_respect_sea', scale=1.14)
A_SEC.breathe(a, b, (BX, 1.25, 0.0), scale=1.14, bob=0.03, sway_deg=1.4, period=28)
cam_shot('s26', (BX - 0.65, -4.4, 1.55), (BX, 1.25, 1.36), (BX + 0.55, -3.6, 1.46), (BX, 1.25, 1.34), lens0=37, lens1=43)

# s27: "So if you ever swim in southern Java..." (Set 1 — wide beach sunset/twilight with emerald glow)
a, b = SH['s27']
hide_all_actors(a)
A_SEC.place(a, (BX - 0.58, 1.25, 0.0), 'tourist_leave_green', scale=1.04)
A_SEC.breathe(a, b, (BX - 0.58, 1.25, 0.0), scale=1.04, bob=0.04, sway_deg=1.8, period=24)
A_MAIN.place(a, (BX + 0.72, 1.65, 0.08), 'nyai_reveal', scale=1.04)
A_MAIN.breathe(a, b, (BX + 0.72, 1.65, 0.08), scale=1.04, bob=0.06, sway_deg=1.5, period=26)
cam_shot('s27', (BX + 0.75, -4.7, 1.58), (BX, 1.4, 1.40), (BX - 0.55, -3.9, 1.50), (BX, 1.4, 1.38), lens0=36, lens1=42)

# s28: "Leave the green shirt back at home." (Set 1 — smiling smart tourist leaving crossed-out green shirt behind!)
a, b = SH['s28']
hide_all_actors(a)
A_SEC.place(a, (BX, 1.15, 0.0), 'tourist_leave_green', scale=1.18)
A_SEC.breathe(a, b, (BX, 1.15, 0.0), scale=1.18, bob=0.05, sway_deg=1.8, period=24)
cam_shot('s28', (BX - 0.45, -4.1, 1.48), (BX, 1.15, 1.36), (BX + 0.45, -4.9, 1.68), (BX, 1.15, 1.40), lens0=38, lens1=34)
