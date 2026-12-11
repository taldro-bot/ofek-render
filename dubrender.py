"""Render Hebrew jobs whose Soniox dub is ready (engine writes a public Drive manifest). Prints ids rendered-ready."""
import json, os, sys, urllib.request
MAN = os.environ.get('DUB_MANIFEST', '')
done = set(open('state/dubbed.txt').read().split()) if os.path.exists('state/dubbed.txt') else set()
# 11.12: ids whose dubbed audio is broken – skipped so one bad file doesn't fail every run
done |= set(open('state/dub_bad.txt').read().split()) if os.path.exists('state/dub_bad.txt') else set()
pend = [x for x in open('state/pending.txt').read().split() if x not in done] if os.path.exists('state/pending.txt') else []
# 4.12: non-Hebrew typewriter jobs (e.g. English parasha) use a free edge-tts voice – ready without Soniox
edge = [x for x in open('state/pending_edge.txt').read().split() if x not in done] if os.path.exists('state/pending_edge.txt') else []
for jid in edge:
    if os.path.exists('jobs/%s.json' % jid): print(jid)
if not MAN or not pend: sys.exit(0)
man = json.loads(urllib.request.urlopen(urllib.request.Request('https://drive.google.com/uc?export=download&id=' + MAN, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read() or b'{}')
n = 0
for jid in pend:   # 21.11: take the first MAXN that are dubbed (not just the first MAXN in the list)
    if jid not in man or not os.path.exists('jobs/%s.json' % jid): continue
    if n >= int(os.environ.get('MAXN', '8')): break
    n += 1
    p = 'jobs/%s.json' % jid; j = json.load(open(p))
    j['audio_url'] = 'https://drive.google.com/uc?export=download&id=' + man[jid]['a']; j['dub_voice'] = man[jid]['v']
    try:   # 11.12: check the dubbed audio is a real audio file before rendering (a broken one used to fail every run)
        hd = urllib.request.urlopen(urllib.request.Request(j['audio_url'], headers={'User-Agent': 'Mozilla/5.0', 'Range': 'bytes=0-15'}), timeout=60).read(16)
        ok = hd[:3] == b'ID3' or (len(hd) > 1 and hd[0] == 0xFF and (hd[1] & 0xE0) == 0xE0) or hd[:4] in (b'RIFF', b'OggS', b'fLaC') or hd[4:8] == b'ftyp'
    except Exception: ok = False
    if not ok: n -= 1; sys.stderr.write('skip broken audio ' + jid + '\n'); continue
    if man[jid].get('a2'): j['answer_url'] = 'https://drive.google.com/uc?export=download&id=' + man[jid]['a2']
    elif j.get('quizvid'): n -= 1; continue   # quiz needs both voices
    json.dump(j, open(p, 'w'), ensure_ascii=False, indent=1)
    print(jid)
