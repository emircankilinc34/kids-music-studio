# Tamtam 3D test (Blender, $0)

The first real-3D test of Tamtam, the drum-belly hippo, built entirely from code in Blender 4.0.2 (Cycles, CPU, in the cloud container). No paid tool, no AI image or video model.

## What it is
- `source/tamtam3d.py` builds the character from soft primitive shapes (spheres, torus, cone, curve). The colours come from CHARACTER_BIBLE: coral #FF8A65, cream belly with 6 teal dots, a teal bandana.
- Modes:
  - `still`: hero shot, 1280×720.
  - `turnaround`: front, ¾, side and back, 720×900 each.
  - `bounce`: a 52-frame (about 2.2 s at 24 fps) belly-drum loop, 960×540.

```
SAMPLES=128 blender -b -P source/tamtam3d.py -- still OUTDIR
SAMPLES=64  blender -b -P source/tamtam3d.py -- turnaround OUTDIR
SAMPLES=32  blender -b -P source/tamtam3d.py -- bounce OUTDIR
ffmpeg -framerate 24 -i OUTDIR/bounce_%04d.png -vf hqdn3d,format=yuv420p -c:v libx264 -crf 18 bounce.mp4
```

## Limits (honest)
- The Ubuntu apt build of Blender has no OpenImageDenoise, so the renders carry light grain. A Blender build from blender.org, or a GPU, would remove it.
- It is a blockout: the primitives are not sculpted, there is no rig and no facial animation. This is enough to judge proportions, colour and appeal, not final quality.
- Render times on the cloud CPU: about 3 min for the hero at 128 samples, and about 25–45 s per animation frame.

Images and video are kept out of git (see .gitignore); only small PNG previews are committed.
