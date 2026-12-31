"""Composite Doc Cuoc Blender frames (on-twos 15 fps -> 30 fps 1080x1920) with voice.wav,
dynamic 2-word highlighted ASS captions, and Act title badges.
Run: python make_final.py
     python make_final.py --preview 16
"""
import glob, json, os, shutil, subprocess, sys

HERE  = os.path.dirname(os.path.abspath(__file__))
WORDS = json.load(open(os.path.join(HERE, 'words.json'), encoding='utf-8'))['words']
VOICE = os.path.join(HERE, 'voice.wav')
OUT   = os.path.join(HERE, 'DocCuoc_25D_Blender.mp4')
DUR   = 97.60
PUNCT = '.,!?;:…—"'

# Locate ffmpeg automatically even if not in default shell PATH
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

# Key mythological & emotional words highlighted in warm gold
EMPH_WORDS = {
    'vietnamese', 'folklore', 'striking', 'deity', 'majestic', 'complete',
    'giant', 'half', 'body', 'leg', 'arm', 'face', 'doc', 'cuoc', 'one-legged',
    'god', 'worshipped', 'coast', 'sam', 'son', 'missing', 'brutal', 'story',
    'villagers', 'fiercest', 'protector', 'friend', 'disaster', 'struck',
    'sea', 'monsters', 'terrorized', 'fishermen', 'ruthless', 'invaders',
    'attacked', 'village', 'land', 'strong', 'choice', 'massive', 'axe',
    'swung', 'split', 'ashore', 'crush', 'leaped', 'ocean', 'waves', 'fought',
    'relentlessly', 'battled', 'peace', 'restored', 'sacrifice', 'saved',
    'temple', 'cliff', 'beach', 'pray', 'voyage', 'perfection', 'divinity',
    'whole', 'heart',
}

ACTS = [
    (0.00,  4.00, 'PART I  ·  THE HALF-BODIED GIANT'),
    (25.27, 28.70, 'PART II  ·  AN IMPOSSIBLE CHOICE'),
    (50.19, 53.80, 'PART III  ·  THE ULTIMATE SACRIFICE'),
    (74.33, 78.00, 'PART IV  ·  PROTECTOR OF THE SEA'),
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
    # Use relative paths inside HERE so spaces in folder name ('doc cuoc') never break FFmpeg concat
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
        out_path = os.path.join(HERE, f'DocCuoc_Preview_{int(round(dur))}s.mp4')
    build_captions('captions.ass')
    n = build_concat_list('frames.txt')
    ffmpeg = find_ffmpeg()
    print(f'Compositing {n} on-twos frames ({dur:.2f}s) -> {out_path}')
    vf = (
        "fps=30,scale=1080:1920:flags=lanczos,"
        "subtitles=captions.ass:fontsdir='C\\:/Windows/Fonts',"
        f"fade=t=in:st=0:d=0.45,fade=t=out:st={max(0.5, dur - 0.85):.2f}:d=0.85"
    )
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
