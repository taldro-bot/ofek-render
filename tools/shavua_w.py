"""5.12 Tal: weekly "שבוע טוב – מדריך עבודה בגובה פנוי למחר" (kind w), 30 s, 3 scenes, with next Sunday's date, 80s synth music.
Rendered every week in the cloud (.github/workflows/shavua-w.yml) -> media/shavua/sv30-w-<lang>-<YYYYMMDD>.mp4
  python3 tools/shavua_w.py [lang|all] [YYYY-MM-DD sunday]"""
import os, sys, subprocess, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shavua_tov as S
from PIL import Image, ImageDraw

W, H = S.W, S.H
# [greeting, sunday, headline, s2 title, s2 topics, s2 practice, s3 a, s3 b, s3 c, details]   (Tal's words, 5.12)
TW = {
 'he': ['שבוע טוב!', 'יום ראשון', 'מדריך עבודה בגובה פנוי למחר', 'מגיעים לשטח – הדרכת עבודה בגובה מסודרת, על פי התקנות', 'מבוא לעבודה בגובה · סולמות · גגות · פיגומים', 'נכיר את הציוד ונתרגל: סולמות, קו חיים אנכי ואופקי, מערכות למניעה ולבלימת נפילה ועוד', 'מגיע לכל הארץ', 'מינימום 2 משתתפים', 'משתתף 1 – בהגעה אלינו לפתח תקווה', 'לפרטים'],
 'en': ['Have a great week!', 'Sunday', 'Working-at-height instructor available tomorrow', 'We come to your site – a full working-at-height training, per the regulations', 'Intro to working at height · Ladders · Roofs · Scaffolds', 'Meet the equipment and practice: ladders, vertical and horizontal lifelines, fall-prevention and fall-arrest systems and more', 'Anywhere in Israel', 'Minimum 2 participants', '1 participant – at our place in Petah Tikva', 'Details'],
 'ar': ['أسبوع سعيد!', 'الأحد', 'مدرّب العمل على المرتفعات متاح غدًا', 'نصل إليكم في الموقع – تدريب منظّم على العمل في المرتفعات وفق الأنظمة', 'مقدمة للعمل في المرتفعات · السلالم · الأسطح · السقالات', 'نتعرّف على المعدات ونتدرّب: السلالم، خط الحياة العمودي والأفقي، أنظمة منع السقوط وإيقافه والمزيد', 'نصل إلى كل البلاد', 'حدّ أدنى مشاركان', 'مشارك واحد – بالحضور إلينا في بيتح تكفا', 'للتفاصيل'],
 'ru': ['Хорошей недели!', 'Воскресенье', 'Инструктор по работе на высоте свободен завтра', 'Приезжаем на объект – полноценное обучение работе на высоте по нормам', 'Введение · Лестницы · Крыши · Леса', 'Знакомимся со снаряжением и тренируемся: лестницы, вертикальная и горизонтальная страховочная линия, системы предотвращения и остановки падения', 'Выезд по всей стране', 'Минимум 2 участника', '1 участник – у нас в Петах-Тикве', 'Подробности'],
 'fr': ['Bonne semaine !', 'Dimanche', 'Formateur travail en hauteur disponible demain', 'Nous venons sur votre chantier – formation complète au travail en hauteur, selon la réglementation', 'Introduction · Échelles · Toits · Échafaudages', "Découverte de l'équipement et pratique : échelles, lignes de vie verticale et horizontale, systèmes de prévention et d'arrêt des chutes", 'Partout en Israël', 'Minimum 2 participants', '1 participant – chez nous à Petah Tikva', 'Détails'],
 'am': ['መልካም ሳምንት!', 'እሑድ', 'የከፍታ ሥራ አሰልጣኝ ነገ ዝግጁ ነው', 'ወደ ሥራ ቦታዎ እንመጣለን – በደንቡ መሠረት የተደራጀ የከፍታ ሥራ ስልጠና', 'መግቢያ · መሰላሎች · ጣሪያዎች · ስካፎልዲንግ', 'መሣሪያዎችን እናውቃለን እና እንለማመዳለን፦ መሰላሎች፣ ቋሚና አግድም የሕይወት መስመር፣ የመውደቅ መከላከያ እና ማቆሚያ ሥርዓቶች', 'በመላ አገሪቱ እንመጣለን', 'ቢያንስ 2 ተሳታፊዎች', '1 ተሳታፊ – ፔታህ ቲክቫ ወደ እኛ በመምጣት', 'ለዝርዝሮች'],
 'hi': ['आपका सप्ताह शुभ हो!', 'रविवार', 'ऊंचाई पर काम का प्रशिक्षक कल उपलब्ध', 'हम आपकी साइट पर आते हैं – नियमों के अनुसार पूरा प्रशिक्षण', 'परिचय · सीढ़ियाँ · छतें · मचान', 'उपकरण जानें और अभ्यास करें: सीढ़ियाँ, ऊर्ध्वाधर व क्षैतिज लाइफलाइन, गिरने से रोकने और रोकथाम की प्रणालियाँ', 'पूरे इज़राइल में', 'न्यूनतम 2 प्रतिभागी', '1 प्रतिभागी – पेटा टिकवा में हमारे यहाँ', 'विवरण'],
 'ro': ['Săptămână bună!', 'Duminică', 'Instructor pentru lucru la înălțime disponibil mâine', 'Venim pe șantier – instruire completă pentru lucru la înălțime, conform reglementărilor', 'Introducere · Scări · Acoperișuri · Schele', 'Cunoaștem echipamentul și exersăm: scări, linii de viață verticale și orizontale, sisteme de prevenire și oprire a căderii', 'Venim în toată țara', 'Minim 2 participanți', '1 participant – la noi, în Petah Tikva', 'Detalii'],
 'zh': ['一周愉快！', '星期日', '高空作业培训师明天有空', '我们到工地上课——按法规进行正规高空作业培训', '入门 · 梯子 · 屋顶 · 脚手架', '认识装备并实操：梯子、垂直与水平生命线、防坠落与坠落制动系统等', '全国上门', '最少2名学员', '1名学员——请到佩塔提克瓦我们这里', '详情'],
 'th': ['ขอให้มีสัปดาห์ที่ดี!', 'วันอาทิตย์', 'ครูฝึกงานบนที่สูงว่างพรุ่งนี้', 'เราไปถึงหน้างาน – อบรมงานบนที่สูงครบถ้วนตามกฎระเบียบ', 'บทนำ · บันได · หลังคา · นั่งร้าน', 'รู้จักอุปกรณ์และฝึกปฏิบัติ: บันได เส้นชีวิตแนวตั้งและแนวนอน ระบบป้องกันและหยุดการตก', 'ไปได้ทั่วประเทศ', 'ขั้นต่ำ 2 คน', '1 คน – มาที่เราในเปตาห์ติกวา', 'รายละเอียด'],
 'es': ['¡Buena semana!', 'Domingo', 'Instructor de trabajo en altura disponible mañana', 'Vamos a tu obra – capacitación completa de trabajo en altura, según la normativa', 'Introducción · Escaleras · Techos · Andamios', 'Conocemos el equipo y practicamos: escaleras, líneas de vida vertical y horizontal, sistemas de prevención y detención de caídas', 'Llegamos a todo el país', 'Mínimo 2 participantes', '1 participante – en nuestro lugar en Petaj Tikva', 'Detalles'],
 'fa': ['هفته خوبی داشته باشید!', 'یکشنبه', 'مربی کار در ارتفاع فردا آماده است', 'به محل کار شما می‌آییم – آموزش منظم کار در ارتفاع طبق مقررات', 'مقدمه · نردبان‌ها · سقف‌ها · داربست', 'با تجهیزات آشنا می‌شویم و تمرین می‌کنیم: نردبان، خط حیات عمودی و افقی، سیستم‌های پیشگیری و توقف سقوط', 'در سراسر کشور', 'حداقل ۲ نفر', '۱ نفر – با مراجعه به ما در پتح تیکوا', 'جزئیات'],
}
YEL, WHITE, SOFT = (255, 214, 64, 255), (255, 255, 255, 255), (220, 232, 255, 255)


