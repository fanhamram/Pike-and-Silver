"""Makes the sounds of hits, kills and coins: python sounds.py ../sounds [names...]   (needs numpy)
Everything is built up from scratch, in layers: the crack of contact, the body that takes it, and what the weapon is made of.
Coins ring the way real ones do. A struck disc sounds at 1, 1.72, 2.33 and 3.9 times its lowest note (arXiv 2610.29194), and silver rings for up to half a second.
"""
import pathlib, sys, wave
import numpy as np

RATE = 44100
rng = np.random.default_rng(1622)


def t_of(s):
    return np.arange(int(s * RATE)) / RATE


def put(out, x, at=0.0, gain=1.0):
    i = int(at * RATE)
    n = min(len(x), len(out) - i)
    x = x[:n].copy()
    end = min(n, int(0.012 * RATE))
    x[-end:] *= np.linspace(1, 0, end)                                     # no click where a layer stops
    out[i:i + n] += x * gain
    return out


def band(x, lo, hi):
    """Keeps what lies between two pitches, with soft edges."""
    f = np.fft.rfftfreq(len(x), 1 / RATE)
    g = 1 / (1 + (lo / np.maximum(f, 1)) ** 6) / (1 + (f / hi) ** 6)
    return np.fft.irfft(np.fft.rfft(x) * g, len(x))


def burst(s, lo, hi, fade, rise=0.0006):
    t = t_of(s)
    x = band(rng.normal(size=len(t)), lo, hi)
    x *= np.exp(-t / fade) * np.minimum(1, t / rise)
    return x / np.abs(x).max()


def thump(s, f0, f1, drop, fade):
    """A body that is struck: a low note that falls quickly."""
    t = t_of(s)
    f = f1 + (f0 - f1) * np.exp(-t / drop)
    return np.sin(2 * np.pi * np.cumsum(f) / RATE) * np.exp(-t / fade) * np.minimum(1, t / 0.0012)


def ring(s, notes):
    """Notes that ring on: pitch, loudness, how long each lasts."""
    t = t_of(s)
    x = np.zeros(len(t))
    for f, a, fade in notes:
        if f < RATE * 0.45:
            x += a * np.sin(2 * np.pi * f * t + rng.uniform(0, 6.28)) * np.exp(-t / fade)
    return x * np.minimum(1, t / 0.0004)


def coin(f, fade=0.16, hard=1.0):
    """One coin touching another. Each tone is a close pair, which is what makes it shimmer."""
    notes = []
    for k, a, d in [(1, 1.0, 1.0), (1.72, 0.30, 0.6), (2.33, 0.55 * hard, 0.55), (3.9, 0.22 * hard, 0.3)]:
        notes += [(f * k, a * 0.6, fade * d), (f * k * 1.006, a * 0.4, fade * d)]
    x = ring(fade * 5, notes)
    return put(x, burst(0.012, 5000, 15000, 0.0016), 0, 0.5 * hard)


def blade(k):
    x = np.zeros(int(0.34 * RATE))
    put(x, burst(0.05, 2500, 11000, 0.006), 0, 0.75)                       # the edge bites
    put(x, burst(0.16, 500, 2600, 0.030), 0.004, 1.0)                      # cloth and leather tear
    put(x, thump(0.22, 210 * k, 72 * k, 0.020, 0.055), 0.001, 1.0)
    f = 1870 * k
    return put(x, ring(0.3, [(f, 0.10, 0.07), (f * 2.76, 0.08, 0.05), (f * 5.4, 0.05, 0.03)]), 0.002, 1.0)


def shot(k):
    x = np.zeros(int(0.3 * RATE))
    put(x, burst(0.03, 1800, 9000, 0.0035), 0, 1.0)                        # the smack of the ball
    put(x, burst(0.12, 300, 2000, 0.022), 0.002, 1.1)
    return put(x, thump(0.24, 260 * k, 62 * k, 0.014, 0.060), 0, 0.9)


def soft(k):
    """A spore bursting: wet and round, with no edge to it."""
    x = np.zeros(int(0.34 * RATE))
    put(x, burst(0.2, 300, 1700, 0.035, 0.003), 0, 0.7)
    put(x, thump(0.2, 420 * k, 130 * k, 0.03, 0.045), 0, 0.9)
    for i in range(4):
        put(x, thump(0.05, rng.uniform(500, 900) * k, 1300 * k, 0.02, 0.011), 0.02 + i * 0.024, 0.28)
    return x


def sear(k):
    """Fire striking: a soft blow, then a hiss."""
    x = np.zeros(int(0.45 * RATE))
    put(x, thump(0.25, 170 * k, 58 * k, 0.03, 0.06), 0, 1.0)
    put(x, burst(0.12, 400, 3000, 0.025, 0.002), 0, 0.8)
    put(x, burst(0.4, 3500, 12000, 0.09, 0.010), 0.01, 0.30)
    for i in range(7):
        put(x, burst(0.01, 2000, 9000, 0.0015), rng.uniform(0.03, 0.25), rng.uniform(0.1, 0.35))
    return x


