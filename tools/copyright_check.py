"""4.12 Tal: "תבדוק זכויות יוצרים כל הזמן". Runs on every push (copyright.yml); fails -> healthCloud mails Tal.
Every music file must be made by our own generators (or be public domain), every font must be OFL/Apache,
and every file under assets/music + assets/fonts must be listed in assets/LICENSES.txt.
  python3 tools/copyright_check.py"""
import os, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
LIC = os.path.join(ROOT, 'assets', 'LICENSES.txt')
OK_SOURCES = ('own:', 'public-domain:', 'ofl:', 'apache:')

lines = [l.strip() for l in open(LIC, encoding='utf-8') if l.strip() and not l.startswith('#')]
known = {}
for l in lines:
    name, _, src = l.partition(' ')
    known[name] = src.strip()

bad = []
for d in ('music', 'fonts'):
    for f in sorted(os.listdir(os.path.join(ROOT, 'assets', d))):
        if f.startswith('.') or f.upper().startswith('OFL'): continue
        k = d + '/' + f
        src = known.get(k)
        if not src: bad.append('%s – not listed in assets/LICENSES.txt (where is it from?)' % k)
        elif not src.startswith(OK_SOURCES): bad.append('%s – source "%s" is not own / public domain / free licence' % (k, src))
        elif src.startswith('own:') and not os.path.exists(os.path.join(ROOT, src[4:].strip().split()[0])):
            bad.append('%s – generator %s missing' % (k, src[4:].strip()))

if bad:
    print('COPYRIGHT CHECK FAILED:\n' + '\n'.join(' • ' + b for b in bad)); sys.exit(1)
print('copyright OK – %d files, all own / public domain / free licence' % len(known))
