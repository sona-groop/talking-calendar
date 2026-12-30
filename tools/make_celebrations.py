#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
# Talking Calendar. Copyright (C) 2026 Carol and Josh (jhdrummer3).
"""Makes the holiday celebration sounds: 24-bit, 48,000 Hz, stereo WAV.

  python3 tools/make_celebrations.py VOICE_FOLDER RECORDING_FOLDER [name ...]
VOICE_FOLDER comes from tools/celebration_voices.py. RECORDING_FOLDER holds
the free recordings named in CREDITS.txt: end.wav, nijmegen.wav, turkey.wav and
wolf.wav. Needs numpy, scipy and soundfile. All other sounds are made here.
"""
import os
import sys
from fractions import Fraction

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt

R = 48000
VOICES, RECS = sys.argv[1:3]
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sounds")
rng = np.random.default_rng(1225)


def T(s):
    return np.arange(int(R * s)) / R


def filt(x, kind, f, order=2):
    return sosfilt(butter(order, f, kind, fs=R, output="sos"), x)


def fade(x, a=0.005, b=0.02):
    x = x.copy()
    a, b = max(1, int(R * a)), max(1, int(R * b))
    x[:a] *= np.linspace(0, 1, a)
    x[-b:] *= np.linspace(1, 0, b)
    return x


def tone(f, s, rate=0.0, kind="sine"):
    t = T(s)
    ph = 2 * np.pi * (np.cumsum(np.broadcast_to(f, t.shape)) / R)
    w = np.sin(ph)
    if kind == "reed":
        w = np.tanh(3 * (w + 0.5 * np.sin(2 * ph)))
    if kind == "flute":
        w = w + 0.25 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph)
    return fade(w * np.exp(-t * rate), 0.006, 0.03)


def bell(f, s, rate=5.0):
    t = T(s)
    return fade((np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-2 * rate * t)
                 + 0.3 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-3 * rate * t)) / 1.8 * np.exp(-rate * t), 0.001)


def pluck(f, s, bright=0.5):
    n = int(R / f)
    buf = filt(rng.standard_normal(n * 4), "low", 1500 + 6000 * bright)[-n:]
    out = np.empty(int(R * s))
    for i in range(0, len(out), n):
        k = min(n, len(out) - i)
        out[i:i + k] = buf[:k]
        buf = 0.996 * 0.5 * (buf + np.roll(buf, 1))
    return fade(out / np.abs(out).max(), 0.001, 0.1)


def note(n):
    """Pitch from a piano key number: 69 is A, 440."""
    return 440.0 * 2 ** ((n - 69) / 12)


def voice(name, pitch=1.0):
    """The recorded line, higher (over 1) or deeper (under 1), at one loudness."""
    x = np.load(os.path.join(VOICES, name + ".npy")).astype(float)
    f = Fraction(R / 22050 / pitch).limit_denominator(400)
    x = resample_poly(x, f.numerator, f.denominator)
    k = np.flatnonzero(np.abs(x) > 0.015 * np.abs(x).max())
    x = filt(x[max(0, k[0] - 1500):k[-1] + 5000], "high", 70)
    loud = np.sqrt((x[np.abs(x) > 0.03 * np.abs(x).max()] ** 2).mean())
    return fade(np.tanh(x / loud * 0.3), 0.005, 0.05)


def room(x, seconds, wet):
    t = T(seconds)
    ir = filt(rng.standard_normal(len(t)), "low", 5000) * np.exp(-5 * t / seconds)
    w = fftconvolve(x, ir / np.sqrt((ir ** 2).sum()))
    w[:len(x)] += 0
    d = np.concatenate([x, np.zeros(len(w) - len(x))])
    return d * (1 - wet * 0.4) + w * wet


def rec(name, a=0.0, b=None):
    x, r = sf.read(os.path.join(RECS, name + ".wav"), always_2d=True)
    assert r == R
    x = x[int(a * R):int(b * R) if b else None]
    return x[:, [0, -1]] / np.abs(x).max()


