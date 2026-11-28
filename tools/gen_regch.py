# 29.11 Tal: every regulation chapter as its own video, every language. ids: regsNN / <lang>-regsNN
import json, random, sys, os
sys.path.insert(0, '.')
from kinds import REGS, REGS_AR
from regs_t import REGS_T
import remix
V = {'he': 'he-IL-AvriNeural'}
V.update({k: v[2] for k, v in remix.OTHER.items()})
SAFE = ['working-at-height-safety-equipment-checklist', 'cherry-picker-crane-rental-guide', 'aerial-work-platform-rental-petah-tikva']
pools = {'he': REGS, 'ar': REGS_AR}; pools.update(REGS_T)
out = []
for lang, pool in pools.items():
    for i, (title, lines) in enumerate(pool, 1):
        r = random.Random(lang + str(i))
        ph = [remix.U + p + '.jpg' for p in r.sample(remix.FIELD, 2)]
        ph = ['assets/cities/' + r.choice(remix.CITYIMG), remix.U + SAFE[i % 3] + '.jpg'] + ph
        jid = 'regs%02d' % i if lang == 'he' else '%s-regs%02d' % (lang, i)
        job = {'id': jid, 'title': title, 'lines': list(lines), 'photos': ph, 'lang': lang, 'voice': V[lang], 'rate': '+0%', 'presenter': True, 'kind': 'regs'}
        json.dump(job, open('jobs/%s.json' % jid, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); out.append('jobs/%s.json' % jid)
print(len(out)); open('/tmp/regch.txt', 'w').write('\n'.join(out))
