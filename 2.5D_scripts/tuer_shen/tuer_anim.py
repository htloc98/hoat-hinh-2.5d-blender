"""Per-shot choreography, living background animations, lighting drama, and 29 moving cameras
for Tu'er Shen (exec'd inside build_scene.py).
Every shot keeps moving through the inter-sentence pause so no frame ever feels frozen.
"""

def hide_all_actors(f):
    for ac in ALL_ACTORS:
        ac.hide(f)

# ---------------------------------------------------------------- 1. CONTINUOUS LIVING BACKGROUND ANIMATIONS
# Sway all red/gold lanterns smoothly across the entire 107.6s timeline
for piv, phase, amp_deg in SWING_LANTERNS:
    for fr in range(0, END + 1, 24):
        ang = math.radians(amp_deg) * math.sin(fr * 0.065 + phase)
        key(piv, 'rotation_euler', fr, Vector((ang * 0.35, ang, 0)), 'BEZIER')

# Drift Celestial clouds gently left-to-right
for i, (ob, p0) in enumerate(CEL_CLOUDS):
    dir_x = 1.0 if i % 2 == 0 else -1.0
    key(ob, 'location', 0, p0, 'LINEAR')
    key(ob, 'location', END, p0 + Vector((dir_x * 4.5, 0, 0.3 * dir_x)), 'LINEAR')

# Continuous falling/drifting petals & golden sparkles in Set 1 (Celestial)
for sp, p0, spd, ph in CEL_PARTS:
    for fr in range(0, END + 1, 30):
        t = fr / FPS
        dx = 0.55 * math.sin(t * 0.8 * spd + ph)
        dz = ((p0.z - t * 0.22 * spd) % 4.5) + 0.25
        key(sp, 'location', fr, Vector((p0.x + dx, p0.y, dz)), 'LINEAR')

# Continuous falling cherry/peach petals in Set 2 (Fujian street)
for sp, p0, spd, ph in FUJ_PARTS:
    for fr in range(SH['s05'][0], SH['s11'][1] + 2, 24):
        t = (fr - SH['s05'][0]) / FPS
        dx = 0.65 * math.sin(t * 0.9 * spd + ph)
        dz = ((p0.z - t * 0.28 * spd) % 4.2) + 0.2
        key(sp, 'location', fr, Vector((p0.x + dx, p0.y, dz)), 'LINEAR')

# Flickering courtroom braziers & firelight (s12..s15)
for fl, p0 in CRT_FLAMES:
    for fr in range(SH['s12'][0], SH['s15'][1] + 2, 6):
        k = 0.85 + 0.32 * math.sin(fr * 0.55 + p0.x)
        key(fl, 'scale', fr, Vector((0.8, 0.8, 1.35 * k)), 'BEZIER')
for fr in range(SH['s12'][0], SH['s15'][1] + 2, 6):
    k = 1.0 + 0.22 * math.sin(fr * 0.6)
    key(L_crt_fireL.data, 'energy', fr, 185 * k, 'BEZIER')
    key(L_crt_fireR.data, 'energy', fr, 185 * (2.0 - k), 'BEZIER')

# Flickering underworld jade flames & rising soul wisps (s16..s19)
for fl, p0 in UW_FLAMES:
    for fr in range(SH['s16'][0], SH['s19'][1] + 2, 8):
        k = 0.85 + 0.30 * math.sin(fr * 0.45 + p0.y)
        key(fl, 'scale', fr, Vector((0.75, 0.75, 1.45 * k)), 'BEZIER')
for sp, p0, spd, ph in UW_WISPS:
    for fr in range(SH['s16'][0], SH['s19'][1] + 2, 20):
        t = (fr - SH['s16'][0]) / FPS
        dx = 0.45 * math.sin(t * 1.1 * spd + ph)
        dz = ((p0.z + t * 0.42 * spd) % 4.8) + 0.2
        key(sp, 'location', fr, Vector((p0.x + dx, p0.y, dz)), 'LINEAR')

# Rising incense smoke & warm wish sparkles in Set 5 (Taiwan Temple, s23..s29)
for sp, p0, idx in TMP_SMOKE:
    for fr in range(SH['s23'][0], END + 1, 20):
        t = (fr - SH['s23'][0]) / FPS
        cycle = (idx * 0.17 + t * 0.48) % 2.1
        dx = 0.16 * math.sin(cycle * 2.4 + idx) + cycle * 0.14
        sc_ = 0.55 + cycle * 0.35
        key(sp, 'location', fr, Vector((TX + dx, 5.6 + 0.06 * math.cos(cycle + idx), 0.72 + cycle)), 'LINEAR')
        key(sp, 'scale', fr, Vector((sc_, sc_, sc_)), 'LINEAR')
for sp, p0, spd, ph in TMP_SPARKS:
    for fr in range(SH['s23'][0], END + 1, 22):
        t = (fr - SH['s23'][0]) / FPS
        dx = 0.48 * math.sin(t * 0.9 * spd + ph)
        dz = ((p0.z + t * 0.35 * spd) % 4.6) + 0.35
        key(sp, 'location', fr, Vector((p0.x + dx, p0.y, dz)), 'LINEAR')

