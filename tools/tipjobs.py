# 29.11 Tal: daily tip -> video in 8 languages. Reads public Drive JSON written by Apps Script tipPub (free Google translation).
import json, random, sys, os, urllib.request
sys.path.insert(0, '.')
import remix
FID = '1X9KGK1-vDju81W5dQl7bkBbqtIctalj5'
N = int(sys.argv[1]) if len(sys.argv) > 1 else 2
data = json.loads(urllib.request.urlopen(urllib.request.Request('https://drive.google.com/uc?export=download&id=' + FID, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read())
done = set(open('state/tips_done.txt').read().split())
V = {'he': 'he-IL-AvriNeural'}; V.update({k: v[2] for k, v in remix.OTHER.items()})
HOOK = {'he': 'טיפ יומי לעבודה בגובה', 'en': 'Daily work-at-height tip', 'ru': 'Совет дня: работа на высоте', 'fr': 'Conseil du jour : travail en hauteur',
        'ar': 'نصيحة اليوم للعمل على ارتفاع', 'hi': 'आज की सलाह: ऊँचाई पर काम', 'si': 'අද දින උපදෙස: උස වැඩ', 'am': 'የዕለቱ ምክር: በከፍታ ላይ ሥራ'}
BRAND = {'he': 'אופק את טל מנופים – הדרכות עבודה בגובה.', 'en': 'Ofek et Tal Cranes – work at height training.', 'ru': 'Офек и Таль, краны – обучение работе на высоте.',
         'fr': 'Ofek et Tal Grues – formation travail en hauteur.', 'ar': 'أوفيك وطال للرافعات – تدريب العمل على ارتفاع.', 'hi': 'ओफ़ेक एट ताल क्रेन्स – ऊँचाई पर काम का प्रशिक्षण।',
         'si': 'ඔෆෙක් ඇට් ටාල් ක්‍රේන්ස් – උස වැඩ පුහුණුව.', 'am': 'ኦፌክ ኤት ታል ክሬንስ – በከፍታ ላይ የሥራ ስልጠና።'}
def split(t):
    p = [x.strip() for x in t.replace('–', ',').split(',') if x.strip()]
    out, cur = [], ''
    for x in p:
        cur = (cur + ', ' + x) if cur else x
        if len(cur) > 45: out.append(cur); cur = ''
    if cur: out.append(cur)
    return out[:4]

# 29.11 Tal: picture must match the text, and rotate – never the same photo again and again
POOL = [x.strip() for x in open('state/photo_pool.txt') if x.strip()]
try: USED = json.load(open('state/tip_photos.json'))
except Exception: USED = {}
TAGS = json.load(open('state/photo_tags.json', encoding='utf-8'))   # 29.11: tagged by looking at each photo (file names lie)
KW = [(r'סולם|סולמות', 'ladder'), (r'רתמ|חגור|בולם|נפילה|ציוד|קסד|נעל|כפפ', 'harness'), (r'עיגון|עוגן|טבעת', 'anchor'),
      (r'מטף|מטפים|כיבוי|אש|שריפ|מתז|גלגלון', 'fire'), (r'חשמל|מתח|כבל', 'power'), (r'סל|במה|במת|פלטפורמ|מספרי', 'platform'),
      (r'מנוף|מנופ|הרמה|עומס|מטען|הנפה|תמיכ|רגלי', 'crane'), (r'הדרכ|אישור|הסמכ|תעוד|קורס|מדריך', 'course'), (r'עץ|עצים|גיזום|דקל', 'tree'),
      (r'איתות|סימני יד|אתת|מכוון|משגיח', 'signal'), (r'קרקע|שיפוע|פילוס|שטח|יציב|משטח', 'ground')]
import re
def pick(text, seed, title=''):
    # title categories first (the subject), then the rest of the text; least-used photo first inside each
    order = []
    for src in (title, text):
        for he, en in KW:
            if re.search(he, src) and en not in order: order.append(en)
    out = []
    for cat in order:
        c = [p for p in TAGS[cat] if p not in out]
        c.sort(key=lambda p: (USED.get(p, 0), random.Random(seed + p).random()))
        out += c[:2 - len(out)]
        if len(out) >= 2: break
    if len(out) < 2:
        c = [p for p in TAGS['crane'] + TAGS['platform'] if p not in out]
        c.sort(key=lambda p: (USED.get(p, 0), random.Random(seed + p).random())); out += c[:2 - len(out)]
    for p in out: USED[p] = USED.get(p, 0) + 1
    return out
def bgs_local(b): return []   # photos are fetched by fetch_photos.py from 'photos'
made = []
for tip in sorted(data, key=lambda x: x['date'], reverse=True):
    if tip['id'] in done or len(made) >= N * 8: continue
    bgs = pick(tip['t']['he'][0] + ' ' + tip['t']['he'][1], tip['id'], tip['t']['he'][0])
    for l, (title, body) in tip['t'].items():
        if l not in V: continue
        jid = tip['id'] if l == 'he' else '%s-%s' % (l, tip['id'])
        lines = [HOOK[l] + ': ' + title] + split(body) + [BRAND[l]]
        job = {'id': jid, 'title': title, 'lines': lines, 'photos': [remix.U + b + '.jpg' for b in bgs], 'lang': l, 'voice': V[l], 'rate': '-4%', 'presenter': True,
               'kind': 'tip', 'calm': True, 'hook': HOOK[l], 'maxlines': 8}
        json.dump(job, open('jobs/%s.json' % jid, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); made.append('jobs/%s.json' % jid)
    done.add(tip['id'])
open('state/tips_done.txt', 'w').write('\n'.join(sorted(done)) + '\n')
json.dump(USED, open('state/tip_photos.json', 'w'), indent=0)
open('tipjobs.txt', 'w').write('\n'.join(made) + ('\n' if made else ''))
print(len(made), 'jobs')
