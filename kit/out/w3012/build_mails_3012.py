#!/usr/bin/env python3
"""30.12: 6 מיילי הנרשמות משוכפלים מ-15.12 (55824444-50): רביעי 30.12 20:30, בלי 'שידור חי'.
יובש: מדפיס. --apply: טיוטות בסמוב (toListsById=רשימת 30.12, נשלח רק דרך אוטומציה) → mails3012.json."""
import sys, os, re, json, html, urllib.request, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__))
LIST = json.load(open(os.path.join(HERE, '..', '..', 'smoove', 'lists3012.json')))['reg']
def fix_friend(b):
    def f(m):
        t = urllib.parse.unquote(html.unescape(m.group(1)))
        t2 = t.replace('ביום שלישי 15.12', 'ביום רביעי 30.12').replace('w1512-friend', 'w3012-friend'); assert t2 != t
        return 'send?text=' + urllib.parse.quote(t2, safe='')
    return re.subn(r'send\?text=([^"\'&]+)', f, b)
R = {55824444: 'איזה כיף! המקום שלך בהדרכה שמור 🎉', 55824445: 'למה בעצם אני עושה את זה',
     55824446: 'המספר שמשנה את כל התמונה', 55824447: 'מחר בערב אנחנו נפגשות',
     55824448: 'נפגשות הערב בשעה 20:30', 55824450: 'עוד חצי שעה מתחילות'}
BAD = re.compile(r'15\.12|15/12|שלישי|w1512|שידור|לייב')
out = {}
for mid, subj in R.items():
    b = open(os.path.join(HERE, 'src', f'{mid}.html')).read().strip()
    b, n = fix_friend(b) if 'send?text=' in b else (b, 0)
    b = b.replace('15.12', '30.12').replace('יום שלישי', 'יום רביעי').replace('ביום שלישי', 'ביום רביעי').replace('w1512-', 'w3012-')
    txt = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', b)))
    left = BAD.findall(txt + ' ' + urllib.parse.unquote(b)); assert not left, (mid, left)
    out[mid] = {'subject': subj, 'body': b}
    print(f'===== {mid} → {subj}\n{txt}\n')
if '--apply' in sys.argv:
    F = os.path.join(HERE, 'mails3012.json')
    if os.path.exists(F): sys.exit('כבר נוצרו: ' + F)
    key = [l.split('=', 1)[1].strip().strip('"') for l in open(os.path.expanduser('~/mama-sales/.env')) if l.startswith('SMOOVE_API_KEY=')][0]
    H = {'Authorization': key, 'User-Agent': 'curl/8.7.1', 'Content-Type': 'application/json'}
    res = {}
    for mid, m in out.items():
        r = json.load(urllib.request.urlopen(urllib.request.Request('https://rest.smoove.io/v1/Campaigns', data=json.dumps({'subject': m['subject'], 'body': m['body'], 'toListsById': [LIST]}).encode(), headers=H), timeout=30))
        res[str(mid)] = {'new_id': r.get('id'), 'subject': m['subject']}
        print('draft', mid, '→', r.get('id'), r.get('status'), m['subject'])
    json.dump(res, open(F, 'w'), ensure_ascii=False, indent=1)
