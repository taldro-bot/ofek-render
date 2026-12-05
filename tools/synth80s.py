"""4.12 Tal: original 80s synth-pop / synth-rock background music (no samples, no licences, original melodies).
Drum machine with gated-reverb snare, octave synth bass, detuned saw pads, bright lead + arpeggio.
Writes assets/music/synth80s{1,2,3}.mp3 (30 s).
  python3 tools/synth80s.py"""
import numpy as np, os, random, subprocess, wave

SR = 44100
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'music')


def midi(n): return 440.0 * 2 ** ((n - 69) / 12)


def lp(x, a):   # one-pole low-pass
    y = np.empty_like(x); s = 0.0
    for i in range(len(x)):
        s += a * (x[i] - s); y[i] = s
    return y


def saw(f, n, ph=0.0):
    t = np.arange(n) / SR
    return 2 * ((t * f + ph) % 1) - 1


def adsr(n, a=0.01, d=0.1, s=0.7, r=0.1):
    e = np.ones(n) * s; A = int(a * SR); D = int(d * SR); R = int(r * SR)
    A = min(A, n); e[:A] = np.linspace(0, 1, A)
    D2 = min(D, max(0, n - A)); e[A:A + D2] = np.linspace(1, s, D2)
    if R and n > R: e[-R:] *= np.linspace(1, 0, R)
    return e


def kick(rnd):
    n = int(.3 * SR); t = np.arange(n) / SR
    f = 50 + 110 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 10) * 1.0


def snare(rnd):   # 80s gated reverb snare
    n = int(.32 * SR); t = np.arange(n) / SR
    body = np.sin(2 * np.pi * 190 * t) * np.exp(-t * 25) * .5
    noise = (rnd.random(n) * 2 - 1)
    gate = np.where(t < .22, 1.0, np.exp(-(t - .22) * 80))
    return body + noise * .55 * gate * np.exp(-t * 4)


def hat(rnd, op=False):
    n = int((.18 if op else .05) * SR); t = np.arange(n) / SR
    x = rnd.random(n) * 2 - 1; x = x - lp(x, .5)
    return x * np.exp(-t * (14 if op else 70)) * .22


def place(buf, s, at):
    a = int(at * SR)
    if a >= len(buf): return
    e = min(len(buf), a + len(s)); buf[a:e] += s[:e - a]


