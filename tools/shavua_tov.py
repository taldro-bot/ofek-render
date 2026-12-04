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

# 5.12 Tal (his own words): "זוכרים? למנופאי לא מצלצלים, הודעה שולחים" (kind m) – calm, V sign. [title, l1, l2, l3, closing, short (end card), hashtags]
TM = {
 "he": ["זוכרים? למנופאי לא מצלצלים, הודעה שולחים", "למנופאי בשיחות – לא מפריעים!", "אולי הוא בדיוק משהו מסובך, מרים.", "הודעה שולחים ועם המנופאי, בנחת, מתכתבים!", "הודעה שולחים – יחד מועדף מקבלים!", "למנופאי לא מצלצלים, הודעה שולחים", "#למנופאי_לא_מצלצלים #הודעה_שולחים #בטיחות_בגובה #אופק_את_טל_מנופים"],
 "en": ["Remember? Don't call the crane operator – send a message", "Don't interrupt the crane operator with calls!", "He may be lifting something tricky right now.", "Send a message and chat with the operator, calmly!", "Send a message – get priority together!", "Don't call the operator – send a message", "#DontCallJustText #CraneSafety #WorkingAtHeight #OfekEtTal"],
 "ar": ["تذكرون؟ لا تتصلوا بمشغّل الرافعة، أرسلوا رسالة", "لا تزعجوا مشغّل الرافعة بالمكالمات!", "ربما يرفع الآن شيئًا معقدًا.", "أرسلوا رسالة وتراسلوا مع المشغّل بهدوء!", "أرسلوا رسالة – معًا تحصلون على الأولوية!", "لا تتصلوا بمشغّل الرافعة، أرسلوا رسالة", "#أرسل_رسالة #سلامة_الرافعات #العمل_على_المرتفعات #OfekEtTal"],
 "ru": ["Помните? Крановщику не звонят – пишут сообщение", "Не отвлекайте крановщика звонками!", "Возможно, он прямо сейчас поднимает что-то сложное.", "Напишите сообщение и спокойно переписывайтесь с крановщиком!", "Пишите сообщение – вместе получаете приоритет!", "Крановщику не звонят – пишут сообщение", "#пишитенезвоните #безопасность #автовышка #OfekEtTal"],
 "fr": ["Vous vous souvenez ? Le grutier, on ne l'appelle pas – on lui écrit", "Ne dérangez pas le grutier avec des appels !", "Il soulève peut-être quelque chose de délicat en ce moment.", "Envoyez un message et échangez calmement avec le grutier !", "Envoyez un message – ensemble, vous êtes prioritaires !", "Le grutier, on ne l'appelle pas – on lui écrit", "#onécritonnappellepas #sécurité #nacelle #OfekEtTal"],
 "am": ["ያስታውሳሉ? ለክሬን ኦፕሬተሩ አይደውሉ፣ መልዕክት ይላኩ", "ክሬን ኦፕሬተሩን በጥሪ አያቋርጡ!", "ምናልባት አሁን ውስብስብ ነገር እያነሳ ሊሆን ይችላል።", "መልዕክት ይላኩ እና ከኦፕሬተሩ ጋር በእርጋታ ይጻጻፉ!", "መልዕክት ይላኩ – አብረን ቅድሚያ እናገኛለን!", "ለኦፕሬተሩ አይደውሉ፣ መልዕክት ይላኩ", "#መልዕክት_ይላኩ #ደህንነት #OfekEtTal"],
 "hi": ["याद है? क्रेन ऑपरेटर को फ़ोन नहीं, मैसेज भेजिए", "क्रेन ऑपरेटर को कॉल से परेशान न करें!", "हो सकता है वह अभी कुछ मुश्किल उठा रहा हो।", "मैसेज भेजिए और ऑपरेटर से आराम से बात कीजिए!", "मैसेज भेजिए – साथ मिलकर प्राथमिकता पाइए!", "ऑपरेटर को फ़ोन नहीं, मैसेज भेजिए", "#मैसेजभेजिए #सुरक्षा #क्रेन #OfekEtTal"],
 "ro": ["Vă amintiți? Pe macaragiu nu-l sunați – îi trimiteți mesaj", "Nu deranjați macaragiul cu apeluri!", "Poate tocmai ridică ceva complicat.", "Trimiteți un mesaj și discutați liniștit cu macaragiul!", "Trimiteți mesaj – împreună primiți prioritate!", "Macaragiul nu se sună – i se scrie", "#trimitemesaj #siguranta #macara #OfekEtTal"],
 "zh": ["记住了吗？别给吊车司机打电话，请发消息", "不要用电话打扰吊车司机！", "他可能正在吊装复杂的东西。", "发消息，和司机从容沟通！", "发消息——一起优先获得服务！", "别打电话，请发消息", "#请发消息 #吊车安全 #高空作业 #OfekEtTal"],
 "th": ["จำได้ไหม? อย่าโทรหาคนขับเครน ส่งข้อความแทน", "อย่ารบกวนคนขับเครนด้วยการโทร!", "เขาอาจกำลังยกของที่ซับซ้อนอยู่", "ส่งข้อความ แล้วคุยกับคนขับเครนอย่างสบายใจ!", "ส่งข้อความ – ได้รับสิทธิ์ก่อนไปด้วยกัน!", "อย่าโทร ส่งข้อความแทน", "#ส่งข้อความ #ความปลอดภัย #เครน #OfekEtTal"],
 "es": ["¿Recuerdan? Al gruista no se le llama, se le envía un mensaje", "¡No interrumpan al gruista con llamadas!", "Quizás justo está levantando algo complicado.", "¡Envíen un mensaje y escríbanse con el gruista con calma!", "Envíen un mensaje – ¡juntos reciben prioridad!", "Al gruista no se le llama – se le escribe", "#escribenollames #seguridad #grua #OfekEtTal"],
 "fa": ["یادتان هست؟ به اپراتور جرثقیل زنگ نزنید، پیام بفرستید", "اپراتور جرثقیل را با تماس مزاحم نشوید!", "شاید همین الان چیز پیچیده‌ای را بلند می‌کند.", "پیام بفرستید و با آرامش با اپراتور مکاتبه کنید!", "پیام بفرستید – با هم اولویت بگیرید!", "زنگ نزنید، پیام بفرستید", "#پیام_بفرستید #ایمنی #جرثقیل #OfekEtTal"],
}

