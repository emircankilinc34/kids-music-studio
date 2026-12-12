# Pilot 1 preview: "Tamtam's Rainy Day Band" (v0.1, code-made)

Made 12 Dec 2026 entirely in code. Cost: $0. No paid service, AI image/video/music tool, account, or sample library was used.

## What's in here
- `tamtams-rainy-day-band_preview_v0.1.mp4`: 1920×1080, 24 fps, 2:12, H.264 + AAC.
- `rainy-day-band_instrumental_v0.1.wav`: 48 kHz stereo, normalised to about −14 LUFS, true peak about −1.4 dBTP.
- `frames_overview.png`: one frame every 6 seconds.
- `source/music.py`: synthesizes every instrument from maths (sine waves, noise): ukulele-like plucks, bass, box drum, brushes, pot taps, claps, glockenspiel "Bay Bell", and a recorder-like lead that plays the vocal melody.
- `source/render.py`: draws the 5 characters and 4 settings as vector shapes (skia) and animates them in sync with the song's beat and lyric timing.

## What it is NOT
- **No singing yet.** The melody plays on an instrument and the lyrics appear as karaoke-style captions. Real vocals need a human singer or a licensed voice tool.
- Flat 2D vector style, not the 3D "clay-plush" look in the visual identity doc. This is a style and timing test, not the final look.
- Not reviewed against the full 100-point gate. Checked: frame-to-frame brightness (the only big jumps are 7 scene cuts, no flashing), loudness, and that the shots follow the storyboard.

## Changes from PILOT_EPISODES.md
- Verse 2 lyrics tightened for rhyme ("shh!" / "in a rush").
- The Bay Bell plays as quarter-quarter-half-half so the lighthouse glow stays slow (under 2 changes per second).