class Mix:
    def __init__(self, seconds):
        self.b = np.zeros((int(R * seconds), 2))

    def put(self, at, x, vol=1.0, pan=0.0):
        """pan: -1 is left, 1 is right."""
        if x.ndim == 1:
            a = (pan + 1) * np.pi / 4
            x = np.stack([x * np.cos(a), x * np.sin(a)], 1) * 1.2
        i = int(at * R)
        k = min(len(x), len(self.b) - i)
        self.b[i:i + k] += x[:k] * vol
        return at + len(x) / R


def rocket(s):
    t = T(s)
    f = 700 * (3.2 ** (t / s)) + 25 * np.sin(2 * np.pi * 23 * t)
    hiss = filt(rng.standard_normal(len(t)), "high", 3000) * 0.12
    return fade((np.sin(2 * np.pi * np.cumsum(f) / R) * 0.35 + hiss) * np.linspace(0.9, 0.35, len(t)), 0.03, 0.06)


def burst(s=3.0, deep=55):
    """A shell going off: a crack, a deep boom, an echo and falling crackle."""
    t = T(s)
    n = rng.standard_normal(len(t))
    crack = filt(n, "high", 900) * np.exp(-t * 28) * 0.7
    boom = filt(n, "low", 160, 3) * np.exp(-t * 4) * 3.2
    thump = np.sin(2 * np.pi * (deep * t + 18 * (1 - np.exp(-t * 14)) / 14)) * np.exp(-t * 5)
    w = crack + boom + thump
    echo = filt(w, "low", 700) * 0.35
    d = int(0.31 * R)
    w[d:] += echo[:-d]
    for _ in range(int(rng.integers(40, 90))):
        p = int(rng.uniform(0.35, s - 0.4) * R)
        k = int(R * rng.uniform(0.003, 0.012))
        w[p:p + k] += filt(rng.standard_normal(k), "high", 2500) * np.exp(-np.linspace(0, 5, k)) * rng.uniform(0.1, 0.4) * np.exp(-p / R / s * 1.5)
    return fade(np.tanh(w * 1.1), 0.001, 0.4)


def fireworks(seed, bed, bed_vol, shells, seconds):
    global rng
    rng = np.random.default_rng(seed)
    m = Mix(seconds)
    bed = np.stack([fade(bed[:, 0], 0.2, 1.5), fade(bed[:, 1], 0.2, 1.5)], 1)
    m.put(0, bed, bed_vol)
    for at, pan, whistle, deep, vol in shells:
        if whistle:
            m.put(at - whistle, rocket(whistle), 0.5 * vol, pan * 0.8)
        m.put(at, burst(3.0, deep), 0.75 * vol, pan)
    return m


def new_years_day():
    s = [(1.2, -0.5, 1.1, 50, 1), (2.4, 0.6, 1.0, 60, .9), (3.4, 0, .9, 45, 1), (4.3, -.8, .7, 65, .8), (4.7, .8, 0, 60, .8), (5.5, -.2, .8, 48, 1),
         (6.0, .4, 0, 62, .8), (6.3, -.6, 0, 55, .9), (6.6, .7, 0, 50, .9), (6.9, 0, 0, 42, 1.1)]
    return fireworks(11, rec("end", 2, 10.5), 0.8, s, 10)


def independence_day():
    s = [(0.9, .5, .8, 48, 1), (1.7, -.6, .7, 60, .9), (2.2, .1, 0, 52, .9), (3.4, -.3, 1.1, 44, 1.1), (4.1, .8, 0, 64, .7), (4.4, -.8, 0, 64, .7),
         (4.7, .5, 0, 60, .8), (5.0, -.5, 0, 58, .8), (5.9, 0, .9, 46, 1.1), (6.5, .6, 0, 55, .9), (6.7, -.6, 0, 52, .9), (7.0, .2, 0, 45, 1), (7.3, 0, 0, 40, 1.2)]
    return fireworks(1776, rec("nijmegen", 76, 86), 0.7, s, 10.5)


