# rok-fashion-film-production
## cartoon-reel — « 3h07 » (RÖK, 2D Y2K cartoon, 9:16)

28 s vertical reel (1080×1920, 30 fps): Lou sleeps, Mia calls at 3:07 AM — the RÖK studded leather bag « Clou » is online, one piece only — Lou drops the phone, buys it half asleep (“VENDU. (à elle)”), end card with “Lien en bio”.

Original characters and drawings, all in SVG code (`index.html`, frame-exact `window.T(t)`). No voice yet: dialogue is in the captions.

- `index.html` — the animation (scenes, characters, captions)
- `sfx.py` — synthesizes the sound effects (numpy/scipy/soundfile)
- `render.js` — renders frames with Playwright + ffmpeg
- `shots.js` — stills for checking: `node shots.js 2 10.9 19.4`
- `build.sh` — full rebuild → `cartoon-reel/rok-3h07.mp4`

Requires: Node + Playwright (Chromium), ffmpeg, Python 3 with numpy, scipy, soundfile.
