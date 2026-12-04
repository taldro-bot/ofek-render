"""4.12 Tal: weekly "שבוע טוב" TikToks, posted 30 min after Shabbat ends (Buffer script shavuaFill_).
Two versions: crane available tomorrow (c) / working-at-height instructor (t), 12 languages.
Output media/shavua/sv30-{c,t}-{lang}.mp4 (30 s, 1080x1920, 3 photos, original 80s synth music tools/synth80s.py).
  python3 tools/shavua_tov.py [c|t] [lang]"""
import os, sys, subprocess, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
F = os.path.join(ROOT, 'assets', 'fonts')
OUT = os.path.join(ROOT, 'media', 'shavua')
CJK = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
PHONE, SITE = '050-9081114', 'www.tal83.com'
W, H = 1080, 1920

FONT = {'he': 'Heebo', 'ar': 'NotoSansArabic', 'fa': 'NotoSansArabic', 'am': 'NotoSansEthiopic', 'hi': 'NotoSansDevanagari',
        'th': 'NotoSansThai', 'zh': 'CJK'}
RTL = ('he', 'ar', 'fa')

# [greeting, headline, sub line (training only), brand, always at your service]
T = {
 'he': ['שבוע טוב!', 'מנוף פנוי למחר!', 'מדריך עבודה בגובה – פנוי למחר עבורך!', 'הדרכה מקצועית וסבלנית, לפי התקנות, אספקת ציוד ועוד', 'אופק את טל מנופים', 'תמיד לשירותך'],
 'en': ['Have a great week!', 'Crane available tomorrow!', 'Working-at-height instructor – available for you tomorrow!', 'Professional, patient training per regulations, equipment supply and more', 'Ofek et Tal Cranes', 'Always at your service'],
 'ar': ['أسبوع سعيد!', 'رافعة متاحة غدًا!', 'مدرّب العمل على المرتفعات – متاح لك غدًا!', 'تدريب مهني وصبور وفق الأنظمة، توفير المعدات والمزيد', 'أوفيك وطال للرافعات', 'دائمًا في خدمتك'],
 'ru': ['Хорошей недели!', 'Автовышка свободна на завтра!', 'Инструктор по работе на высоте – свободен для вас завтра!', 'Профессиональное терпеливое обучение по нормам, снаряжение и многое другое', 'Офек и Таль – автовышки', 'Всегда к вашим услугам'],
 'fr': ['Bonne semaine !', 'Nacelle disponible demain !', 'Formateur travail en hauteur – disponible demain pour vous !', 'Formation professionnelle et patiente, selon la réglementation, équipement fourni et plus', 'Ofek et Tal Grues', 'Toujours à votre service'],
 'am': ['መልካም ሳምንት!', 'ክሬን ነገ ዝግጁ ነው!', 'የከፍታ ሥራ አሰልጣኝ – ነገ ለእርስዎ ዝግጁ!', 'ሙያዊ እና ትዕግሥተኛ ስልጠና በደንቡ መሠረት፣ የመሣሪያ አቅርቦት እና ሌሎችም', 'ኦፌክ እና ታል ክሬኖች', 'ሁልጊዜ ለአገልግሎትዎ'],
 'hi': ['आपका सप्ताह शुभ हो!', 'क्रेन कल के लिए उपलब्ध!', 'ऊंचाई पर काम का प्रशिक्षक – कल आपके लिए उपलब्ध!', 'नियमों के अनुसार पेशेवर, धैर्यवान प्रशिक्षण, उपकरण और भी बहुत कुछ', 'ओफ़ेक एट ताल क्रेन्स', 'हमेशा आपकी सेवा में'],
 'ro': ['Săptămână bună!', 'Macara disponibilă mâine!', 'Instructor pentru lucru la înălțime – disponibil mâine pentru tine!', 'Instruire profesională și răbdătoare, conform reglementărilor, echipament și multe altele', 'Ofek et Tal Macarale', 'Mereu la dispoziția ta'],
 'zh': ['一周愉快！', '明天有吊车可用！', '高空作业培训师——明天为您服务！', '专业耐心的培训，符合法规，提供装备等', 'Ofek et Tal 吊车', '随时为您服务'],
 'th': ['ขอให้มีสัปดาห์ที่ดี!', 'มีเครนว่างพรุ่งนี้!', 'ครูฝึกงานบนที่สูง – ว่างพรุ่งนี้สำหรับคุณ!', 'อบรมอย่างมืออาชีพและใจเย็น ตามกฎระเบียบ พร้อมอุปกรณ์และอื่น ๆ', 'Ofek et Tal เครน', 'ยินดีให้บริการเสมอ'],
 'es': ['¡Buena semana!', '¡Grúa disponible mañana!', 'Instructor de trabajo en altura – ¡disponible mañana para ti!', 'Capacitación profesional y paciente, según la normativa, equipo y más', 'Ofek et Tal Grúas', 'Siempre a tu servicio'],
 'fa': ['هفته خوبی داشته باشید!', 'جرثقیل برای فردا آماده است!', 'مربی کار در ارتفاع – فردا در خدمت شما!', 'آموزش حرفه‌ای و صبورانه، طبق مقررات، تأمین تجهیزات و بیشتر', 'افک و تال جرثقیل', 'همیشه در خدمت شما'],
}
LANGS = list(T)


