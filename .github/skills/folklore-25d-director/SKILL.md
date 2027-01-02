---
name: folklore-25d-director
description: End-to-end production director for vertical 9:16 2.5D animated folklore Shorts/TikTok episodes in Blender 5.3.1, Python (PIL/NumPy), Whisper, and FFmpeg. Use when creating, upgrading, or auditing any episode under 2.5D_scripts/.
---

# Folklore 2.5D Shorts Production Director

## Standard Episode Folder Layout (`2.5D_scripts/<episode>/`)
- Input: `voice.wav` (required), optional `bgm.mp3`
- Generated pipeline scripts:
  1. `words.json` — Whisper word timestamps via `SSL_CERT_FILE=$(python3 -c "import certifi; print(certifi.where())") whisper voice.wav --model small --language en --word_timestamps True --output_format json` then `python3 ../../them/doi_moc.py voice.json words.json` (always verify/fix folklore proper nouns!).
  2. `make_textures.py` — Custom cultural murals/scrolls/screens (combine with real CC0 PBR textures via `../tools/polyhaven_assets.py`).
  3. `make_chars.py` — Illustrated 2D character sprites using `../tools/char_art.py` (`StoryPen`) or polished external PNGs (`polish_external_sprite`).
  4. `build_scene.py` — 5 distinct 3D sets spaced along X (`0, 40, 80, 120, 160`), ~24–28 dynamic camera shots synced to `words.json`, Blender 5.3.1 action-layer F-curve interpolation (`act.layers -> strips -> channelbags -> fcurves`), and `m.surface_render_method = 'BLENDED'`.
  5. `render_all.py` — On-twos EEVEE render (`step=2`, 15fps rendered -> 30fps playback) for fast turnaround.
  6. `make_final.py` — ASS burned-in word-highlighted captions (macOS: `Arial Black`/`Arial Bold` with `fontsdir='/System/Library/Fonts/Supplemental'`, Windows: `Segoe UI Black`) + fuller BGM mix.
  7. `make_covers.py` — Two `1080x1920` covers (`cover_youtube_shorts.png` high-CTR top banner, `cover_tiktok.png` 3:4 Profile Grid Safe Zone).
  8. `upload_info.txt` — Always saved automatically alongside both covers with YouTube Shorts titles/description/hashtags + TikTok description/hashtags.

## Audio Mixing Standards (Verified User Preference)
- Never leave BGM buried or rising uncontrollably across tracks:
  - Apply `dynaudnorm=f=250:g=15:p=0.50:m=4:s=10` to BGM first so crescendo tracks stay even.
  - Set BGM gain around `volume=0.18`–`0.22` (noticeably present, warm atmospheric bed).
  - Use gentle sidechain ducking from voice: `sidechaincompress=threshold=0.03:ratio=2.6:attack=40:release=320`.
  - Add smooth fade-in (1.2s) and fade-out (2.5s) and verify loudness at `0s / 30s / 60s / 80s` with `ffmpeg ... volumedetect`.

## Mandatory Visual QA Gate Before Full Render
- Render 5–6 key QA stills (one per set + hero close-up), stitch them into ONE contact sheet PNG, and visually inspect before rendering all ~1,500 frames.
- Check: (1) character feet sit squarely on contact shadows (`z0 = -0.10 * h`), (2) light beams sit BEHIND actors (`Y > actor_Y`), (3) mist/fog stays low (`z <= 0.60`), (4) no hair buns/accessories overlapping faces, (5) captions sit cleanly in the lower safe band without covering faces.
