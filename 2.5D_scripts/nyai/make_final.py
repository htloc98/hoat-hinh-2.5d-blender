"""Composite Nyai Roro Kidul Blender frames (on-twos 15 fps -> 30 fps 1080x1920) with voice.wav,
fuller dynamically leveled background music (Patrick Patrikios - Voices.mp3 at clearly audible 0.20
level after dynaudnorm + gentle sidechain ducking ratio=2.6 so BGM carries strong presence under
clear narration!), dynamic 2-word highlighted ASS captions, and Act title badges.
Run: python3 make_final.py
     python3 make_final.py --preview 16
"""
import glob, json, os, platform, shutil, subprocess, sys

HERE  = os.path.dirname(os.path.abspath(__file__))
WORDS = json.load(open(os.path.join(HERE, 'words.json'), encoding='utf-8'))['words']
VOICE = os.path.join(HERE, 'voice.wav')
BGM   = os.path.join(HERE, 'bgm.mp3')
OUT   = os.path.join(HERE, 'Nyai_25D_Blender.mp4')
DUR   = 98.90
PUNCT = '.,!?;:…—"'


def find_ffmpeg():
    p = shutil.which('ffmpeg')
    if p:
        return p
    cand = os.path.expandvars(
        r'%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin\ffmpeg.exe'
    )
    if os.path.exists(cand):
        return cand
    return 'ffmpeg'


def get_font_cfg():
    if platform.system() == 'Darwin':
        return 'Arial Black', 'Arial Bold', '/System/Library/Fonts/Supplemental'
    if platform.system() == 'Windows':
        return 'Segoe UI Black', 'Segoe UI Semibold', r'C\:/Windows/Fonts'
    return 'DejaVu Sans', 'DejaVu Sans', '/usr/share/fonts'


# Key Indonesian folklore & dramatic words highlighted in warm gold
EMPH_WORDS = {
    'beaches', 'southern', 'java', 'chilling', 'warning', 'never', 'green',
    'survival', 'terrifying', 'deity', 'nyai', 'roro', 'kidul', 'queen', 'sea',
    'cursed', 'princess', 'banished', 'kingdom', 'leaped', 'ocean', 'healed',
    'crowned', 'palace', 'indian', 'silk', 'emerald', 'waves', 'storms',
    'spirits', 'ancient', 'javanese', 'kings', 'mystical', 'protection',
    'spot', 'instantly', 'rogue', 'wave', 'drag', 'sunken', 'forever', 'drown',
    'claim', 'eternal', 'servant', 'unlucky', 'captive', 'consort', 'taboo',
    'seriously', 'hotel', 'room', '308', 'empty', 'reserved', 'science',
    'drownings', 'deadly', 'rip', 'currents', 'test', 'swim', 'shirt', 'home',
}

ACTS = [
    (0.00,  3.10, 'PART I  ·  THE FORBIDDEN COLOR'),
    (25.49, 29.00, 'PART II  ·  THE UNDERWATER KINGDOM'),
    (52.35, 55.60, 'PART III  ·  THE DEADLY MISTAKE'),
    (75.73, 79.10, 'PART IV  ·  A LIVING LEGEND'),
]