def font(lang, size, w='Bold'):
    name = FONT.get(lang, 'OpenSans')
    if name == 'CJK':
        return ImageFont.truetype(CJK, size, index=2)   # SC
    f = ImageFont.truetype(os.path.join(F, name + '.ttf'), size, layout_engine=ImageFont.Layout.RAQM)
    try: f.set_variation_by_name(w)
    except Exception: pass
    return f


def wrap(d, text, f, maxw, lang):
    words = list(text) if lang == 'zh' else text.split(' ')
    sep = '' if lang == 'zh' else ' '
    lines, cur = [], ''
    for w in words:
        t = (cur + sep + w) if cur else w
        if d.textlength(t, font=f, direction='rtl' if lang in RTL else None) <= maxw: cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines


def block(d, y, text, lang, size, fill, maxw=940, w='Bold', shadow=True):
    f = font(lang, size, w)
    while True:
        lines = wrap(d, text, f, maxw, lang)
        if len(lines) <= 3 or size < 40: break
        size -= 4; f = font(lang, size, w)
    for ln in lines:
        kw = {'direction': 'rtl'} if lang in RTL else {}
        tw = d.textlength(ln, font=f, **kw)
        x = (W - tw) / 2
        if shadow: d.text((x + 3, y + 3), ln, font=f, fill=(0, 0, 0, 200), **kw)
        d.text((x, y), ln, font=f, fill=fill, **kw)
        y += int(size * 1.35)
    return y