def stone(k):
    x = np.zeros(int(0.4 * RATE))
    put(x, burst(0.03, 1500, 7000, 0.004), 0, 1.0)
    put(x, thump(0.2, 150 * k, 88 * k, 0.02, 0.05), 0, 0.9)
    put(x, ring(0.2, [(640 * k, 0.3, 0.03), (1130 * k, 0.22, 0.022), (1790 * k, 0.15, 0.016)]))
    for i in range(6):
        put(x, burst(0.02, 1800, 7000, 0.003), 0.05 + rng.uniform(0, 0.24), rng.uniform(0.05, 0.2))   # chips fall
    return x


def heavy(_):
    """Goes under an ability or a critical blow."""
    x = np.zeros(int(0.6 * RATE))
    put(x, thump(0.55, 150, 44, 0.035, 0.13), 0, 1.2)
    put(x, burst(0.2, 120, 900, 0.045, 0.001), 0, 0.7)
    return put(x, burst(0.04, 2000, 8000, 0.006), 0, 0.5)


def taken(k):
    """You are hit: duller and closer, so that it is never mistaken for a hit of your own."""
    x = np.zeros(int(0.3 * RATE))
    put(x, thump(0.28, 130 * k, 55 * k, 0.03, 0.075), 0, 1.2)
    return put(x, burst(0.14, 150, 900, 0.028, 0.001), 0, 0.9)


def slain(k):
    """A troop goes down: a crunch, and the body lands."""
    x = np.zeros(int(0.5 * RATE))
    put(x, burst(0.08, 900, 6000, 0.012), 0, 0.9)
    put(x, burst(0.06, 700, 4500, 0.010), 0.028, 0.6)
    put(x, thump(0.25, 190 * k, 60 * k, 0.025, 0.07), 0, 1.1)
    put(x, thump(0.2, 95 * k, 48 * k, 0.03, 0.05), 0.19, 0.45)
    return put(x, burst(0.12, 200, 1200, 0.025, 0.003), 0.19, 0.3)


def triumph(_):
    """A hero falls to you: a great blow, and steel and a bell over it."""
    x = np.zeros(int(1.9 * RATE))
    put(x, heavy(1), 0, 1.25)
    put(x, heavy(1), 0.11, 0.8)
    put(x, blade(0.85), 0, 0.5)
    for i, f in enumerate([392, 587.3, 784]):
        put(x, ring(1.7, [(f, 0.30, 0.5), (f * 2, 0.12, 0.35), (f * 2.76, 0.07, 0.2), (f * 5.4, 0.03, 0.1)]), 0.11 + i * 0.015, 0.6)
    return x


def coins(k):
    """A kill of your own pays: two bright coins, the second higher, a few more settling after them, and weight underneath."""
    x = np.zeros(int(1.0 * RATE))
    f = 2349
    put(x, thump(0.1, 330, 150, 0.015, 0.022), 0, 0.38)                    # the purse
    put(x, coin(f, 0.10), 0, 0.62)
    put(x, coin(f * 4 / 3, 0.19), 0.062, 1.0)                              # up a fourth
    put(x, ring(0.6, [(f * 2 / 3, 0.20, 0.11), (f / 3, 0.10, 0.08)]), 0.062, 1.0)
    for i in range(3):
        put(x, coin(f * rng.uniform(1.7, 2.6), 0.05, 0.6), 0.125 + 0.045 * i + rng.uniform(0, 0.02), 0.24 - 0.055 * i)
    return x


def clink(k):
    """Your share of someone else's kill: one small coin."""
    x = np.zeros(int(0.4 * RATE))
    return put(x, coin(2794 * k, 0.065, 0.6), 0, 1.0)


def hoard(_):
    """A bounty: coins pouring out, and a chord to close it."""
    x = np.zeros(int(2.0 * RATE))
    at = 0.0
    for i in range(20):
        put(x, coin(2093 * rng.choice([1, 9 / 8, 5 / 4, 3 / 2, 5 / 3, 2]), rng.uniform(0.05, 0.11), 0.8), at, 0.40 + 0.25 * np.sin(i / 19 * np.pi))
        at += 0.022 + 0.0022 * i
    for i, f in enumerate([1174.7, 1568, 2349]):
        put(x, coin(f * 1.0, 0.30, 0.5), 0.10 + i * 0.07, 0.55)
    return put(x, thump(0.2, 240, 110, 0.02, 0.05), 0, 0.5)