def panel():
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for yy in range(H):
        d.line([(0, yy), (W, yy)], fill=(8, 18, 48, min(215, int(150 + 70 * (yy / H) ** 0.8))))
    try:
        logo = Image.open(os.path.join(S.ROOT, 'assets', 'logo_badge.png')).convert('RGBA'); logo.thumbnail((200, 200))
        im.alpha_composite(logo, ((W - logo.width) // 2, 110))
    except Exception: pass
    return im, ImageDraw.Draw(im)


def phone(d, y):
    pf = S.font('en', 96); pw = d.textlength(S.PHONE, font=pf)
    d.rounded_rectangle([(W - pw) / 2 - 50, y, (W + pw) / 2 + 50, y + 150], 75, fill=(255, 196, 0, 255))
    d.text(((W - pw) / 2, y + 14), S.PHONE, font=pf, fill=(10, 20, 50, 255))
    sf = S.font('en', 52); sw = d.textlength(S.SITE, font=sf); d.text(((W - sw) / 2, H - 170), S.SITE, font=sf, fill=WHITE)


def scenes(lang, sunday):
    t = TW[lang]; date = '%s, %d.%d' % (t[1], sunday.day, sunday.month)
    im1, d = panel(); y = 400
    y = S.block(d, y, t[0], lang, 120, YEL); y = S.block(d, y + 10, date, lang, 70, SOFT, w='Medium')
    y = S.block(d, y + 60, t[2], lang, 96, WHITE); phone(d, max(y + 80, 1300))
    im2, d = panel(); y = 400
    y = S.block(d, y, t[3], lang, 66, WHITE); y = S.block(d, y + 40, t[4], lang, 62, YEL)
    y = S.block(d, y + 40, t[5], lang, 50, SOFT, w='Medium'); phone(d, max(y + 60, 1420))
    im3, d = panel(); y = 420
    for k, sz in ((6, 80), (7, 70), (8, 60)):
        y = S.block(d, y, t[k], lang, sz, WHITE if k != 6 else YEL) + 30
    y = S.block(d, y + 20, t[9] + ':', lang, 56, SOFT, w='Medium'); phone(d, max(y + 10, 1250))
    y2 = S.block(d, 1440, S.T[lang][4], lang, 60, WHITE)
    return [im1, im2, im3]


def render(lang, sunday, secs=30):
    os.makedirs(S.OUT, exist_ok=True)
    cards = []
    for k, im in enumerate(scenes(lang, sunday)):
        f = os.path.join(S.OUT, '_w-%s-%d.png' % (lang, k)); im.save(f); cards.append(f)
    out = os.path.join(S.OUT, 'sv30-w-%s-%s.mp4' % (lang, sunday.strftime('%Y%m%d')))
    music = os.path.join(S.ROOT, 'assets', 'music', 'synth80s%d.mp3' % (1 + (S.LANGS.index(lang) + sunday.isocalendar()[1]) % 8))   # 6.12 Tal: vary – 8 own tracks, rotate weekly
    bgs = sorted(f for f in os.listdir(os.path.join(S.ROOT, 'assets', 'cities')) if f.startswith('ai4-bama'))
    i = S.LANGS.index(lang) * 3 + 2
    bgs = [os.path.join(S.ROOT, 'assets', 'cities', bgs[(i + j) % len(bgs)]) for j in range(3)]
    seg = secs / 3 + 1
    zp = "scale=1188:2112:force_original_aspect_ratio=increase,crop=1188:2112,zoompan=z='min(zoom+0.0006,1.08)':d=%d:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30,boxblur=2:1,setsar=1" % int(seg * 30)
    a, b = secs / 3, 2 * secs / 3
    fc = ("[0:v]%s[b0];[1:v]%s[b1];[2:v]%s[b2];" % (zp, zp, zp) +
          "[b0][b1]xfade=transition=fade:duration=1:offset=%.2f[x1];[x1][b2]xfade=transition=fade:duration=1:offset=%.2f[bg];" % (a - .5, b - 1) +
          "[3:v]format=rgba,fade=in:st=0.2:d=0.7:alpha=1,fade=out:st=%.2f:d=0.6:alpha=1[c1];" % (a - .6) +
          "[4:v]format=rgba,fade=in:st=%.2f:d=0.6:alpha=1,fade=out:st=%.2f:d=0.6:alpha=1[c2];" % (a, b - .6) +
          "[5:v]format=rgba,fade=in:st=%.2f:d=0.6:alpha=1[c3];" % b +
          "[bg][c1]overlay=0:0:enable='lt(t,%.2f)'[o1];[o1][c2]overlay=0:0:enable='between(t,%.2f,%.2f)'[o2];[o2][c3]overlay=0:0:enable='gte(t,%.2f)',format=yuv420p,fade=in:st=0:d=0.5,fade=out:st=%.2f:d=0.8[v]" % (a, a - .1, b, b - .1, secs - .8))
    cmd = ['ffmpeg', '-v', 'error', '-y']
    for bg in bgs: cmd += ['-loop', '1', '-framerate', '30', '-t', str(seg), '-i', bg]
    for f in cards: cmd += ['-loop', '1', '-framerate', '30', '-i', f]
    cmd += ['-i', music, '-filter_complex', fc, '-map', '[v]', '-map', '6:a', '-t', str(secs),
            '-af', 'afade=in:d=0.3,afade=out:st=%d:d=1.5,volume=0.9' % (secs - 1.5), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23', '-c:a', 'aac', '-b:a', '160k',
            '-movflags', '+faststart', out]
    subprocess.run(cmd, check=True)
    for f in cards: os.remove(f)
    return out


def next_sunday(today=None):
    today = today or (datetime.datetime.utcnow() + datetime.timedelta(hours=2)).date()
    return today + datetime.timedelta(days=(6 - today.weekday()) % 7 or 7)   # Mon=0 … Sun=6


if __name__ == '__main__':
    langs = list(TW) if len(sys.argv) < 2 or sys.argv[1] == 'all' else [sys.argv[1]]
    sunday = datetime.date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2 else next_sunday()
    for l in langs:
        print(render(l, sunday))
