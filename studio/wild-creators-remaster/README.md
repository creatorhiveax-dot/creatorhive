# "Wild Creators" remaster

Improves an existing 720p reel (`input/source.mp4`, not kept in the repo): 1080x1920 upscale, a slow camera push and a punch-in on every cut,
colour grade, vignette and grain, a new animated end card, and a new soundtrack (documentary score, jungle ambience, effects)
under the narration, which was isolated from the source audio with ElevenLabs voice isolation (`input/voice_isolated.mp3`).

```bash
python3 remaster.py end                      # end card frames
python3 remaster.py frames 0 1383            # all frames (split into ranges to run in parallel)
python3 sound.py                             # sound.wav
python3 remaster.py encode                   # wild-creators-remaster-1080p.mp4
```