# ---------------------------------------------------------------- 2. SPECIAL DRAMATIC PROPS & LIGHTING
# Celestial Moon vs Storm sky (s02 lightning flash!)
key(sky_cel_moon,  'hide_render', 0, False)
key(sky_cel_storm, 'hide_render', 0, True)
a2, b2 = SH['s02']
key(sky_cel_moon,  'hide_render', a2, True)
key(sky_cel_storm, 'hide_render', a2, False)
key(sky_cel_moon,  'hide_render', b2, False)
key(sky_cel_storm, 'hide_render', b2, True)

# Lightning flashes during s02 (and dim warm lights during storm)
key(L_cel_storm.data, 'energy', 0, 0)
key(L_cel_key.data,   'energy', 0, 260)
key(L_cel_pink.data,  'energy', 0, 120)
key(L_cel_key.data,   'energy', a2, 55)
key(L_cel_pink.data,  'energy', a2, 0)
for off, e in [(0, 40), (14, 1600), (18, 90), (22, 1100), (27, 45), (56, 1750), (62, 60), (88, 1200), (94, 40)]:
    if a2 + off < b2:
        key(L_cel_storm.data, 'energy', a2 + off, e, 'CONSTANT')
key(L_cel_storm.data, 'energy', b2, 0)
key(L_cel_key.data,   'energy', b2, 280)
key(L_cel_pink.data,  'energy', b2, 210)  # warm rose-gold surge for s03 "god of gay love"

# Courtroom fury red lighting surge in s14 & s15 (dramatic crimson rim without blowing out background)
key(L_crt_rage.data, 'energy', 0, 0)
a14, b14 = SH['s14']
a15, b15 = SH['s15']
key(L_crt_rage.data, 'energy', a14, 40, 'BEZIER')
key(L_crt_rage.data, 'energy', a14 + 28, 240, 'BEZIER')
key(L_crt_rage.data, 'energy', b15, 290, 'BEZIER')
key(L_crt_rage.data, 'energy', b15 + 1, 0)

# Underworld golden ascension beam in s19
key(ascend_beam, 'hide_render', 0, True)
key(L_uw_gold.data, 'energy', 0, 0)
a19, b19 = SH['s19']
key(ascend_beam, 'hide_render', a19, False)
key(ascend_beam, 'hide_render', b19, True)
key(ascend_beam, 'scale', a19, Vector((0.2, 0.2, 1.0)), 'BEZIER')
key(ascend_beam, 'scale', a19 + 30, Vector((1.25, 1.25, 1.0)), 'BEZIER')
key(ascend_beam, 'scale', b19 - 1, Vector((1.45, 1.45, 1.0)), 'BEZIER')
key(L_uw_gold.data, 'energy', a19, 100, 'BEZIER')
key(L_uw_gold.data, 'energy', a19 + 32, 1600, 'BEZIER')
key(L_uw_gold.data, 'energy', b19 - 1, 1850, 'BEZIER')
key(L_uw_gold.data, 'energy', b19 + 1, 0)

# Dream glow in s23, Imperial Ban Edict slam in s25, temple glory surge in s27..s29
key(L_tmp_dream.data, 'energy', 0, 0)
a23, b23 = SH['s23']
key(L_tmp_dream.data, 'energy', a23, 340, 'BEZIER')
key(L_tmp_dream.data, 'energy', b23, 0)

key(edict_piv, 'hide_render', 0, True)
for ch in edict_piv.children:
    key(ch, 'hide_render', 0, True)
a25, b25 = SH['s25']
a26, b26 = SH['s26']
key(edict_piv, 'hide_render', a25, False)
for ch in edict_piv.children:
    key(ch, 'hide_render', a25, False)
    key(ch, 'hide_render', a26 + 18, True)
key(edict_piv, 'hide_render', a26 + 18, True)
# Edict slams down into frame in s25, then shrinks/rises away in s26 ("His legend survived!")
key(edict_piv, 'location', a25, Vector((TX, 3.8, 5.2)), 'BEZIER')
key(edict_piv, 'location', a25 + 14, Vector((TX, 3.8, 1.95)), 'BEZIER')
key(edict_piv, 'rotation_euler', a25, Vector((0, math.radians(-8), 0)), 'BEZIER')
key(edict_piv, 'rotation_euler', a25 + 14, Vector((0, math.radians(3), 0)), 'BEZIER')
key(edict_piv, 'rotation_euler', b25, Vector((0, math.radians(-2), 0)), 'BEZIER')
key(edict_piv, 'location', a26, Vector((TX, 3.8, 1.95)), 'BEZIER')
key(edict_piv, 'location', a26 + 16, Vector((TX, 3.8, 4.8)), 'BEZIER')
key(edict_piv, 'scale', a26, Vector((1, 1, 1)), 'BEZIER')
key(edict_piv, 'scale', a26 + 16, Vector((0.05, 0.05, 0.05)), 'BEZIER')

