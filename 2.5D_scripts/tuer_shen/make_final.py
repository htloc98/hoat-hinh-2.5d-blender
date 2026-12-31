"""Composite Tu'er Shen Blender frames (on-twos 15 fps -> 30 fps 1080x1920) with voice.wav,
dynamic 2-word highlighted ASS captions, and subtle Act title badges.
Run: python make_final.py
"""
import glob, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
WORDS = json.load(open(os.path.join(HERE, 'words.json'), encoding='utf-8'))['words']
VOICE = os.path.join(HERE, 'voice.wav')
OUT   = os.path.join(HERE, 'TuErShen_25D_Blender.mp4')
DUR   = 107.60
PUNCT = '.,!?;:…—"'

# Key words highlighted in warm gold
EMPH_WORDS = {
    'deity', 'war', 'storms', 'god', 'gay', 'love', "tu'er", 'shen', 'rabbit',
    'qing', 'dynasty', 'fujian', 'hu', 'tianbao', 'inspector', 'longing', 'fear',
    'manor', 'guards', 'court', 'bravely', 'confessed', 'furious', 'humiliated',
    'death', 'underworld', 'king', 'hell', 'truth', 'purity', 'slang', 'protect',
    'bless', 'same-sex', 'couples', 'dream', 'shrine', 'empire', 'banned',
    'legend', '300', 'years', 'temple', 'taiwan', 'thousands', 'pray', 'tragedy',
    'eternal', 'hope',
}

ACTS = [
    (0.00,   4.50, 'PART I  ·  THE FORBIDDEN CRUSH'),
    (33.85, 37.50, 'PART II  ·  THE TRAGEDY'),
    (57.81, 61.20, 'PART III  ·  THE UNDERWORLD VERDICT'),
    (84.29, 87.50, 'PART IV  ·  A LASTING LEGACY'),
]

def ass_time(t):
    t = max(0.0, t)
    h = int(t // 3600)
    m = int(t % 3600 // 60)
    s = t % 60
    return f'{h}:{m:02d}:{s:05.2f}'

def build_captions(path):
    groups, cur = [], []
    for i, w in enumerate(WORDS):
        cur.append(i)
        txt = w['word'].strip()
        if len(cur) >= 2 or (txt and txt[-1] in PUNCT):
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)

    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Segoe UI Black,92,&H00FFFFFF,&H00FFFFFF,&H00140F10,&H78000000,0,0,0,0,100,100,0,0,1,7,3,2,70,70,340,1
Style: Act,Segoe UI Semibold,40,&H0064D2FF,&H00FFFFFF,&H00120E14,&H80000000,1,0,0,0,100,100,3,0,1,4,2,8,60,60,150,1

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
            f.write(f"file '{p.replace(os.sep, '/')}'\nduration {2 / 30:.6f}\n")
        f.write(f"file '{fr[-1].replace(os.sep, '/')}'\n")
    return len(fr)

if __name__ == '__main__':
    os.chdir(HERE)
    dur = DUR
    out_path = OUT
    if len(sys.argv) >= 3 and sys.argv[1] == '--preview':
        dur = float(sys.argv[2])
        out_path = os.path.join(HERE, f'TuErShen_Preview_{int(round(dur))}s.mp4')
    build_captions('captions.ass')
    n = build_concat_list('frames.txt')
    print(f'Compositing {n} on-twos frames ({dur:.2f}s) -> {out_path}')
    vf = (
        "fps=30,scale=1080:1920:flags=lanczos,"
        "subtitles=captions.ass:fontsdir='C\\:/Windows/Fonts',"
        f"fade=t=in:st=0:d=0.45,fade=t=out:st={max(0.5, dur - 0.85):.2f}:d=0.85"
    )
    cmd = [
        'ffmpeg', '-y', '-v', 'error', '-stats',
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
