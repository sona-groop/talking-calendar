# SPDX-License-Identifier: AGPL-3.0-or-later
# Talking Calendar. Copyright (C) 2026 Carol and Josh (jhdrummer3).
# Records what the holiday characters say, with Piper (a voice that runs on
# this computer). Run with Piper's own Python:
#   python celebration_voices.py en_US-libritts_r-medium.onnx OUTPUT_FOLDER
# Then tools/make_celebrations.py makes the finished sounds from them.
import os
import sys

import numpy as np
from piper import PiperVoice, SynthesisConfig

# name: speaker number, slowness (over 1 is slower), what they say
LINES = {
    "leprechaun": (735, 1.0, "Happy Saint Patrick's Day!"),
    "leprechaun_laugh": (735, 0.95, "Hee hee hee hee!"),
    "joker": (105, 1.05, "April Fools!"),
    "joker_laugh": (105, 0.9, "Ha ha ha ha ha!"),
    "bunny": (810, 1.35, "Happy Easter!"),
    "mom": (510, 1.15, "Happy Mother's Day!"),
    "dad": (330, 1.1, "Happy Father's Day!"),
    "ghost": (345, 1.45, "Boo! Happy Halloween!"),
    "vampire": (615, 1.15, "Mwah, ha, ha! Happy Halloween!"),
    "witch": (510, 1.3, "Hee hee hee! Happy Halloween!"),
    "monster": (870, 1.0, "Happy Halloween!"),
    "turkey_1": (435, 1.45, "Gobble gobble gobble! Happy Thanksgiving!"),
    "turkey_2": (735, 1.4, "Happy Thanksgiving!"),
    "turkey_3": (150, 1.5, "Happy Thanksgiving! Gobble gobble!"),
    "santa": (870, 0.95, "Ho! Ho! Ho! Merry Christmas!"),
}

# Some years needed a few tries (other speeds, or no hyphen) until a listening
# program understood them.
# The year, for the New Year's fireworks: "Happy New Year! Twenty twenty-seven!"
ONES = "zero one two three four five six seven eight nine".split()
TENS = {2: "twenty", 3: "thirty", 4: "forty", 5: "fifty"}
for y in range(2026, 2051):
    t, o = y // 10 % 10, y % 10
    LINES["year_%d" % y] = (510, 1.2, "Happy New Year! Twenty %s!" % (TENS[t] + ("-" + ONES[o] if o else "")))

voice = PiperVoice.load(sys.argv[1])
os.makedirs(sys.argv[2], exist_ok=True)
for name, (who, slow, words) in LINES.items():
    cfg = SynthesisConfig(speaker_id=who, length_scale=slow, noise_scale=0.7, noise_w_scale=0.7)
    x = np.concatenate([a.audio_float_array for a in voice.synthesize(words, cfg)])
    np.save(os.path.join(sys.argv[2], name + ".npy"), x)
    print(name, round(len(x) / 22050, 2))
