"""Writes VOICE_SCRIPT.md from cues.py."""
from cues import *
HOW = ['bright, first day at a new job', 'tired, flat, long pause before it', 'still cheerful, slightly nervous', 'laughing, half broken', 'small, worried', 'casual', 'simple', 'dead serious, quiet', 'proud, a bit too fast', 'gentle, almost kind', 'whisper', 'getting faster and louder', 'jealous, heartbroken', 'cannot believe it', 'prison-movie serious', 'tiny, scared', 'so happy, almost crying', 'exactly like the first line']
STY = ['calm, like starting a bedtime story', 'plain, a little sad', 'dry', 'matter of fact', 'a little hope', 'warm smile']
WHO = dict(candle='CANDLE', serum='SERUM', bar='PROTEIN BAR', new='NEW PRODUCT')
ALL = sorted([(a, b, WHO[w], e, h, q) for (a, b, w, e, h), q in zip(SCRIPT, HOW)] + [(a, b, 'STORYTELLER', e, h, q) for (a, b, e, h), q in zip(STORY, STY)])
o = '''# The Drawer: voice script

Pick one language and record everything in it. Best option: you and one or two friends on a phone. Quiet room, phone about 20 cm away, no music playing. Speak normally, never "cartoon". One file per person, about 1 second of silence between lines, two takes of each line.

- **STORYTELLER**: calm and close to the mic. The founder's own voice would suit this best.
- **CANDLE**: young, warm, hopeful
- **SERUM**: low, slow, tired, seen everything
- **PROTEIN BAR**: jumpy, slightly unhinged
- **NEW PRODUCT**: a different cheerful voice, one line at the end

| Start | End | Who | Hinglish | English | How |
|---|---|---|---|---|---|
''' + ''.join(f'| {a:.1f} | {b:.1f} | {w} | {h} | {e} | {q} |\n' for a, b, w, e, h, q in ALL)
for name, k in (('Hinglish', 4), ('English', 3)):
    o += f'''
## Muse prompt, {name}

```text
Generate only the voice audio for this script as one MP3, 48.5 seconds long. No music, no sound effects.
Language: {'Hinglish (Hindi with everyday English words), natural Indian speech' if k == 4 else 'simple English, natural Indian accent'}.
Natural human acting, like a quiet indie film. Not cartoon voices, not announcer voices.
STORYTELLER: man, calm, close to the mic. CANDLE: young woman, warm, hopeful. SERUM: older man, low, slow, tired. PROTEIN BAR: man, jumpy, slightly unhinged. NEW PRODUCT: young man, cheerful.
Say only these lines, word for word, each inside its time window (seconds). Silence everywhere else.

''' + ''.join(f'{r[0]:.1f} - {r[1]:.1f}  {r[2]}: "{r[k]}" ({r[5]})\n' for r in ALL) + '```\n'
open('VOICE_SCRIPT.md', 'w').write(o)