def year():
    """Four rockets that burst into the four numbers of the year."""
    m = Mix(4.6)
    for i in range(4):
        m.put(i * .6, rocket(.5), .3, -.7 + i * .45)
        m.put(.5 + i * .6, burst(2.2, 60 - 5 * i), .55, -.7 + i * .45)
        for j, n in enumerate((72, 76, 79, 84)):   # a bright sparkle, higher each time
            m.put(.55 + i * .6 + j * .05, bell(note(n + (0, 2, 4, 5)[i] + 12), 1.4, 4), .13, -.7 + i * .45)
    return m


def valentines():
    m = Mix(7.2)
    for i in range(4):   # a heartbeat
        for d, v in ((0, 1), (0.24, 0.7)):
            m.put(0.1 + i * 0.85 + d, tone(np.linspace(75, 45, int(R * .22)), .22, 12), 0.9 * v)
    for i, n in enumerate((60, 64, 67, 72, 76, 79, 84, 88)):   # a harp
        m.put(0.3 + i * 0.09, pluck(note(n), 2.2, .4), 0.28, -0.7 + i * 0.2)
    t = T(1.0)   # the bow is pulled back
    ticks = (np.sin(2 * np.pi * np.cumsum(18 + 30 * t) / R) > 0.97) * rng.standard_normal(len(t))
    m.put(1.9, fade(filt(ticks, "band", [500, 2500]) * 1.2 + filt(rng.standard_normal(len(t)), "band", [300, 900]) * 0.12 * t, .1), 0.8, -0.8)
    m.put(3.05, pluck(110, .5, .9), 0.8, -0.8)   # twang
    t = T(0.55)
    whoosh = filt(rng.standard_normal(len(t)), "band", [900, 5000]) * np.sin(np.pi * t / .55) ** 2
    p = np.linspace(-0.9, 0.7, len(t)); a = (p + 1) * np.pi / 4
    m.put(3.1, np.stack([whoosh * np.cos(a), whoosh * np.sin(a)], 1), 0.9)
    m.put(3.62, tone(np.linspace(160, 60, int(R * .2)), .2, 12), 0.8, .6)   # it finds a heart
    for i, n in enumerate((72, 76, 79, 84, 88, 91, 96)):
        m.put(3.68 + i * 0.07, bell(note(n), 2.4, 2), 0.24, .6 - i * 0.2)
    for i in range(14):
        m.put(4.2 + rng.uniform(0, 1.6), bell(rng.uniform(2500, 5000), .5, 9), 0.07, rng.uniform(-.9, .9))
    return m


def st_patricks():
    m = Mix(6.6)
    at = 0.05   # a little jig on a tin whistle
    for n, d in ((74, 1), (78, 1), (81, 1), (83, 1), (81, 1), (78, 1), (76, 1), (79, 1), (83, 1), (86, 3)):
        s = d * 0.125
        vib = 1 + 0.004 * np.sin(2 * np.pi * 6 * T(s))
        m.put(at, tone(note(n) * vib, s, 1, "flute"), 0.3, -0.3)
        m.put(at, filt(rng.standard_normal(1500), "low", 400) * np.exp(-np.linspace(0, 6, 1500)), 0.6, .3)
        at += s
    end = m.put(at + .1, room(voice("leprechaun", 1.22), .5, .12), 1.15)
    m.put(end - .35, voice("leprechaun_laugh", 1.3), 0.7, .3)
    for i in range(16):   # the pot of gold
        m.put(end - .3 + i * .07, bell(rng.uniform(2400, 3600), .35, 13), 0.13, rng.uniform(-.7, .7))
    return m


def april_fools():
    m = Mix(6.0)
    t = T(.7)
    m.put(0.05, tone(450 * 4 ** (t / .7), .7, 0, "flute"), 0.3, -.4)   # slide whistle
    t = T(.5)
    m.put(.8, tone(140 + 90 * np.sin(2 * np.pi * 9 * t) * np.exp(-4 * t), .5, 5, "reed"), 0.35, .3)   # boing
    end = m.put(1.25, room(voice("joker", 1.12), .4, .1), 1.2)
    m.put(end - .3, voice("joker_laugh", 1.16), 0.8, -.2)
    for i, d in enumerate((.16, .28)):   # a clown horn
        m.put(end + 1.2 + i * .24, tone(np.linspace(330, 290, int(R * d)), d, 1, "reed"), 0.28, .5)
    return m