def song(name, key, bpm, prog, seed, secs=30, calm=False):
    rnd = np.random.default_rng(seed); pr = random.Random(seed)
    n = int(secs * SR); L = np.zeros(n + SR); R = np.zeros(n + SR)
    beat = 60 / bpm; bar = beat * 4
    # chords as semitone offsets (minor/major triads) relative to key root (MIDI)
    nb = int(secs / bar) + 1
    # scale for melody: natural minor or major depending on first chord
    minor = prog[0][1] == 'm'
    scale = [0, 2, 3, 5, 7, 8, 10] if minor else [0, 2, 4, 5, 7, 9, 11]
    motif = [pr.choice([0, 2, 4, 4, 5, 7]) for _ in range(8)]
    rhythm = pr.choice([[1, .5, .5, 1, 1], [.5, .5, 1, .5, .5, 1], [1.5, .5, 1, 1]])
    for b in range(nb):
        t0 = b * bar
        if t0 > secs - .5: break
        root, q = prog[b % len(prog)]
        third = 3 if q == 'm' else 4
        chord = [key + root, key + root + third, key + root + 7]
        intro = b < 2
        # drums
        for k in (range(4) if not calm else []):
            if not (intro and b == 0):
                place(L, kick(rnd) * .9, t0 + k * beat) if k in (0, 2) or (k == 3 and b % 4 == 3) else None
            if k in (1, 3) and not intro: s = snare(rnd) * .45; place(L, s, t0 + k * beat); place(R, s, t0 + k * beat)
            for h in range(2):
                place(R, hat(rnd, op=(h == 1 and k == 3)), t0 + k * beat + h * beat / 2)
        # octave bass (8ths)
        bf = midi(chord[0] - 24)
        for e in range(8):
            f = bf * (2 if e % 2 else 1); d = int(beat / 2 * SR)
            x = lp(saw(f, d), .12) * adsr(d, .003, .08, .6, .03) * .38
            place(L, x, t0 + e * beat / 2); place(R, x, t0 + e * beat / 2)
        # detuned saw pad
        d = int(bar * SR)
        pad = sum(saw(midi(c) * (1 + det), d, rnd.random()) for c in chord for det in (-.004, .0, .005))
        pad = lp(pad, .05) * adsr(d, .25, .3, .8, .25) * .07
        place(L, pad, t0); place(R, np.roll(pad, int(.011 * SR)), t0)
        # 16th arpeggio (from bar 2)
        if b >= 1 and not calm:
            for e in range(16):
                c = chord[[0, 1, 2, 1][e % 4]] + 12 * (1 + (e // 8) % 2)
                d = int(beat / 4 * SR)
                x = (np.sign(np.sin(2 * np.pi * midi(c) * np.arange(d) / SR)) * .5) * adsr(d, .002, .05, .3, .02) * .05
                x = lp(x, .3)
                place(R if e % 2 else L, x, t0 + e * beat / 4)
        # lead melody (from bar 4), call/answer on the motif, resolves to chord tones
        if b >= 4 and b % 8 != 7:
            tt = t0; i = 0
            for dur in rhythm:
                deg = motif[(i + b) % len(motif)] if b % 2 == 0 else motif[i % len(motif)] + (1 if i % 3 == 0 else 0)
                note = key + 12 + scale[deg % 7] + 12 * (deg // 7)
                if i == len(rhythm) - 1: note = chord[1] + 12   # land on the third
                dd = int(dur * beat * SR); tvec = np.arange(dd) / SR
                vib = 1 + .004 * np.sin(2 * np.pi * 5.5 * tvec) * np.minimum(1, tvec * 3)
                ph = np.cumsum(midi(note) * vib) / SR
                x = ((2 * (ph % 1) - 1) * .6 + np.sign(np.sin(2 * np.pi * ph * 1.003)) * .4)
                x = lp(x, .18) * adsr(dd, .01, .15, .7, .08) * .16
                place(L, x, tt); place(R, x, tt + .018); place(L, x * .35, tt + beat * .75); place(R, x * .3, tt + beat * .75 + .02)   # echo
                tt += dur * beat; i += 1
    mix = np.stack([L[:n], R[:n]], 1)
    fade = int(1.5 * SR); mix[-fade:] *= np.linspace(1, 0, fade)[:, None]; mix[:int(.05 * SR)] *= np.linspace(0, 1, int(.05 * SR))[:, None]
    mix = np.tanh(mix / (np.max(np.abs(mix)) + 1e-9) * 1.3) * .9
    p = os.path.join(OUT, name + '.wav')
    with wave.open(p, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
    mp3 = p[:-4] + '.mp3'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-b:a', '192k', mp3], check=True); os.remove(p)
    return mp3


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    print(song('synth80s1', 57, 118, [(0, 'm'), (-4, ''), (3, ''), (-2, '')], 11))   # A minor, i-VI-III-VII, driving
    print(song('synth80s2', 52, 124, [(0, ''), (7, ''), (9, 'm'), (5, '')], 22))     # E major, anthem
    print(song('synth80s3', 50, 112, [(0, 'm'), (5, 'm'), (-2, ''), (-4, '')], 33))  # D minor, moody synth-rock
    # 4.12: upbeat1.wav (default music of render.py / ffmix.py) had no known source -> replaced by our own track
    up = song('upbeat1', 55, 126, [(0, ''), (5, ''), (9, 'm'), (7, '')], 44, secs=16)   # G major, bright
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', up, os.path.join(OUT, 'upbeat1.wav')], check=True); os.remove(up)
    # 6.12 Tal: "בוא נגוון" – more original 80s tracks in the same style (different keys, tempos, progressions)
    for name, key, bpm, prog, seed in [('synth80s4', 53, 120, [(0, 'm'), (-4, ''), (-2, ''), (3, '')], 41),     # F minor, night drive
                                       ('synth80s5', 59, 128, [(0, ''), (-3, 'm'), (5, ''), (7, '')], 52),     # B major, bright anthem
                                       ('synth80s6', 56, 110, [(0, 'm'), (3, ''), (-2, ''), (5, 'm')], 63),    # G# minor, moody
                                       ('synth80s7', 51, 132, [(0, ''), (7, ''), (5, ''), (7, '')], 74),       # Eb major, fast and happy
                                       ('synth80s8', 54, 116, [(0, 'm'), (-4, ''), (3, ''), (-2, '')], 85)]:   # F# minor, cinematic
        print(song(name, key, bpm, prog, seed))
    # 5.12: calm pads + soft lead, no drums (safety message "למנופאי לא מצלצלים")
    print(song('calm80s1', 53, 84, [(0, ''), (9, 'm'), (5, ''), (7, '')], 55, calm=True))