def brass(f, s, rise=0.035, fade=0.16, hard=1.0):
    """One note of a trumpet without valves. The harder it is blown the more of its upper notes sound, and they come in a moment after the first."""
    t = t_of(s)
    f0 = f * (1 - 0.028 * np.exp(-t / 0.022)) * (1 + 0.0035 * np.sin(2 * np.pi * 5.4 * t) * np.minimum(1, t / 0.3))   # the lips slide up to it, and then it trembles a little
    ph = 2 * np.pi * np.cumsum(f0) / RATE
    loud = np.minimum(1, t / rise) * np.minimum(1, (s - t) / fade)
    x = np.zeros(len(t))
    for k in range(1, 15):
        if f * k < RATE * 0.42:
            x += np.sin(k * ph + 0.7 * k) * np.exp(-((k - 2.2) / (2.2 + 3.4 * hard * loud)) ** 2) * loud
    return x / np.abs(x).max()


def drum(k=1.0):
    """A big field drum with its snares."""
    x = np.zeros(int(0.5 * RATE))
    put(x, thump(0.45, 190 * k, 82 * k, 0.03, 0.10), 0, 1.0)
    return put(x, burst(0.16, 900, 6500, 0.035, 0.001), 0.001, 0.32)


def far(x, wet=0.22):
    """As if it came across a field: a few late, dull echoes."""
    out = np.concatenate([x, np.zeros(int(0.5 * RATE))])
    dull = band(x, 150, 2600)
    for at, a in [(0.071, 0.9), (0.113, 0.7), (0.167, 0.55), (0.239, 0.42), (0.331, 0.3)]:
        put(out, dull, at, a * wet)
    return out


def streak(k):
    """A killstreak on your side: a roll on the drums, and trumpets that climb to the top of their natural scale."""
    x = np.zeros(int(2.1 * RATE))
    for i, at in enumerate([0, 0.085, 0.17, 0.255]):
        put(x, drum(1.0 + 0.05 * i), at, 0.45 + 0.10 * i)
    put(x, drum(0.8), 0.34, 1.1)
    for at, f, s, a in [(0.0, 392, 0.13, 0.55), (0.13, 392, 0.12, 0.55), (0.25, 523.25, 0.16, 0.7), (0.40, 783.99, 1.15, 0.85)]:
        put(x, brass(f, s, 0.014 if s < 0.3 else 0.03, 0.03 if s < 0.3 else 0.7, 1.0), at, a * 0.55)
    for f, a in [(523.25, 0.55), (659.25, 0.5), (1046.5, 0.22)]:
        put(x, brass(f, 1.1, 0.04, 0.75, 0.8), 0.405, a * 0.5)
    put(x, drum(0.8), 0.95, 0.4)
    return far(x)


def dread(k):
    """An enemy's killstreak: the same call from the other side of the field, low and sour, with slow drums."""
    x = np.zeros(int(2.3 * RATE))
    for at, a in [(0, 0.9), (0.42, 1.2), (1.06, 0.5)]:
        put(x, drum(0.62), at, a)
    for at, f, s, a in [(0.0, 130.8, 0.38, 0.8), (0.42, 155.6, 1.5, 0.9), (0.42, 103.8, 1.5, 0.8), (0.44, 220.0, 1.4, 0.28)]:
        put(x, brass(f, s, 0.05, 0.10 if s < 0.5 else 1.0, 1.15), at, a * 0.55)
    return far(x, 0.3)


# how loud each is at its peak, and how many different ones there are
MAKE = {
    "blade": (blade, 0.80, 3), "shot": (shot, 0.85, 3), "soft": (soft, 0.70, 3), "sear": (sear, 0.75, 3), "stone": (stone, 0.75, 3),
    "heavy": (heavy, 0.90, 1), "taken": (taken, 0.85, 2), "slain": (slain, 0.80, 3), "triumph": (triumph, 0.90, 1),
    "coins": (coins, 0.70, 3), "clink": (clink, 0.40, 3), "hoard": (hoard, 0.75, 1),
    "streak": (streak, 0.72, 1), "dread": (dread, 0.78, 1),
}

if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1])
    for name in sys.argv[2:] or MAKE:
        make, peak, many = MAKE[name]
        for i in range(many):
            rng = np.random.default_rng([1622, sum(map(ord, name)), i])
            x = make([1.0, 1.07, 0.94][i])
            x = np.tanh(x / np.abs(x).max() * 1.3)     # presses the peak down a little, which makes it sound fuller
            x *= peak / np.abs(x).max()
            end = min(len(x), int(0.02 * RATE))
            x[-end:] *= np.linspace(1, 0, end)
            with wave.open(str(out / ("%s_%d.wav" % (name, i))), "wb") as w:
                w.setparams((1, 2, RATE, 0, "NONE", ""))
                w.writeframes((x * 32767).astype("<i2").tobytes())
        print(name, many)