def card(kind, lang, parts='abc'):
    t = T[lang]
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    # night gradient panel (motzaei Shabbat)
    pan = Image.new('RGBA', (W, H), (0, 0, 0, 0)); pd = ImageDraw.Draw(pan)
    for yy in range(H):
        a = int(150 + 70 * (yy / H) ** 0.8)
        pd.line([(0, yy), (W, yy)], fill=(8, 18, 48, min(a, 215)))
    if 'a' in parts: im.alpha_composite(pan)
    # stars
    rnd = random.Random(hash(lang) & 0xffff)
    for _ in range(70 if 'a' in parts else 0):
        x, y, r = rnd.randint(0, W), rnd.randint(0, 520), rnd.choice([1, 1, 2, 2, 3])
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 220, rnd.randint(120, 255)))
    try:
        logo = Image.open(os.path.join(ROOT, 'assets', 'logo_badge.png')).convert('RGBA'); logo.thumbnail((230, 230))
        if 'a' in parts: im.alpha_composite(logo, ((W - logo.width) // 2, 120))
    except Exception: pass
    y = 400
    full = d
    dn = ImageDraw.Draw(Image.new('RGBA', (W, H)))   # measuring-only canvas for parts not drawn
    d = full if 'a' in parts else dn
    y = block(d, y, t[0], lang, 118, (255, 214, 64, 255))
    y += 50
    d = full if 'b' in parts else dn
    if kind == 'c':
        y = block(d, y, t[1], lang, 92, (255, 255, 255, 255))
    else:
        y = block(d, y, t[2], lang, 76, (255, 255, 255, 255))
        y += 20
        y = block(d, y, t[3], lang, 50, (220, 232, 255, 255), w='Medium')
    d = full if 'c' in parts else dn
    # phone pill
    y = max(y + 60, 1180)
    pf = font('en', 96); pw = d.textlength(PHONE, font=pf)
    d.rounded_rectangle([(W - pw) / 2 - 50, y, (W + pw) / 2 + 50, y + 150], 75, fill=(255, 196, 0, 255))
    d.text(((W - pw) / 2, y + 14), PHONE, font=pf, fill=(10, 20, 50, 255))
    y += 200
    y = block(d, y, t[4], lang, 64, (255, 255, 255, 255))
    y = block(d, y + 6, t[5], lang, 52, (255, 214, 64, 255), w='Medium')
    sf = font('en', 54); sw = d.textlength(SITE, font=sf)
    d.text(((W - sw) / 2, H - 170), SITE, font=sf, fill=(255, 255, 255, 255))
    return im


def render(kind, lang, bgs, secs=30):
    os.makedirs(OUT, exist_ok=True)
    tmp = [os.path.join(OUT, '_card-%s-%s-%s.png' % (kind, lang, p)) for p in 'abc']
    for p, f in zip('abc', tmp): card(kind, lang, p).save(f)
    out = os.path.join(OUT, 'sv30-%s-%s.mp4' % (kind, lang))
    music = os.path.join(ROOT, 'assets', 'music', 'synth80s%d.mp3' % (1 + (LANGS.index(lang) + (kind == 't')) % 3))
    seg = secs / 3 + 1
    zp = "scale=1188:2112:force_original_aspect_ratio=increase,crop=1188:2112,zoompan=z='min(zoom+0.0006,1.08)':d=%d:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30,boxblur=2:1,setsar=1" % int(seg * 30)
    fc = ("[0:v]%s[b0];[1:v]%s[b1];[2:v]%s[b2];" % (zp, zp, zp) +
          "[b0][b1]xfade=transition=fade:duration=1:offset=%.2f[x1];[x1][b2]xfade=transition=fade:duration=1:offset=%.2f[bg];" % (secs / 3 - .5, 2 * secs / 3 - 1) +
          "[3:v]format=rgba,fade=in:st=0.3:d=0.9:alpha=1[ca];[4:v]format=rgba,fade=in:st=1.6:d=0.8:alpha=1[cb];[5:v]format=rgba,fade=in:st=3.0:d=0.8:alpha=1[cc];"
          "[bg][ca]overlay=0:0[o1];[o1][cb]overlay=0:0[o2];[o2][cc]overlay=0:0,format=yuv420p,fade=in:st=0:d=0.5,fade=out:st=%.2f:d=0.8[v]" % (secs - .8))
    cmd = ['ffmpeg', '-v', 'error', '-y']
    for bg in bgs: cmd += ['-loop', '1', '-framerate', '30', '-t', str(seg), '-i', bg]
    for f in tmp: cmd += ['-loop', '1', '-framerate', '30', '-i', f]
    cmd += ['-i', music, '-filter_complex', fc, '-map', '[v]', '-map', '6:a', '-t', str(secs),
            '-af', 'afade=in:d=0.3,afade=out:st=%d:d=1.5,volume=0.9' % (secs - 1.5), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23', '-c:a', 'aac', '-b:a', '160k',
            '-movflags', '+faststart', out]
    subprocess.run(cmd, check=True)
    for f in tmp: os.remove(f)
    return out


if __name__ == '__main__':
    kinds = [sys.argv[1]] if len(sys.argv) > 1 else ['c', 't']
    langs = [sys.argv[2]] if len(sys.argv) > 2 else LANGS
    bgs = sorted(f for f in os.listdir(os.path.join(ROOT, 'assets', 'cities')) if f.startswith('ai4-bama'))
    for k in kinds:
        for l in langs:
            i = LANGS.index(l) * 3 + (k == 't') * 7
            print(render(k, l, [os.path.join(ROOT, 'assets', 'cities', bgs[(i + j) % len(bgs)]) for j in range(3)]))