# Warm temple lights intensify at s27..s29
key(L_tmp_altar.data, 'energy', 0, 200)
key(L_tmp_altar.data, 'energy', SH['s27'][0], 340, 'BEZIER')
key(L_tmp_altar.data, 'energy', SH['s29'][1], 440, 'BEZIER')

# ---------------------------------------------------------------- 3. CHARACTER CHOREOGRAPHY (ALL 29 SHOTS)
hide_all_actors(0)

# --- ACT I: THE FORBIDDEN CRUSH (s01..s08) ---
# s01: Celestial gate wide reveal; Tu'er Shen gently floats/breathes beneath the moon
a, b = SH['s01']
hide_all_actors(a)
A_MAIN.place(a, (CX, 3.6, 0.25), 'tuer_serene', scale=1.08)
A_MAIN.breathe(a, b, (CX, 3.6, 0.25), scale=1.08, bob=0.06, sway_deg=2.2, period=28, drift=(0, -0.15, 0.06))

# s02: Storm & lightning sky; Tu'er Shen calm amid thunder, then gentle drift
a, b = SH['s02']
hide_all_actors(a)
A_MAIN.place(a, (CX, 3.8, 0.22), 'tuer_serene', scale=1.05)
A_MAIN.breathe(a, b, (CX, 3.8, 0.22), scale=1.05, bob=0.04, sway_deg=2.8, period=20)

# s03: "He is the god of gay love." — Tu'er Shen raises blessing sleeves; couple appears softly in foreground
a, b = SH['s03']
hide_all_actors(a)
A_MAIN.place(a, (CX, 4.1, 0.36), 'tuer_bless', scale=1.12)
A_MAIN.breathe(a, b, (CX, 4.1, 0.36), scale=1.12, bob=0.07, sway_deg=2.0, period=24, drift=(0, 0, 0.12))
A_SEC.place(a, (CX, 1.5, 0.18), 'couple_blessed', scale=0.88)
A_SEC.breathe(a, b, (CX, 1.5, 0.18), scale=0.88, bob=0.03, sway_deg=1.4, period=28)

# s04: "Meet Tu'er Shen, the Rabbit God." — Hero close-up + jade rabbit spirit hopping gently beside him
a, b = SH['s04']
hide_all_actors(a)
A_MAIN.place(a, (CX - 0.28, 3.4, 0.24), 'tuer_serene', scale=1.14)
A_MAIN.breathe(a, b, (CX - 0.28, 3.4, 0.24), scale=1.14, bob=0.05, sway_deg=2.0, period=26)
A_SEC.place(a, (CX + 0.52, 2.55, 0.18), 'rabbit_spirit', scale=0.72)
A_SEC.breathe(a, b, (CX + 0.52, 2.55, 0.18), scale=0.72, bob=0.14, sway_deg=3.5, period=18)

# s05: "His story begins in Qing Dynasty Fujian." — Street reveal, Tianbao walking along lanterns
a, b = SH['s05']
hide_all_actors(a)
A_MAIN.place(a, (FX - 0.8, 2.0, 0.0), 'tianbao_yearning', scale=1.0)
A_MAIN.breathe(a, b, (FX - 0.8, 2.0, 0.0), scale=1.0, bob=0.045, sway_deg=2.0, period=18, drift=(0.55, 0.8, 0.0))

# s06: "A man named Hu Tianbao fell deeply in love." — Tianbao turns yearningly toward manor
a, b = SH['s06']
hide_all_actors(a)
A_MAIN.place(a, (FX - 0.35, 3.0, 0.0), 'tianbao_yearning', scale=1.06)
A_MAIN.breathe(a, b, (FX - 0.35, 3.0, 0.0), scale=1.06, bob=0.035, sway_deg=1.8, period=26, drift=(0.18, 0.15, 0.0))
# Mid-shot shift to afar expression during pause
A_MAIN.place(a + int((b - a) * 0.58), (FX - 0.24, 3.08, 0.0), 'tianbao_afar', scale=1.06)

# s07: "The object of his desire? A handsome inspector." — Inspector poised at manor steps
a, b = SH['s07']
hide_all_actors(a)
A_SEC.place(a, (FX + 0.15, 8.8, 0.0), 'inspector_poised', scale=1.12)
A_SEC.breathe(a, b, (FX + 0.15, 8.8, 0.0), scale=1.12, bob=0.03, sway_deg=1.4, period=28, drift=(-0.22, -0.35, 0.0))
A_EXT1.place(a, (FX - 1.55, 9.4, 0.0), 'guard_alert', scale=0.98)
A_EXT1.breathe(a, b, (FX - 1.55, 9.4, 0.0), scale=0.98, bob=0.02, sway_deg=0.8, period=30)

