# TurboHire x Vivek Jaglan: branded 9:16 reel

Turns the 16:9 TurboHire reel (`assets/video/turbohire-reel.mp4` on the site) into a branded 1080x1920 reel for Instagram and LinkedIn:
blurred background, hook headline, the full video in the middle (so none of its graphics are cropped), creator credit, word-timed captions,
a "campaign by" CreatorChahiye mark and a 2.6 s end card. Audio is the original track, loudness-normalised, plus a short sting under the logo.

```bash
git show origin/main:assets/video/turbohire-reel.mp4 > /tmp/turbohire-reel.mp4
python3 make.py /tmp/turbohire-reel.mp4 all
```