def easter():
    m = Mix(5.0)
    for i in range(3):   # hop, hop, hop
        t = T(.28)
        m.put(.05 + i * .36, tone(260 + 500 * np.sin(np.pi * t / .28), .28, 3), .3, -.8 + i * .4)
        m.put(.31 + i * .36, tone(np.linspace(130, 70, int(R * .09)), .09, 20), .6, -.8 + i * .4)
    end = m.put(1.3, voice("bunny", 1.38), 1.15)
    for i, n in enumerate((84, 88, 91, 96)):
        m.put(end - .1 + i * .09, bell(note(n), 1.6, 3), .2, -.5 + i * .3)
    for k in range(5):   # spring birds
        at, pan = rng.uniform(.2, 3.8), rng.uniform(-.9, .9)
        for j in range(3):
            t = T(.07)
            m.put(at + j * .1, tone(3000 + 900 * np.sin(np.pi * t / .07), .07), .07, pan)
    return m


def chords(m, at, sets, vol, step=.05, bright=.35):
    for i, ns in enumerate(sets):
        for j, n in enumerate(ns):
            m.put(at + i * .75 + j * step, pluck(note(n), 2.6, bright), vol, -.5 + j * .22)


def mothers_day():
    m = Mix(5.4)
    chords(m, .05, ((60, 64, 67, 72, 76), (65, 69, 72, 77, 81)), .26)
    end = m.put(1.5, voice("mom"), 1.1)
    chords(m, end - .1, ((60, 67, 72, 76, 79, 84),), .24, .08)
    return m


def fathers_day():
    m = Mix(5.4)
    chords(m, .05, ((43, 50, 55, 59, 62), (48, 52, 55, 60, 64)), .3, .025, .5)
    end = m.put(1.5, voice("dad", .95), 1.1)
    chords(m, end - .1, ((43, 50, 55, 59, 62, 67),), .3, .04, .5)
    return m


def halloween():
    m = Mix(16.5)
    t = T(16.5)
    wind = filt(rng.standard_normal(len(t)), "band", [180, 700]) * (.5 + .5 * np.sin(2 * np.pi * .17 * t + 1)) + filt(rng.standard_normal(len(t)), "low", 120) * .6
    m.put(0, fade(wind, .6, 1.5), .16)
    wolf = rec("wolf")
    m.put(.1, np.stack([fade(wolf[:, 0], .05, .5)] * 2, 1), .5)
    at = .1 + min(2.2, len(wolf) / R)
    g = voice("ghost", 1.12)
    tt = np.arange(len(g)) / R
    wob = np.interp(np.arange(len(g)) + 90 * np.sin(2 * np.pi * 5.5 * tt), np.arange(len(g)), g)   # a wavering voice
    end = m.put(at, room(wob, 1.8, .7), .8, -.7) - 1.6
    for n in (45, 48, 51, 54):   # an old organ, for the vampire
        m.put(end, filt(tone(note(n), 1.3, .6, "reed"), "low", 1800), .07)
    end = m.put(end + .5, room(voice("vampire", .84), 1.0, .3), 1.0, .1) - 1.0
    end = m.put(end + .1, room(filt(voice("witch", 1.22), "high", 250), .6, .2), .95, .8) - .6
    b = T(.5)
    for i in range(6):   # bats
        m.put(end - .8 + i * .16, filt(rng.standard_normal(2200), "band", [500, 3000]) * np.hanning(2200), .22, -.9 + i * .3)
    x = voice("monster", .68)
    end = m.put(end + .15, room(np.tanh(x * 1.6 + .15 * x * np.sin(2 * np.pi * 34 * np.arange(len(x)) / R)), .8, .3), .85, -.3) - .8
    for name, p, pan in (("ghost", 1.12, -.8), ("vampire", .84, .3), ("witch", 1.22, .8), ("monster", .72, -.2)):
        x = voice(name, p)   # all together: only the last words
        if name != "monster":
            x = x[last_words(x):]
        m.put(end + .1, room(x, .9, .3), .55, pan)
    return m