# s08: "Separated by status, he only watched from afar." — Foreground Tianbao, distant Inspector
a, b = SH['s08']
hide_all_actors(a)
A_MAIN.place(a, (FX - 1.05, 1.9, 0.0), 'tianbao_afar', scale=1.02)
A_MAIN.breathe(a, b, (FX - 1.05, 1.9, 0.0), scale=1.02, bob=0.03, sway_deg=1.6, period=26, drift=(0.12, 0.1, 0.0))
A_SEC.place(a, (FX + 0.85, 8.6, 0.0), 'inspector_poised', scale=1.08)
A_SEC.breathe(a, b, (FX + 0.85, 8.6, 0.0), scale=1.08, bob=0.025, sway_deg=1.2, period=28, drift=(-0.18, 0.0, 0.0))

# --- ACT II: THE TRAGEDY (s09..s15) ---
# s09: "One day, longing overcame his fear." — Tianbao takes decisive step forward at dusk
a, b = SH['s09']
hide_all_actors(a)
A_MAIN.place(a, (FX - 0.3, 2.8, 0.0), 'tianbao_yearning', scale=1.05)
A_MAIN.breathe(a, b, (FX - 0.3, 2.8, 0.0), scale=1.05, bob=0.05, sway_deg=2.2, period=18, drift=(0.25, 0.9, 0.0))

# s10: "He snuck to the manor to see him." — Tianbao creeping along the courtyard wall
a, b = SH['s10']
hide_all_actors(a)
A_MAIN.place(a, (FX - 0.85, 4.75, 0.0), 'tianbao_sneak', scale=1.0)
A_MAIN.breathe(a, b, (FX - 0.85, 4.75, 0.0), scale=1.0, bob=0.04, sway_deg=2.6, period=16, drift=(0.75, 0.15, 0.0))
A_SEC.place(a, (FX + 0.45, 7.9, 0.0), 'inspector_poised', scale=1.02)
A_SEC.breathe(a, b, (FX + 0.45, 7.9, 0.0), scale=1.02, bob=0.02, sway_deg=1.0, period=28)

# s11: "Guards caught him peeking through a wall." — Peek -> Caught reaction as 2 guards converge!
a, b = SH['s11']
hide_all_actors(a)
mid11 = a + int((b - a) * 0.42)
A_MAIN.place(a, (FX + 0.05, 4.95, 0.0), 'tianbao_peek', scale=1.02)
A_MAIN.breathe(a, mid11, (FX + 0.05, 4.95, 0.0), scale=1.02, bob=0.03, sway_deg=2.0, period=14)
A_MAIN.place(mid11, (FX + 0.05, 4.85, 0.08), 'tianbao_caught', scale=1.04)
A_MAIN.breathe(mid11, b, (FX + 0.05, 4.85, 0.0), scale=1.04, bob=0.06, sway_deg=3.5, period=10)
A_EXT1.place(a, (FX - 1.65, 4.5, 0.0), 'guard_alert', scale=1.02)
A_EXT1.breathe(a, b, (FX - 1.65, 4.5, 0.0), scale=1.02, bob=0.05, sway_deg=2.2, period=14, drift=(0.82, 0.18, 0.0))
A_EXT2.place(a, (FX + 1.75, 4.5, 0.0), 'guard_alert', scale=1.02)
A_EXT2.breathe(a, b, (FX + 1.75, 4.5, 0.0), scale=1.02, bob=0.05, sway_deg=2.2, period=14, drift=(-0.82, 0.18, 0.0))

# s12: "Dragged before the court, he didn't lie." — Courtroom wide: Tianbao kneeling upright, guards flanking
a, b = SH['s12']
hide_all_actors(a)
A_MAIN.place(a, (QX, 3.3, 0.0), 'tianbao_brave', scale=1.02)
A_MAIN.breathe(a, b, (QX, 3.3, 0.0), scale=1.02, bob=0.025, sway_deg=1.4, period=24)
A_SEC.place(a, (QX, 7.75, 0.92), 'inspector_poised', scale=1.14)
A_SEC.breathe(a, b, (QX, 7.75, 0.92), scale=1.14, bob=0.02, sway_deg=1.0, period=28)
A_EXT1.place(a, (QX - 1.55, 4.0, 0.0), 'guard_alert', scale=1.02)
A_EXT1.breathe(a, b, (QX - 1.55, 4.0, 0.0), scale=1.02, bob=0.02, sway_deg=1.0, period=26)
A_EXT2.place(a, (QX + 1.55, 4.0, 0.0), 'guard_alert', scale=1.02)
A_EXT2.breathe(a, b, (QX + 1.55, 4.0, 0.0), scale=1.02, bob=0.02, sway_deg=1.0, period=26)

# s13: "Tianbao bravely confessed his true feelings." — Intimate push-in on Tianbao
a, b = SH['s13']
hide_all_actors(a)
A_MAIN.place(a, (QX, 3.3, 0.0), 'tianbao_brave', scale=1.08)
A_MAIN.breathe(a, b, (QX, 3.3, 0.0), scale=1.08, bob=0.035, sway_deg=1.8, period=22, drift=(0, 0.08, 0.02))
A_SEC.place(a, (QX, 7.75, 0.92), 'inspector_poised', scale=1.14)

