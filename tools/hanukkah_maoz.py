"""4.12 Tal: "תפגיז" Hanukkah TikToks for Jews in Israel – he/en/fr/ru, Maoz Tzur music (assets/music/maoz1-3.mp3).
Night N clip (media/hanukkah/hanukkah-nN.mp4, muted) + 3 Jerusalem stills with slow zoom + greeting card + brand bar.
  python3 tools/hanukkah_maoz.py 2 8   -> media/hanukkah/maoz/hanukkah-maoz-N-<lang>.mp4"""
import os, sys, subprocess
from PIL import Image, ImageDraw, ImageFont
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
F = os.path.join(R, 'assets', 'fonts', 'Heebo.ttf'); OUT = os.path.join(R, 'media', 'hanukkah', 'maoz'); TMP = '/tmp/hmaoz'
os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True)
W, H = 1080, 1920
ORD_HE = ['', 'ראשון', 'שני', 'שלישי', 'רביעי', 'חמישי', 'שישי', 'שביעי', 'שמיני']
TXT = {
    'he': (lambda n: 'חנוכה שמח!', lambda n: 'נר %s של חנוכה' % ORD_HE[n], 'אור קטן מגרש הרבה חושך'),
    'en': (lambda n: 'Happy Hanukkah!', lambda n: 'Night %d' % n, 'A little light pushes away a lot of darkness'),
    'fr': (lambda n: 'Joyeux Hanoukka !', lambda n: '%s bougie' % ('1re' if n == 1 else '%de' % n), 'Un peu de lumière chasse beaucoup d\'obscurité'),
    'ru': (lambda n: 'Счастливой Хануки!', lambda n: 'Свеча %d' % n, 'Немного света прогоняет много тьмы'),
}
BRAND = 'אופק את טל מנופים · 050-9081114 · tal83.com'


def run(c): subprocess.run(c, check=True)


def card(lang, n, path):
    a, b, c = TXT[lang]
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([60, 230, W - 60, 700], 40, fill=(10, 20, 60, 190), outline=(255, 205, 90, 255), width=5)
    for txt, sz, y, col in [(a(n), 104, 330, (255, 214, 110)), (b(n), 76, 470, (255, 255, 255)), (c, 40, 600, (230, 230, 240))]:
        fnt = ImageFont.truetype(F, sz)
        while d.textlength(txt, font=fnt) > W - 180 and sz > 28: sz -= 4; fnt = ImageFont.truetype(F, sz)
        d.text((W // 2, y), txt, font=fnt, fill=col, anchor='mm', stroke_width=2, stroke_fill=(0, 0, 0))
    d.rectangle([0, H - 150, W, H], fill=(14, 14, 16, 255)); d.rectangle([0, H - 156, W, H - 150], fill=(255, 194, 14, 255))
    fb = ImageFont.truetype(F, 42); d.text((W // 2, H - 75), BRAND, font=fb, fill=(255, 255, 255), anchor='mm')
    im.save(path)


def build(n, lang, k):
    src = os.path.join(R, 'media', 'hanukkah', 'hanukkah-n%d.mp4' % n)
    stills = [os.path.join(R, 'media', 'hanukkah', 'real', 'jerusalem-%d.jpg' % i) for i in (1, 2, 3)]
    ov = os.path.join(TMP, 'card-%s-%d.png' % (lang, n)); card(lang, n, ov)
    mus = os.path.join(R, 'assets', 'music', 'maoz%d.mp3' % (1 + k % 3))
    dst = os.path.join(OUT, 'hanukkah-maoz-%d-%s.mp4' % (n, lang))
    ins = ['-i', src] + sum((['-loop', '1', '-framerate', '30', '-t', '4', '-i', s] for s in stills), []) + ['-i', ov, '-i', mus]
    fc = '[0:v]scale=%d:%d,setsar=1,fps=30,trim=0:12,setpts=PTS-STARTPTS[a];' % (W, H)
    for i in range(3):
        fc += ('[%d:v]scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d,zoompan=z=\'1+0.0015*on\':x=\'iw/2-(iw/zoom/2)\':y=\'ih/2-(ih/zoom/2)\':d=1:s=%dx%d:fps=30,setsar=1[s%d];'
               % (i + 1, W, H, W, H, W, H, i))
    fc += '[a][s0][s1][s2]concat=n=4:v=1:a=0[v0];[v0][4:v]overlay=0:0:enable=\'gte(t,11.5)\'[v]'
    run(['ffmpeg', '-nostdin', '-v', 'error', '-y'] + ins + ['-filter_complex', fc, '-map', '[v]', '-map', '5:a', '-t', '24',
         '-af', 'afade=t=out:st=22.5:d=1.5', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '24', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', dst])
    return dst


if __name__ == '__main__':
    a, b = int(sys.argv[1]), int(sys.argv[2]); k = 0
    for n in range(a, b + 1):
        for lang in ('he', 'en', 'fr', 'ru'):
            print(build(n, lang, k)); k += 1