# 5.12 Tal: Thursday night "חמישי שמח" (kind h, Tal-approved wording): [greeting, week ended safely, family/rest, see you Sunday, small: crane Friday urgent only]
TH = {
 "he": ["חמישי שמח!", "עוד שבוע נהדר הסתיים בבטחה", "זה הזמן לכבות את הנייד ולהיות עם הילדים והמשפחה. צאו, תטענו מצברים, תבלו ותנוחו.", "נתראה ביום ראשון, בכוחות מחודשים!", "מנוף לשישי: במקרים דחופים בלבד"],
 "en": ["Happy Thursday!", "Another great week wrapped up safely", "Time to switch off the phone and be with the kids and family. Go out, recharge, have fun and rest.", "See you on Sunday, fully recharged!", "Crane on Friday: urgent cases only"],
 "ar": ["خميس سعيد!", "انتهى أسبوع رائع آخر بأمان", "حان وقت إطفاء الهاتف وقضاء الوقت مع الأولاد والعائلة. اخرجوا، اشحنوا طاقتكم، استمتعوا وارتاحوا.", "نراكم يوم الأحد بقوى متجددة!", "رافعة يوم الجمعة: للحالات العاجلة فقط"],
 "ru": ["Счастливого четверга!", "Ещё одна отличная неделя завершилась безопасно", "Время выключить телефон и побыть с детьми и семьёй. Отдыхайте, набирайтесь сил, развлекайтесь.", "До встречи в воскресенье с новыми силами!", "Автовышка в пятницу: только срочные случаи"],
 "fr": ["Bon jeudi !", "Encore une belle semaine terminée en toute sécurité", "C'est le moment d'éteindre le téléphone et de profiter des enfants et de la famille. Sortez, rechargez les batteries, amusez-vous et reposez-vous.", "À dimanche, pleins d'énergie !", "Nacelle le vendredi : urgences uniquement"],
 "am": ["መልካም ሐሙስ!", "ሌላ ድንቅ ሳምንት በሰላም ተጠናቀቀ", "ስልኩን አጥፍተው ከልጆችና ከቤተሰብ ጋር የሚሆኑበት ጊዜ ነው። ውጡ፣ ኃይል ሙሉ፣ ተዝናኑ እና እረፉ።", "እሑድ በታደሰ ኃይል እንገናኝ!", "አርብ ክሬን፦ ለአስቸኳይ ጉዳዮች ብቻ"],
 "hi": ["गुरुवार मुबारक!", "एक और शानदार सप्ताह सुरक्षित रूप से पूरा हुआ", "फ़ोन बंद करने और बच्चों व परिवार के साथ रहने का समय है। बाहर जाइए, ऊर्जा भरिए, मज़े कीजिए और आराम कीजिए।", "रविवार को नई ऊर्जा के साथ मिलते हैं!", "शुक्रवार को क्रेन: केवल आपात स्थिति में"],
 "ro": ["Joi fericită!", "Încă o săptămână grozavă s-a încheiat în siguranță", "E momentul să închideți telefonul și să fiți cu copiii și familia. Ieșiți, reîncărcați-vă bateriile, distrați-vă și odihniți-vă.", "Ne vedem duminică, cu forțe noi!", "Macara vineri: doar urgențe"],
 "zh": ["周四快乐！", "又一个美好的一周安全结束了", "是时候关掉手机，陪陪孩子和家人了。出去走走，充充电，尽情玩乐，好好休息。", "周日见，满血归来！", "周五吊车：仅限紧急情况"],
 "th": ["สุขสันต์วันพฤหัสบดี!", "อีกหนึ่งสัปดาห์ที่ยอดเยี่ยมผ่านไปอย่างปลอดภัย", "ถึงเวลาปิดโทรศัพท์ แล้วอยู่กับลูกๆ และครอบครัว ออกไปเที่ยว ชาร์จพลัง สนุกและพักผ่อน", "พบกันวันอาทิตย์ด้วยพลังเต็มเปี่ยม!", "เครนวันศุกร์: เฉพาะกรณีเร่งด่วน"],
 "es": ["¡Feliz jueves!", "Otra gran semana terminó de forma segura", "Es hora de apagar el teléfono y estar con los niños y la familia. Salgan, recarguen energías, diviértanse y descansen.", "¡Nos vemos el domingo con energías renovadas!", "Grúa el viernes: solo urgencias"],
 "fa": ["پنجشنبه خوش!", "یک هفته عالی دیگر با امنیت به پایان رسید", "وقت آن است که تلفن را خاموش کنید و با بچه‌ها و خانواده باشید. بیرون بروید، شارژ شوید، خوش بگذرانید و استراحت کنید.", "یکشنبه با انرژی تازه می‌بینیمتان!", "جرثقیل جمعه: فقط موارد فوری"],
}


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