# s14: "Furious and humiliated, the inspector snapped." — Dramatic close-up of Inspector snapping into rage
a, b = SH['s14']
hide_all_actors(a)
A_SEC.place(a, (QX, 7.65, 0.92), 'inspector_furious', scale=1.18)
A_SEC.breathe(a, b, (QX, 7.65, 0.92), scale=1.18, bob=0.055, sway_deg=3.4, period=12, drift=(0, -0.25, 0.04))

# s15: "He ordered Tianbao to be beaten to death." — High-angle court: furious inspector pointing, guards closing in
a, b = SH['s15']
hide_all_actors(a)
A_SEC.place(a, (QX, 7.65, 0.92), 'inspector_furious', scale=1.18)
A_SEC.breathe(a, b, (QX, 7.65, 0.92), scale=1.18, bob=0.04, sway_deg=2.6, period=12)
A_MAIN.place(a, (QX, 3.3, 0.0), 'tianbao_brave', scale=1.0)
A_MAIN.breathe(a, b, (QX, 3.3, 0.0), scale=1.0, bob=0.02, sway_deg=1.8, period=16)
A_EXT1.place(a, (QX - 1.6, 3.5, 0.0), 'guard_alert', scale=1.04)
A_EXT1.breathe(a, b, (QX - 1.6, 3.5, 0.0), scale=1.04, bob=0.04, sway_deg=2.4, period=12, drift=(0.68, -0.1, 0.0))
A_EXT2.place(a, (QX + 1.6, 3.5, 0.0), 'guard_alert', scale=1.04)
A_EXT2.breathe(a, b, (QX + 1.6, 3.5, 0.0), scale=1.04, bob=0.04, sway_deg=2.4, period=12, drift=(-0.68, -0.1, 0.0))

# --- ACT III: THE UNDERWORLD VERDICT (s16..s22) ---
# s16: "In the underworld, judges mocked his death." — Jade-lit hall, 2 mocking judges flanking floating soul
a, b = SH['s16']
hide_all_actors(a)
A_MAIN.place(a, (UX, 3.8, 0.15), 'tianbao_soul', scale=1.02, shadow=False)
A_MAIN.breathe(a, b, (UX, 3.8, 0.15), scale=1.02, bob=0.08, sway_deg=2.0, period=24)
A_EXT1.place(a, (UX - 1.25, 5.2, 0.08), 'judge_mock', scale=1.04)
A_EXT1.breathe(a, b, (UX - 1.25, 5.2, 0.08), scale=1.04, bob=0.06, sway_deg=3.2, period=14)
A_EXT2.place(a, (UX + 1.25, 5.2, 0.08), 'judge_mock', scale=1.04)
A_EXT2.breathe(a, b, (UX + 1.25, 5.2, 0.08), scale=1.04, bob=0.06, sway_deg=-3.2, period=14)

# s17: "But the King of Hell saw the truth." — Yama towering on throne
a, b = SH['s17']
hide_all_actors(a)
A_SEC.place(a, (UX, 9.2, 0.78), 'yama_wise', scale=1.22)
A_SEC.breathe(a, b, (UX, 9.2, 0.78), scale=1.22, bob=0.035, sway_deg=1.4, period=24)
A_MAIN.place(a, (UX, 4.2, 0.18), 'tianbao_soul', scale=1.0, shadow=False)

# s18: "Tianbao had done no evil—he only loved." — Close-up on glowing pure soul of Tianbao
a, b = SH['s18']
hide_all_actors(a)
A_MAIN.place(a, (UX, 4.2, 0.22), 'tianbao_soul', scale=1.10, shadow=False)
A_MAIN.breathe(a, b, (UX, 4.2, 0.22), scale=1.10, bob=0.09, sway_deg=2.2, period=24, drift=(0, 0, 0.14))
A_SEC.place(a, (UX, 9.2, 0.78), 'yama_wise', scale=1.20)

# s19: "Moved by his purity, the King made him a god." — Yama raises golden tablet, Tianbao ascends in golden beam!
a, b = SH['s19']
hide_all_actors(a)
A_SEC.place(a, (UX + 0.72, 9.0, 0.88), 'yama_decree', scale=1.26)
A_SEC.breathe(a, b, (UX + 0.72, 9.0, 0.88), scale=1.26, bob=0.04, sway_deg=1.6, period=20)
A_MAIN.place(a, (UX - 0.28, 4.2, 0.18), 'tianbao_ascend', scale=1.08, shadow=False)
A_MAIN.breathe(a, b, (UX - 0.28, 4.2, 0.18), scale=1.08, bob=0.10, sway_deg=2.4, period=20, drift=(0.15, 0, 0.80))

# s20: "He became Tu'er Shen, the Rabbit God." — Back to Celestial Moon Gate, radiant transformation reveal
a, b = SH['s20']
hide_all_actors(a)
A_MAIN.place(a, (CX, 3.6, 0.34), 'tuer_serene', scale=1.18)
A_MAIN.breathe(a, b, (CX, 3.6, 0.34), scale=1.18, bob=0.08, sway_deg=2.2, period=24, drift=(0, -0.1, 0.10))