def last_words(x):
    """Where the second sentence starts: after the longest quiet place."""
    k = 480
    q = np.sqrt((x[:len(x) // k * k].reshape(-1, k) ** 2).mean(1)) < .02
    best = run = end = 0
    for i, v in enumerate(q[:int(len(q) * .8)]):
        run = run + 1 if v else 0
        if run > best:
            best, end = run, i
    return max(0, end * k - 500)


def gobbly(x):
    """Talks the way a turkey gobbles: a fast warble in loudness and pitch."""
    n = np.arange(len(x))
    w = np.sin(2 * np.pi * 12 * n / R)
    x = np.interp(n + 26 * w, n, x)
    return x * (.8 + .2 * np.sign(w) * np.abs(w) ** .5)


def thanksgiving():
    m = Mix(9.5)
    g = rec("turkey")[:int(1.6 * R)]
    g = np.stack([fade(g[:, 0], .01, .1), fade(g[:, 1], .01, .1)], 1)
    m.put(.05, g, .7)
    at = min(1.5, len(g) / R) + .1
    end = m.put(at, gobbly(voice("turkey_1", 1.35)), 1.0, -.4)
    m.put(end - .05, g[:, 0], .45, .7)
    end = m.put(end + .5, gobbly(voice("turkey_3", 1.5)), .95, .5)
    m.put(end - .1, g[:, 0], .6, -.6)
    x = gobbly(voice("turkey_2", 1.25))
    end = m.put(end + .35, x, .85, -.1)
    m.put(end - .2, g[:, 0], .5, .3)
    return m


def christmas():
    m = Mix(7.4)

    def jingles(a, b, vol):
        at = a
        i = 0
        while at < b:
            x = sum(bell(f * rng.uniform(.98, 1.02), .22, 16) for f in (3100, 4300, 5600)) + filt(rng.standard_normal(int(R * .22)), "high", 6000) * np.exp(-T(.22) * 30) * .4
            m.put(at, x, vol * (1 if i % 2 == 0 else .6), .3 * (-1) ** i)
            at += .19
            i += 1
    jingles(.05, 1.3, .17)
    end = m.put(1.3, room(voice("santa", .8), .7, .15), 1.15)
    jingles(1.3, end - .4, .05)
    jingles(end - .3, end + 1.1, .17)
    for i, n in enumerate((76, 76, 76, 79, 72, 74, 76)):   # Jingle Bells, 1857
        m.put(end + (0, .19, .38, .76, .95, 1.23, 1.33)[i] * 1.0 - .1, bell(note(n + 12), 1.2, 4), .2)
    return m


ALL = {f.__name__: f for f in (year, new_years_day, valentines, st_patricks, april_fools, easter, mothers_day, fathers_day, independence_day, halloween, thanksgiving, christmas)}
YEARS = ["year_%d" % y for y in range(2026, 2051)]
for name in sys.argv[3:] or list(ALL) + YEARS:
    if name in YEARS:   # only a voice: the fireworks are in party_year.wav
        m = Mix(6)
        end = m.put(0, room(voice(name, 1.04), .5, .12), 1)
        ALL[name] = lambda m=m: m
    b = ALL[name]().b
    k = np.flatnonzero(np.abs(b).max(1) > .004)
    b = b[:min(len(b), k[-1] + 2400)]
    b = np.tanh(b / np.quantile(np.abs(b), .999) * 1.0) * .9
    b[-9600:] *= np.linspace(1, 0, 9600)[:, None]
    sf.write(os.path.join(OUT, "party_" + name + ".wav"), b, R, subtype="PCM_24")
    print(name, round(len(b) / R, 2), "s, loudness", round(20 * np.log10(np.sqrt((b ** 2).mean())), 1))