def card(kind, lang, parts='abc', sc=1.0):
    t = T[lang]
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    # night gradient panel (motzaei Shabbat)
    pan = Image.new('RGBA', (W, H), (0, 0, 0, 0)); pd = ImageDraw.Draw(pan)
    for yy in range(H):
        a = int(150 + 70 * (yy / H) ** 0.8)
        pd.line([(0, yy), (W, yy)], fill=((6, 44, 50, min(a, 220)) if kind == 'm' else (8, 18, 48, min(a, 215))))
    if 'a' in parts: im.alpha_composite(pan)
    # stars
    rnd = random.Random(hash(lang) & 0xffff)
    for _ in range(70 if 'a' in parts and kind != 'm' else 0):
        x, y, r = rnd.randint(0, W), rnd.randint(0, 520), rnd.choice([1, 1, 2, 2, 3])
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 220, rnd.randint(120, 255)))
    try:
        logo = Image.open(os.path.join(ROOT, 'assets', 'logo_badge.png')).convert('RGBA'); logo.thumbnail((230, 230))
        if 'a' in parts: im.alpha_composite(logo, ((W - logo.width) // 2, 120))
    except Exception: pass
    y = 400
    full = d
    dn = ImageDraw.Draw(Image.new('RGBA', (W, H)))   # measuring-only canvas for parts not drawn
    if kind == 'm':
        return card_m(im, full, dn, lang, parts, sc)
    d = full if 'a' in parts else dn
    y = block(d, y, (TH[lang][0] if kind == 'h' else t[0]), lang, int(118 * sc), (255, 214, 64, 255))
    y += 50
    d = full if 'b' in parts else dn
    if kind == 'h':
        y = block(d, y - 20, TH[lang][1], lang, int(70 * sc), (255, 255, 255, 255))
        y = block(d, y + 14, TH[lang][2], lang, int(46 * sc), (220, 232, 255, 255), w='Medium')
        y = block(d, y + 14, TH[lang][3], lang, int(62 * sc), (255, 214, 64, 255))
        y = block(d, y + 10, TH[lang][4], lang, max(30, int(36 * sc)), (200, 210, 230, 255), w='Regular')
        if y > 1150 and sc > 0.6:
            return card(kind, lang, parts, sc - 0.08)   # too long (e.g. Russian) -> shrink everything
    elif kind == 'c':
        y = block(d, y, t[1], lang, 92, (255, 255, 255, 255))
    else:
        y = block(d, y, t[2], lang, 76, (255, 255, 255, 255))
        y += 20
        y = block(d, y, t[3], lang, 50, (220, 232, 255, 255), w='Medium')
    d = full if 'c' in parts else dn
    # phone pill
    y = max(y + 50, 1180)
    pf = font('en', 96); pw = d.textlength(PHONE, font=pf)
    d.rounded_rectangle([(W - pw) / 2 - 50, y, (W + pw) / 2 + 50, y + 150], 75, fill=(255, 196, 0, 255))
    d.text(((W - pw) / 2, y + 14), PHONE, font=pf, fill=(10, 20, 50, 255))
    y += 200
    y = block(d, y, t[4], lang, 64, (255, 255, 255, 255))
    y = block(d, y + 6, t[5], lang, 52, (255, 214, 64, 255), w='Medium')
    sf = font('en', 54); sw = d.textlength(SITE, font=sf)
    d.text(((W - sw) / 2, H - 170), SITE, font=sf, fill=(255, 255, 255, 255))
    return im


def vsign(d, cx, cy, r):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(46, 204, 113, 255), outline=(255, 255, 255, 255), width=8)
    d.line([(cx - r * .45, cy + r * .02), (cx - r * .12, cy + r * .35), (cx + r * .5, cy - r * .35)], fill=(255, 255, 255, 255), width=int(r * .2), joint='curve')


def card_m(im, full, dn, lang, parts, sc=1.0):
    m = TM[lang]
    d = full if 'a' in parts else dn
    if 'a' in parts: vsign(full, W // 2, 470, 95)
    y = 610
    y = block(d, y, m[0], lang, int(80 * sc), (255, 255, 255, 255))
    d = full if 'b' in parts else dn
    y = block(d, y + 26, m[1], lang, int(56 * sc), (190, 240, 215, 255))
    y = block(d, y + 6, m[2], lang, int(48 * sc), (220, 235, 235, 255), w='Medium')
    y = block(d, y + 18, m[3], lang, int(54 * sc), (255, 255, 255, 255))
    y = block(d, y + 18, m[4], lang, int(64 * sc), (120, 235, 160, 255))
    if y > 1300 and sc > 0.6:
        return card('m', lang, parts, sc - 0.08)
    d = full if 'c' in parts else dn
    y = max(y + 40, 1360)
    pf = font('en', 88); txt = '\u2709 ' + PHONE if False else PHONE; pw = d.textlength(txt, font=pf)
    d.rounded_rectangle([(W - pw) / 2 - 50, y, (W + pw) / 2 + 50, y + 140], 70, fill=(46, 204, 113, 255))
    d.text(((W - pw) / 2, y + 12), txt, font=pf, fill=(255, 255, 255, 255))
    y = block(d, y + 175, T[lang][4], lang, 58, (255, 255, 255, 255))
    sf = font('en', 50); sw = d.textlength(SITE, font=sf)
    d.text(((W - sw) / 2, H - 160), SITE, font=sf, fill=(255, 255, 255, 255))
    return im


def endcard(lang):   # 5.12: 3 s end card for every video – "למנופאי לא מצלצלים, הודעה שולחים ✔ יחד מועדף מקבלים"
    im = Image.new('RGBA', (W, H), (6, 44, 50, 255)); d = ImageDraw.Draw(im)
    vsign(d, W // 2, 640, 130)
    y = block(d, 860, TM[lang][5], lang, 78, (255, 255, 255, 255))
    y = block(d, y + 30, TM[lang][4], lang, 66, (120, 235, 160, 255))
    pf = font('en', 84); pw = d.textlength(PHONE, font=pf)
    d.rounded_rectangle([(W - pw) / 2 - 46, y + 70, (W + pw) / 2 + 46, y + 200], 65, fill=(46, 204, 113, 255))
    d.text(((W - pw) / 2, y + 80), PHONE, font=pf, fill=(255, 255, 255, 255))
    return im


def render(kind, lang, bgs, secs=30):
    os.makedirs(OUT, exist_ok=True)
    tmp = [os.path.join(OUT, '_card-%s-%s-%s.png' % (kind, lang, p)) for p in 'abc']
    for p, f in zip('abc', tmp): card(kind, lang, p).save(f)
    out = os.path.join(OUT, 'sv30-%s-%s.mp4' % (kind, lang))
    music = os.path.join(ROOT, 'assets', 'music', 'calm80s1.mp3' if kind == 'm' else 'synth80s%d.mp3' % (1 + (LANGS.index(lang) + {'c': 0, 't': 1, 'h': 2}[kind]) % 3))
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
    if len(sys.argv) > 1 and sys.argv[1] == 'end':   # end cards assets/outro/msg-<lang>.png
        for l in LANGS: endcard(l).convert('RGB').save(os.path.join(ROOT, 'assets', 'outro', 'msg-%s.png' % l)); print('end', l)
        sys.exit(0)
    kinds = [sys.argv[1]] if len(sys.argv) > 1 else ['c', 't', 'h', 'm']
    langs = [sys.argv[2]] if len(sys.argv) > 2 else LANGS
    bgs = sorted(f for f in os.listdir(os.path.join(ROOT, 'assets', 'cities')) if f.startswith('ai4-bama'))
    for k in kinds:
        for l in langs:
            i = LANGS.index(l) * 3 + {'c': 0, 't': 7, 'h': 4, 'm': 10}[k]
            print(render(k, l, [os.path.join(ROOT, 'assets', 'cities', bgs[(i + j) % len(bgs)]) for j in range(3)]))
