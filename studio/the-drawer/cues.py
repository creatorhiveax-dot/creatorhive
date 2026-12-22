"""Shared timeline for picture, sound and subtitles. Times in seconds; picture runs at 12 poses per second."""
FPS = 12
SHOTS = [('drop', 0), ('eyes', 4.0), ('friday', 7.4), ('bar1', 9.4), ('two', 11.6), ('bar2', 18.0), ('last', 20.3), ('bar3', 22.0), ('steps', 23.0), ('open2', 31.8), ('box', 36.0), ('room', 39.6), ('card', 43.2), ('loop', 46.0)]
END = 48.5
LINES = [  # start, end, who, text
 (2.1, 3.7, 'candle', "Hi! I'm here for the video."),
 (5.6, 7.0, 'serum', "...Yeah. We all were."),
 (7.6, 9.2, 'candle', "No, she's posting me Friday."),
 (9.5, 11.2, 'bar', "Friday! She said FRIDAY!"),
 (11.9, 13.2, 'candle', "How long have you been here?"),
 (13.7, 14.6, 'serum', "What month is it?"),
 (15.0, 15.6, 'candle', "December."),
 (16.6, 17.4, 'serum', "...Which one?"),
 (18.2, 20.0, 'bar', "I'm fine. I've got till March."),
 (20.5, 21.8, 'serum', "That was last March."),
 (23.4, 24.4, 'serum', "Shh. She's coming."),
 (25.5, 27.5, 'bar', "Pick me, pick me, pick me..."),
 (29.9, 31.4, 'bar', "...He goes out every day."),
 (33.2, 34.0, 'candle', "Wait. Me?"),
 (34.3, 35.4, 'serum', "Go. Don't look back."),
 (36.6, 37.4, 'candle', "...Not again."),
 (41.2, 42.6, 'candle', "She read the label."),
 (46.9, 48.4, 'new', "Hi! I'm here for the video."),
]
# physical events used by both picture and sound
EV = dict(land=.75, hand_out=1.3, slam1=1.65, steps=[23.0, 23.6, 24.4], open1=24.9, grab=27.9, slam2=29.2, open2=31.9, grab2=32.9, lift2=35.2, flaps=37.8, flame=40.6, card=43.2, land2=46.35, slam3=46.65)