def ass_time(t):
    t = max(0.0, t)
    h = int(t // 3600)
    m = int(t % 3600 // 60)
    s = t % 60
    return f'{h}:{m:02d}:{s:05.2f}'


def build_captions(path, cap_font, act_font):
    groups, cur = [], []
    for i, w in enumerate(WORDS):
        cur.append(i)
        txt = w['word'].strip()
        if len(cur) >= 2 or (txt and txt[-1] in PUNCT):
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)

    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{cap_font},92,&H00FFFFFF,&H00FFFFFF,&H00140F10,&H78000000,1,0,0,0,100,100,0,0,1,7,3,2,70,70,340,1
Style: Act,{act_font},40,&H0064D2FF,&H00FFFFFF,&H00120E14,&H80000000,1,0,0,0,100,100,3,0,1,4,2,8,60,60,150,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    for t0, t1, title in ACTS:
        fade = r'{\fad(300,350)}'
        lines.append(f'Dialogue: 1,{ass_time(t0)},{ass_time(t1)},Act,,0,0,0,,{fade}{title}')

    for gi, g in enumerate(groups):
        t0 = max(0.0, WORDS[g[0]]['start'] - 0.05)
        t1 = WORDS[groups[gi + 1][0]]['start'] - 0.05 if gi + 1 < len(groups) else WORDS[g[-1]]['end'] + 0.6
        t1 = min(t1, WORDS[g[-1]]['end'] + 0.50)
        parts = []
        for k in g:
            raw = WORDS[k]['word'].strip()
            clean = raw.strip(PUNCT)
            if clean.lower() in EMPH_WORDS:
                parts.append(r'{\c&H38C8FF&}' + raw + r'{\c&HFFFFFF&}')
            else:
                parts.append(raw)
        pop = r'{\fscx88\fscy88\t(0,95,\fscx100\fscy100)}'
        lines.append(f'Dialogue: 0,{ass_time(t0)},{ass_time(t1)},Cap,,0,0,0,,{pop}' + ' '.join(parts))

    with open(path, 'w', encoding='utf-8-sig') as f:
        f.write(head + '\n'.join(lines) + '\n')


def build_concat_list(path):
    fr = sorted(glob.glob(os.path.join(HERE, 'frames', 'f_*.png')))
    if not fr:
        sys.exit('ERROR: No rendered frames found in frames/f_*.png. Run Blender render first!')
    with open(path, 'w', encoding='utf-8') as f:
        for p in fr:
            rel = os.path.relpath(p, HERE).replace(os.sep, '/')
            f.write(f"file '{rel}'\nduration {2 / 30:.6f}\n")
        rel_last = os.path.relpath(fr[-1], HERE).replace(os.sep, '/')
        f.write(f"file '{rel_last}'\n")
    return len(fr)


if __name__ == '__main__':
    os.chdir(HERE)
    dur = DUR
    out_path = OUT
    if len(sys.argv) >= 3 and sys.argv[1] == '--preview':
        dur = float(sys.argv[2])
        out_path = os.path.join(HERE, f'Nyai_Preview_{int(round(dur))}s.mp4')
    cap_font, act_font, fontsdir = get_font_cfg()
    build_captions('captions.ass', cap_font, act_font)
    n = build_concat_list('frames.txt')
    ffmpeg = find_ffmpeg()
    has_bgm = os.path.exists(BGM)
    print(f'Compositing {n} on-twos frames ({dur:.2f}s, bgm={has_bgm}) -> {out_path}')

    vf = (
        "fps=30,scale=1080:1920:flags=lanczos,"
        f"subtitles=captions.ass:fontsdir='{fontsdir}',"
        f"fade=t=in:st=0:d=0.45,fade=t=out:st={max(0.5, dur - 0.85):.2f}:d=0.85"
    )

    if has_bgm:
        # Fuller, clearly audible BGM mix (~0.20 after dynamic leveling, gentle sidechain ducking ratio=2.6)
        fade_out_st = max(0.5, dur - 1.80)
        fc = (
            f"[0:v]{vf}[vout];"
            "[1:a]aresample=48000,aformat=channel_layouts=stereo,asplit=2[vo_mix][vo_sc];"
            "[2:a]aresample=48000,aformat=channel_layouts=stereo,"
            "dynaudnorm=f=250:g=15:p=0.50:m=4:s=10,"
            "volume=0.20,"
            f"afade=t=in:st=0:d=1.0,afade=t=out:st={fade_out_st:.2f}:d=1.80[bgm_lvl];"
            "[bgm_lvl][vo_sc]sidechaincompress=threshold=0.03:ratio=2.6:attack=40:release=320[bgm_duck];"
            "[vo_mix][bgm_duck]amix=inputs=2:duration=first:normalize=0[aout]"
        )
        cmd = [
            ffmpeg, '-y', '-v', 'error', '-stats',
            '-f', 'concat', '-safe', '0', '-i', 'frames.txt',
            '-i', VOICE,
            '-stream_loop', '-1', '-i', BGM,
            '-filter_complex', fc,
            '-map', '[vout]', '-map', '[aout]',
            '-t', str(dur),
            '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
            '-pix_fmt', 'yuv420p', '-r', '30',
            '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
            '-movflags', '+faststart',
            out_path,
        ]
    else:
        cmd = [
            ffmpeg, '-y', '-v', 'error', '-stats',
            '-f', 'concat', '-safe', '0', '-i', 'frames.txt',
            '-i', VOICE,
            '-vf', vf,
            '-map', '0:v', '-map', '1:a',
            '-t', str(dur),
            '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
            '-pix_fmt', 'yuv420p', '-r', '30',
            '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
            '-movflags', '+faststart',
            out_path,
        ]

    r = subprocess.run(cmd)
    print('EXIT', r.returncode, out_path)
    sys.exit(r.returncode)
