# Santa Got Scammed (Christmas 2026 reel)
48.6 s, 1080x1920, 30 fps. 24 December, 11:47 PM: Santa reports a crime. Every frame is drawn in the browser from `chars.js` and `film.js`; the sound is synthesised in `sound.py` (public-domain melodies, babble voices, no recorded narration).

    python3 render.py cues            # timing for the sound
    python3 sound.py                  # sound.wav
    python3 render.py full 0 1460 offer   # frames; split the range to run in parallel
    python3 render.py full 0 1460 plain   # version without the offer (only the end card, from frame 1320, differs)
    python3 render.py thumb           # thumbnail.jpg

Encode `fr_<variant>/%05d.jpg` at 30 fps with `sound.wav`, normalised to -14 LUFS. Captions and the DM reply are in `POST.md`.
The offer on version A is a suggestion and needs the founder's approval before posting.
