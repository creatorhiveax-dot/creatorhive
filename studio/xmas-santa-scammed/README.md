# Santa Got Scammed (Christmas 2026 reel)
48.6 s, 1080x1920, 30 fps. 24 December, 11:47 PM: Santa reports a crime. Every frame is drawn in the browser from `chars.js` and `film.js`; the sound is synthesised in `sound.py` (public-domain melodies, no voices by default; lines and timings for a voice-over are in `VOICE_SCRIPT.md`).

    python3 render.py cues            # timing for the sound
    python3 sound.py                  # sound.wav, music and effects only (--babble adds the babble voices)
    python3 render.py full 0 1460 offer   # frames; split the range to run in parallel
    python3 render.py full 0 1460 plain   # version without the offer (only the end card, from frame 1320, differs)
    python3 render.py thumb           # thumbnail.jpg

Encode `fr_<variant>/%05d.jpg` at 30 fps with `sound.wav`, normalised to -14 LUFS. Captions and the DM reply are in `POST.md`.
Version A (with the offer) is the approved one to post; the founder approved the offer on 22 December 2026. Version B is a backup.

Voices: `audio/santa_voices_stem.mp3` (made by the founder in Muse from `VOICE_SCRIPT.md`). `python3 mix_voice.py` puts it over `sound.wav` as `final_mix.wav` and writes the loudness filter to `mix_filter.txt`; mux both onto version A for the final video.