# s21: "Back then, 'rabbit' was slang for gay men." — Glowing Jade Rabbit Spirit center stage with Tu'er Shen behind
a, b = SH['s21']
hide_all_actors(a)
A_MAIN.place(a, (CX, 2.2, 0.20), 'rabbit_spirit', scale=1.18)
A_MAIN.breathe(a, b, (CX, 2.2, 0.20), scale=1.18, bob=0.16, sway_deg=3.5, period=16)
A_SEC.place(a, (CX, 4.9, 0.30), 'tuer_serene', scale=1.08)
A_SEC.breathe(a, b, (CX, 4.9, 0.30), scale=1.08, bob=0.05, sway_deg=1.6, period=24)

# s22: "His duty: to protect and bless same-sex couples." — Tu'er Shen blessing joyful couple under peach blossoms
a, b = SH['s22']
hide_all_actors(a)
A_MAIN.place(a, (CX, 4.3, 0.42), 'tuer_bless', scale=1.18)
A_MAIN.breathe(a, b, (CX, 4.3, 0.42), scale=1.18, bob=0.07, sway_deg=2.2, period=24, drift=(0, 0, 0.08))
A_SEC.place(a, (CX, 1.85, 0.18), 'couple_blessed', scale=1.02)
A_SEC.breathe(a, b, (CX, 1.85, 0.18), scale=1.02, bob=0.04, sway_deg=1.8, period=24)

# --- ACT IV: A LASTING LEGACY (s23..s29) ---
# s23: "Later, he appeared in a villager's dream." — Luminous Tu'er Shen floating above dreaming villager
a, b = SH['s23']
hide_all_actors(a)
A_MAIN.place(a, (TX - 0.1, 4.5, 0.85), 'tuer_dream', scale=1.12, shadow=False)
A_MAIN.breathe(a, b, (TX - 0.1, 4.5, 0.85), scale=1.12, bob=0.11, sway_deg=2.4, period=22)
A_SEC.place(a, (TX + 0.35, 1.8, 0.0), 'villager_sleep', scale=0.98)
A_SEC.breathe(a, b, (TX + 0.35, 1.8, 0.0), scale=0.98, bob=0.025, sway_deg=1.2, period=28)

# s24: "Touched, the locals built him a shrine." — Villagers gathering in awe before temple altar & incense
a, b = SH['s24']
hide_all_actors(a)
A_SEC.place(a, (TX - 1.1, 3.6, 0.0), 'villager_awe', scale=1.0)
A_SEC.breathe(a, b, (TX - 1.1, 3.6, 0.0), scale=1.0, bob=0.035, sway_deg=1.8, period=22, drift=(0.2, 0.3, 0.0))
A_EXT1.place(a, (TX + 1.1, 3.7, 0.0), 'villager_awe', scale=0.96)
A_EXT1.breathe(a, b, (TX + 1.1, 3.7, 0.0), scale=0.96, bob=0.035, sway_deg=-1.8, period=22, drift=(-0.2, 0.3, 0.0))
A_MAIN.place(a, (TX, 7.6, 1.12), 'tuer_serene', scale=0.88)
A_MAIN.breathe(a, b, (TX, 7.6, 1.12), scale=0.88, bob=0.03, sway_deg=1.2, period=28)

# s25: "Even after the empire banned his worship..." — Imperial decree scroll slams down in front of shrine
a, b = SH['s25']
hide_all_actors(a)
A_MAIN.place(a, (TX, 7.6, 1.12), 'tuer_serene', scale=0.90)
A_MAIN.breathe(a, b, (TX, 7.6, 1.12), scale=0.90, bob=0.02, sway_deg=1.0, period=28)

# s26: "His legend survived for over 300 years." — Edict vanishes, shrine & incense glow stronger with rabbit spirit
a, b = SH['s26']
hide_all_actors(a)
A_MAIN.place(a, (TX, 7.6, 1.14), 'tuer_serene', scale=0.96)
A_MAIN.breathe(a, b, (TX, 7.6, 1.14), scale=0.96, bob=0.05, sway_deg=1.8, period=24)
A_SEC.place(a, (TX, 4.4, 0.0), 'rabbit_spirit', scale=0.88)
A_SEC.breathe(a, b, (TX, 4.4, 0.0), scale=0.88, bob=0.14, sway_deg=3.0, period=18)

# s27: "Today, his temple still thrives in Taiwan." — Grand temple gate with glowing plaque & swaying lanterns
a, b = SH['s27']
hide_all_actors(a)
A_MAIN.place(a, (TX, 7.6, 1.14), 'tuer_bless', scale=0.98)
A_MAIN.breathe(a, b, (TX, 7.6, 1.14), scale=0.98, bob=0.05, sway_deg=1.8, period=24)
A_SEC.place(a, (TX - 1.3, 3.3, 0.0), 'couple_blessed', scale=0.92)
A_SEC.breathe(a, b, (TX - 1.3, 3.3, 0.0), scale=0.92, bob=0.03, sway_deg=1.4, period=24, drift=(0.2, 0.35, 0.0))
A_EXT1.place(a, (TX + 1.5, 4.0, 0.0), 'villager_awe', scale=0.95)
A_EXT1.breathe(a, b, (TX + 1.5, 4.0, 0.0), scale=0.95, bob=0.03, sway_deg=1.6, period=24, drift=(-0.15, 0.25, 0.0))

