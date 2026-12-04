"""4.12 Tal: free, original Arabic / Mediterranean ethnic background music for Arabic videos.
Fully synthesized (no samples, no licences): oud-like plucked strings (Karplus-Strong) in maqam Hijaz / Nahawand / Bayati-ish,
darbuka in the maqsum rhythm, riq jingles and a soft drone. Writes assets/music/arabic1..3.mp3 (~32 s loops).
  python3 tools/arabic_music.py"""
import numpy as np, wave, os, random

SR = 44100
OUT = os.path.join(os.path.dirname(__file__), '..', 'assets', 'music')

# scales as semitone steps from the tonic (12-TET approximations, no quarter tones so it stays clean on phones)
MAQAM = {
    'hijaz':    [0, 1, 4, 5, 7, 8, 10, 12],
    'nahawand': [0, 2, 3, 5, 7, 8, 11, 12],
    'kurd':     [0, 1, 3, 5, 7, 8, 10, 12],
}


def pluck(freq, dur, bright=0.5, rnd=None):
    n = int(dur * SR); p = max(2, int(SR / freq))
    buf = (rnd.random(p) * 2 - 1) if rnd is not None else (np.random.rand(p) * 2 - 1)
    out = np.zeros(n); b = buf.copy(); k = 0
    decay = 0.996 - (1 - bright) * 0.004
    for i in range(n):
        out[i] = b[k]
        nk = (k + 1) % p
        b[k] = decay * 0.5 * (b[k] + b[nk])
        k = nk
    env = np.minimum(1, np.arange(n) / (0.004 * SR))
    return out * env


def drum(kind, rnd):
    if kind == 'D':   # doum: low body
        n = int(0.35 * SR); t = np.arange(n) / SR
        f = 95 * np.exp(-t * 6) + 55
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) * 0.9
    if kind == 'T':   # tek: bright rim
        n = int(0.09 * SR); t = np.arange(n) / SR
        return (rnd.random(n) * 2 - 1) * np.exp(-t * 60) * 0.45 + np.sin(2 * np.pi * 2200 * t) * np.exp(-t * 80) * 0.2
    n = int(0.12 * SR); t = np.arange(n) / SR   # riq jingle
    return (rnd.random(n) * 2 - 1) * np.exp(-t * 35) * 0.12 * np.sin(2 * np.pi * 6000 * t) ** 2


def track(name, maqam, tonic, bpm, seed, secs=32):
    rnd = np.random.default_rng(seed); prng = random.Random(seed)
    n = int(secs * SR); mix = np.zeros(n + SR)
    beat = 60 / bpm; scale = MAQAM[maqam]
    # drone (tonic + fifth), very soft
    t = np.arange(n) / SR
    mix[:n] += (np.sin(2 * np.pi * tonic / 2 * t) * 0.05 + np.sin(2 * np.pi * tonic * 0.75 * t) * 0.03) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.1 * t))
    # maqsum: D T - T D - T -  (8 eighths per bar)
    pat = ['D', 'T', '', 'T', 'D', '', 'T', '']
    e = beat / 2; i = 0; tt = 0.0
    while tt < secs - 0.4:
        k = pat[i % 8]
        if k:
            s = drum(k, rnd); a = int(tt * SR); mix[a:a + len(s)] += s[:len(mix) - a]
        if i % 2 == 1:
            s = drum('R', rnd); a = int(tt * SR); mix[a:a + len(s)] += s[:len(mix) - a]
        tt += e; i += 1
    # oud melody: phrases that walk the scale and resolve to the tonic every 4 bars
    tt = beat * 2; deg = 0
    while tt < secs - 2:
        bar_pos = (tt / (beat * 4)) % 4
        if bar_pos > 3.4:   # cadence: back to the tonic, long note
            deg = 0; d = beat * 1.5
        else:
            deg = max(0, min(7, deg + prng.choice([-2, -1, -1, 1, 1, 2, 0])))
            d = prng.choice([e, e, beat, beat, e / 2])
        f = tonic * 2 ** (scale[deg] / 12)
        s = pluck(f, min(1.6, d * 3), bright=0.6, rnd=rnd) * 0.32
        if d <= e / 2 + 1e-6:
            s *= 0.7
        a = int(tt * SR); mix[a:a + len(s)] += s[:len(mix) - a]
        if prng.random() < 0.25:   # grace-note trill like an oud player
            g = pluck(tonic * 2 ** (scale[min(7, deg + 1)] / 12), 0.12, rnd=rnd) * 0.15; a2 = a + int(0.05 * SR); mix[a2:a2 + len(g)] += g[:len(mix) - a2]
        tt += d
    mix = mix[:n]
    fade = int(1.0 * SR); mix[:fade] *= np.linspace(0, 1, fade); mix[-fade:] *= np.linspace(1, 0, fade)
    mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.85
    # simple stereo width: slight delay on the right channel
    right = np.concatenate([np.zeros(int(0.012 * SR)), mix])[:n]
    st = (np.stack([mix, right], 1) * 32767).astype(np.int16)
    p = os.path.join(OUT, name)
    with wave.open(p, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
    os.system('ffmpeg -v error -y -i "%s" -b:a 160k "%s" && rm "%s"' % (p, p[:-4] + '.mp3', p)); return p[:-4] + '.mp3'


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    print(track('arabic1.wav', 'hijaz', 293.66, 96, 1))      # D hijaz, mid tempo
    print(track('arabic2.wav', 'nahawand', 261.63, 84, 2))   # C nahawand, calm
    print(track('arabic3.wav', 'kurd', 220.0, 104, 3))       # A kurd, lively
