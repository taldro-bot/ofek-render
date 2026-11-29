# 29.11 Tal: chapters too short -> 8 fuller videos (2 related chapters each), opening "תקנות עבודה בגובה"
import json, sys
sys.path.insert(0, '/tmp'); sys.path.insert(0, '.')
from kinds import REGS
from say import SAY
PAIRS = [(1, 2, 'עבודה בגובה – מה זה ומי מותר'), (9, 10, 'סולמות – כל מה שחובה לדעת'), (4, 11, 'רתמה ונקודת עיגון'),
         (5, 12, 'אדם נוסף למטה וחילוץ'), (6, 7, 'חשמל, לילה ומזג אוויר'), (8, 14, 'גגות וזריקת חפצים'),
         (13, 15, 'ציוד ובדיקה יומית'), (3, 16, 'הדרכה ואישור בתוקף')]
FIX = {'ציוד ודרכה: אופק את טל מנופים.': 'ציוד והדרכה: אופק את טל מנופים.'}
for n, (a, b, title) in enumerate(PAIRS, 1):
    la = REGS[a - 1][1][:-1] + REGS[b - 1][1][:-1]
    sa = SAY[a][:-1] + SAY[b][:-1]
    lines = ['תקנות עבודה בגובה: ' + title + '.'] + la + ['אופק את טל מנופים – הדרכות עבודה בגובה.']
    say = ['תַּקָּנוֹת עֲבוֹדָה בְּגֹבַהּ: ' + title + '.'] + sa + ['אֹפֶק אֶת טַל מְנוֹפִים – הַדְרָכוֹת עֲבוֹדָה בְּגֹבַהּ.']
    old = json.load(open('regsjobs/regs%02d.json' % a))
    job = {'id': 'regs%02d' % n, 'title': 'תקנות עבודה בגובה – ' + title, 'lines': lines, 'say': say, 'photos': old['photos'],
           'lang': 'he', 'voice': 'he-IL-AvriNeural', 'rate': '-4%', 'presenter': True, 'kind': 'regs', 'calm': True,
           'bg': 'media/dreamina/src/jlm2.jpg', 'hook': 'תקנות עבודה בגובה', 'maxlines': 20}
    json.dump(job, open('/tmp/m%02d.json' % n, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(n, len(lines))