# s28: "Thousands visit to pray for true love." — Intimate view of blessed couple praying before glowing incense
a, b = SH['s28']
hide_all_actors(a)
A_SEC.place(a, (TX, 3.3, 0.0), 'couple_blessed', scale=1.06)
A_SEC.breathe(a, b, (TX, 3.3, 0.0), scale=1.06, bob=0.04, sway_deg=1.8, period=22, drift=(0, 0.22, 0.0))
A_MAIN.place(a, (TX, 7.6, 1.14), 'tuer_bless', scale=0.98)
A_MAIN.breathe(a, b, (TX, 7.6, 1.14), scale=0.98, bob=0.05, sway_deg=1.8, period=24)

# s29: "Turning a tragedy into eternal hope." — Epic pull-back & crane-up over lit Taiwan temple into starlit moon
a, b = SH['s29']
hide_all_actors(a)
A_MAIN.place(a, (TX, 7.4, 1.18), 'tuer_bless', scale=1.08)
A_MAIN.breathe(a, b, (TX, 7.4, 1.18), scale=1.08, bob=0.07, sway_deg=2.2, period=22, drift=(0, 0, 0.14))
A_SEC.place(a, (TX, 3.4, 0.0), 'couple_blessed', scale=0.98)
A_SEC.breathe(a, b, (TX, 3.4, 0.0), scale=0.98, bob=0.035, sway_deg=1.5, period=24)
A_EXT1.place(a, (TX - 1.9, 4.4, 0.0), 'villager_awe', scale=0.92)
A_EXT2.place(a, (TX + 1.9, 4.4, 0.0), 'villager_awe', scale=0.92)

