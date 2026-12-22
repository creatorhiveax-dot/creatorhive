"""Shared timeline for picture, sound and subtitles. Times in seconds; picture runs at 12 poses per second."""
FPS = 12
SHOTS = [('drop', 0), ('eyes', 4.0), ('friday', 7.4), ('bar1', 9.4), ('two', 11.6), ('bar2', 18.0), ('last', 20.3), ('bar3', 22.0), ('steps', 23.0), ('open2', 31.8), ('box', 36.0), ('room', 39.6), ('card', 43.2), ('loop', 46.0)]
END = 48.5
# start, end, who, English, Hinglish
SCRIPT = [
 (2.1, 3.7, 'candle', "Hi! She's making a video on me!", "Hi! Mera video banne wala hai!"),
 (5.6, 7.0, 'serum', "...She told us that too.", "...Humse bhi yahi bola tha."),
 (7.6, 9.2, 'candle', "No, really! It's going up Friday!", "Nahi, pakka! Friday ko post hai!"),
 (9.5, 11.2, 'bar', "Friday! She told ME Friday!", "Friday! Mujhe bhi Friday bola tha!"),
 (11.9, 13.2, 'candle', "How long have you been here?", "Aap yahan kab se ho?"),
 (13.7, 14.6, 'serum', "What month is it?", "Kaunsa mahina hai?"),
 (15.0, 15.6, 'candle', "December.", "December."),
 (16.6, 17.4, 'serum', "...Which year?", "...Kaunse saal ka?"),
 (18.2, 20.0, 'bar', "I'm fine. I expire in March.", "Theek hoon. March tak time hai."),
 (20.5, 21.8, 'serum', "That was LAST March.", "Woh PICHLA March tha."),
 (23.4, 24.4, 'serum', "Shh. She's coming.", "Shh. Woh aa rahi hai."),
 (25.5, 27.5, 'bar', "Pick me, pick me, pick me!", "Mujhe lo, mujhe lo, mujhe lo!"),
 (29.9, 31.4, 'bar', "...Every. Single. Day.", "...Roz. Sirf. Charger."),
 (33.2, 34.0, 'candle', "Wait. Me?", "Ruko. Main?"),
 (34.3, 35.4, 'serum', "Go. Don't look back.", "Jaa. Peeche mat dekhna."),
 (36.6, 37.4, 'candle', "...Another drawer?", "...Phir se drawer?"),
 (41.2, 42.6, 'candle', "She's making my video!", "Mera video ban raha hai!"),
 (46.9, 48.4, 'new', "Hi! She's making a video on me!", "Hi! Mera video banne wala hai!"),
]
# the storyteller: only speaks in the gaps between lines
STORY = [
 (0.0, 1.95, "A brand sent this candle to an influencer.", "Brand ne influencer ko yeh candle bheji."),
 (4.1, 5.5, "She forgot about it. Like all the others.", "Woh bhool gayi. Baaki sab ki tarah."),
 (28.0, 29.6, "She only wanted her charger.", "Usse toh sirf charger chahiye tha."),
 (31.95, 33.1, "So the brand took it back.", "Toh brand ne candle wapas le li."),
 (37.75, 39.55, "And sent it to a new creator.", "Aur ek naye creator ko bheji."),
 (39.65, 41.1, "She opened it. And hit record.", "Usne khola. Aur record dabaya."),
]
LINES = [(a, b, w, e) for a, b, w, e, h in SCRIPT]
# physical events used by both picture and sound
EV = dict(land=.75, hand_out=1.3, slam1=1.65, steps=[23.0, 23.6, 24.4], open1=24.9, grab=27.9, slam2=29.2, open2=31.9, grab2=32.9, lift2=35.2, flaps=37.8, flame=40.6, card=43.2, land2=46.35, slam3=46.65)
