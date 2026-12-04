"""4.12 Tal approved: Maoz Tzur (traditional Hanukkah melody, public domain) – 3 instrumental arrangements, ~32 s.
  python3 tools/maoz.py  -> assets/music/maoz1.mp3 (bells) maoz2.mp3 (harp/pluck) maoz3.mp3 (music box, faster)"""
import numpy as np, wave, os
SR = 44100
OUT = os.path.join(os.path.dirname(__file__), '..', 'assets', 'music')
D4 = 293.66
MEL = [(-5, 1), (0, 1), (-1, 1), (0, 1), (2, 1), (4, 2), (4, 1), (5, 1), (4, 1), (2, 1), (0, 1), (2, 1), (4, 3),
       (-5, 1), (0, 1), (-1, 1), (0, 1), (2, 1), (4, 2), (4, 1), (5, 1), (4, 1), (2, 1), (0, 1), (-1, 1), (0, 3)]


def f(semi): return D4 * 2 ** (semi / 12)


def bell(fq, tt): return (np.sin(2 * np.pi * fq * tt) + .4 * np.sin(2 * np.pi * fq * 2.76 * tt) + .15 * np.sin(2 * np.pi * fq * 5.4 * tt)) * np.exp(-tt * 2.6)


def pluck(fq, tt): return (np.sin(2 * np.pi * fq * tt) + .5 * np.sin(4 * np.pi * fq * tt) + .25 * np.sin(6 * np.pi * fq * tt)) * np.exp(-tt * 4.5)


def box(fq, tt): return (np.sin(2 * np.pi * fq * 2 * tt) + .3 * np.sin(2 * np.pi * fq * 4.2 * tt)) * np.exp(-tt * 6)


def make(name, voice, bpm, octave, pad):
    beat = 60 / bpm; tot = sum(d for _, d in MEL) * beat * 2 + 2
    n = int(SR * tot); out = np.zeros(n); t = 0; tt = np.arange(int(SR * 1.8)) / SR
    for rep in range(2):
        for s, d in MEL:
            seg = voice(f(s + octave), tt); i = int(t * SR); seg = seg[:max(0, n - i)]; out[i:i + len(seg)] += seg * .6
            if voice is pluck and d >= 2: out[i:i + len(seg)] += pluck(f(s + octave - 12), tt)[:len(seg)] * .25
            t += d * beat
    ta = np.arange(n) / SR
    out += pad * (np.sin(2 * np.pi * f(0) / 2 * ta) + np.sin(2 * np.pi * f(7) / 2 * ta)) * (0.85 + 0.15 * np.sin(2 * np.pi * .2 * ta))
    fade = int(1.2 * SR); out[-fade:] *= np.linspace(1, 0, fade)
    out = out / np.abs(out).max() * .85
    p = os.path.join(OUT, name + '.wav')
    with wave.open(p, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
    os.system('ffmpeg -v error -y -i "%s" -b:a 160k "%s" && rm "%s"' % (p, p[:-4] + '.mp3', p)); return p[:-4] + '.mp3'


if __name__ == '__main__':
    print(make('maoz1', bell, 100, 12, .06))
    print(make('maoz2', pluck, 88, 0, .08))
    print(make('maoz3', box, 112, 12, .04))