# ---------------------------------------------------------------- 4. MOVING CAMERAS FOR ALL 29 SHOTS
# Format: sid: (lens_mm, [(t_rel, cam_pos, target_pos), ...], fstop)
CAMS = {
    # Act I
    's01': (28, [(0, (CX - 0.6, -2.6, 1.45), (CX, 4.2, 2.2)),     (1, (CX + 0.3, -1.2, 1.65), (CX, 4.2, 2.1))], 5.6),
    's02': (32, [(0, (CX + 0.7, -1.0, 1.35), (CX, 4.2, 2.1)),     (1, (CX - 0.5, -0.2, 1.55), (CX, 4.2, 2.3))], 4.0),
    's03': (34, [(0, (CX - 0.4, -1.5, 1.15), (CX, 3.2, 1.35)),    (1, (CX + 0.35, -0.7, 1.35), (CX, 3.6, 1.45))], 3.2),
    's04': (33, [(0, (CX - 0.15, -0.3, 1.25), (CX + 0.08, 3.2, 1.22)), (1, (CX + 0.22, 0.35, 1.32), (CX + 0.08, 3.2, 1.26))], 3.0),
    's05': (26, [(0, (FX - 1.2, -3.2, 2.65), (FX, 6.2, 1.75)),    (1, (FX + 0.4, -1.4, 1.75), (FX, 6.2, 1.55))], 6.3),
    's06': (40, [(0, (FX - 0.9, -0.1, 1.25), (FX - 0.2, 3.0, 1.15)), (1, (FX - 0.2, 0.55, 1.28), (FX - 0.2, 3.0, 1.18))], 2.8),
    's07': (40, [(0, (FX - 0.6, 5.2, 1.35), (FX + 0.1, 8.8, 1.30)), (1, (FX + 0.5, 5.8, 1.42), (FX + 0.0, 8.8, 1.32))], 3.2),
    's08': (32, [(0, (FX - 1.6, -0.8, 1.25), (FX + 0.1, 5.5, 1.20)), (1, (FX - 0.9, -0.1, 1.35), (FX + 0.3, 6.4, 1.25))], 4.5),
    # Act II
    's09': (36, [(0, (FX + 0.6, -0.2, 1.20), (FX - 0.1, 3.2, 1.15)), (1, (FX + 0.1, 0.75, 1.25), (FX, 3.6, 1.18))], 3.2),
    's10': (32, [(0, (FX - 1.8, 1.6, 1.25), (FX - 0.3, 5.2, 1.15)), (1, (FX - 0.5, 2.2, 1.22), (FX + 0.1, 5.3, 1.15))], 4.0),
    's11': (25, [(0, (FX + 0.35, 0.35, 1.38), (FX + 0.05, 4.9, 1.12)), (1, (FX - 0.25, 1.35, 1.28), (FX + 0.05, 4.9, 1.10))], 4.0),
    's12': (26, [(0, (QX - 1.0, -1.6, 2.15), (QX, 5.5, 1.45)),    (1, (QX + 0.7, -0.4, 1.75), (QX, 5.5, 1.35))], 5.6),
    's13': (45, [(0, (QX - 0.45, 0.45, 1.15), (QX, 3.3, 1.08)),   (1, (QX + 0.35, 1.05, 1.12), (QX, 3.3, 1.10))], 2.4),
    's14': (30, [(0, (QX + 0.55, 2.1, 1.55), (QX, 7.6, 2.35)),    (1, (QX - 0.40, 3.2, 1.72), (QX, 7.6, 2.45))], 3.5),
    's15': (28, [(0, (QX + 1.5, 0.0, 2.75), (QX, 4.8, 1.25)),     (1, (QX - 1.1, 0.9, 2.35), (QX, 4.6, 1.20))], 5.6),
    # Act III
    's16': (28, [(0, (UX - 0.8, -0.8, 1.55), (UX, 4.8, 1.35)),    (1, (UX + 0.8, 0.3, 1.45), (UX, 4.8, 1.35))], 4.5),
    's17': (36, [(0, (UX - 0.6, 4.6, 1.55), (UX, 9.2, 2.05)),     (1, (UX + 0.4, 5.4, 1.85), (UX, 9.2, 2.15))], 3.5),
    's18': (44, [(0, (UX + 0.5, 1.3, 1.28), (UX, 4.2, 1.22)),     (1, (UX - 0.4, 1.85, 1.36), (UX, 4.2, 1.30))], 2.4),
    's19': (26, [(0, (UX - 0.6, -1.2, 1.35), (UX, 6.2, 1.85)),    (1, (UX + 0.5, 0.0, 2.25), (UX, 6.2, 2.25))], 5.0),
    's20': (36, [(0, (CX - 0.9, -0.2, 1.35), (CX, 3.6, 1.45)),    (1, (CX + 0.9, 0.4, 1.52), (CX, 3.6, 1.50))], 3.2),
    's21': (42, [(0, (CX + 0.45, -0.45, 0.92), (CX, 2.3, 0.85)), (1, (CX - 0.45, 0.05, 1.02), (CX, 2.3, 0.88))], 2.8),
    's22': (32, [(0, (CX - 0.7, -1.6, 1.25), (CX, 3.0, 1.35)),    (1, (CX + 0.6, -0.8, 1.45), (CX, 3.2, 1.45))], 3.5),
    # Act IV
    's23': (34, [(0, (TX + 0.7, -1.2, 1.35), (TX, 3.6, 1.55)),    (1, (TX - 0.6, -0.4, 1.65), (TX, 3.8, 1.75))], 3.2),
    's24': (28, [(0, (TX - 1.0, -1.0, 1.65), (TX, 6.2, 1.75)),    (1, (TX + 0.6, 0.4, 1.55), (TX, 6.5, 1.75))], 5.0),
    's25': (34, [(0, (TX + 0.4, 0.2, 1.75), (TX, 4.2, 2.05)),     (1, (TX - 0.3, 1.0, 1.95), (TX, 4.2, 2.05))], 3.5),
    's26': (30, [(0, (TX - 0.8, 0.2, 1.25), (TX, 6.2, 1.65)),     (1, (TX + 0.7, 1.2, 1.55), (TX, 6.4, 1.75))], 4.5),
    's27': (26, [(0, (TX - 1.1, -1.8, 1.75), (TX, 7.6, 2.35)),    (1, (TX + 0.9, -0.4, 2.10), (TX, 7.8, 2.55))], 5.6),
    's28': (40, [(0, (TX + 0.55, 0.0, 1.22), (TX, 3.5, 1.18)),    (1, (TX - 0.45, 0.65, 1.28), (TX, 3.8, 1.22))], 2.8),
    's29': (24, [(0, (TX, 0.4, 1.55), (TX, 7.8, 2.10)),           (1, (TX + 0.4, -3.2, 3.85), (TX, 9.2, 3.65))], 6.3),
}

for sid, (lens, path, fstop) in CAMS.items():
    a, b = SH[sid]
    cd = bpy.data.cameras.new('CAM_' + sid)
    cd.lens = lens
    cd.sensor_fit = 'VERTICAL'
    cd.sensor_height = 36
    cd.clip_start = 0.05
    cd.clip_end = 250
    cam = bpy.data.objects.new('CAM_' + sid, cd)
    link(cam, True)
    tgt = empty('TGT_' + sid)
    con = cam.constraints.new('TRACK_TO')
    con.target = tgt
    con.track_axis = 'TRACK_NEGATIVE_Z'
    con.up_axis = 'UP_Y'
    cd.dof.use_dof = True
    cd.dof.focus_object = tgt
    cd.dof.aperture_fstop = fstop
    for tr_, pos, look in path:
        fr = a + int(round(tr_ * (b - a)))
        key(cam, 'location', fr, Vector(pos), 'BEZIER')
        key(tgt, 'location', fr, Vector(look), 'BEZIER')
    m = sc.timeline_markers.new(sid, frame=a)
    m.camera = cam
    if sid == 's01':
        sc.camera = cam
