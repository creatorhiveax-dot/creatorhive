# The Drawer
48.5 s reel, 1080x1920. PR products that were never opened live in a creator's drawer. Handmade-looking 3D stop motion: every prop is modelled in `scene.py` (Blender's Python module, Cycles renderer), 12 poses per second. No image or video generators.

    uv venv --python 3.13 bl && uv pip install --python bl/bin/python bpy==5.2.6 numpy pillow
    python3 tex.py                                        # printed labels and signs
    RX=720 SPP=6 bl/bin/python scene.py phone             # picture on the phone's screen
    RX=720 SPP=6 bl/bin/python scene.py anim 0 582        # poses -> fr/ (resumable; split the range to run in parallel)
    python3 sound.py
    LANG_=hi python3 edit.py subs && LANG_=hi python3 edit.py the-drawer-hinglish.mp4     # LANG_=en for English
    python3 cover.py; python3 voice_script.py

`cues.py` is the timeline shared by picture, sound and subtitles. Rendered at 720x1280 and enlarged to 1080x1920 in `edit.py`. Voices are not included; see `VOICE_SCRIPT.md`.
