"""פגישת זום להדרכה — בלי טופס הרשמה (עדי 15/12/2026: "מעכשיו נבטל את זה").

למה: ב-15.12 לחצו 377 על הקישור לזום, רק 185 מילאו את טופס ההרשמה של זום (שם+טלפון חובה)
ונכנסו כ-150. ב-25.11 אותו דבר (350 → 178). הטופס ברגע הכניסה חותך חצי.
לכן: הפגישה נוצרת בלי הרשמה, וכל הקישורים (/r/webinar-zoom*, hadracha, ווטסאפ, יומן) מפנים ל-join_url.

הרצה:  python3 zoom_meeting.py --date 2027-01-05 --time 20:30 --label "5.1"
בטוח להרצה חוזרת: שומר out/zoom-<date>.json ולא יוצר פגישה שנייה לאותו תאריך.
אחרי ההרצה: new-cycle.py --zoom <join_url>.
"""
import argparse, base64, json, os, urllib.parse, urllib.request

ap = argparse.ArgumentParser()
ap.add_argument('--date', required=True, help='YYYY-MM-DD')
ap.add_argument('--time', default='20:30')
ap.add_argument('--label', default='', help='לנושא הפגישה, למשל 5.1')
ap.add_argument('--minutes', type=int, default=120)
a = ap.parse_args()

c = json.load(open(os.path.expanduser('~/.config/zoom-s2s.json')))
auth = base64.b64encode(f"{c['client_id']}:{c['client_secret']}".encode()).decode()
q = urllib.parse.urlencode({'grant_type': 'account_credentials', 'account_id': c['account_id']})
tok = json.load(urllib.request.urlopen(urllib.request.Request(
    f'https://zoom.us/oauth/token?{q}', data=b'', headers={'Authorization': f'Basic {auth}'}), timeout=30))['access_token']
H = {'Authorization': f'Bearer {tok}', 'Content-Type': 'application/json'}


def z(m, path, body=None):
    r = urllib.request.urlopen(urllib.request.Request('https://api.zoom.us/v2' + path,
                               data=json.dumps(body).encode() if body else None, headers=H, method=m), timeout=30)
    t = r.read()
    return json.loads(t) if t else {}


F = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', f'zoom-{a.date}.json')
SETTINGS = {
    'approval_type': 2,            # 2 = בלי הרשמה. לא לשנות ל-0/1: זה מחזיר את הטופס.
    'join_before_host': False, 'waiting_room': False, 'host_video': True, 'participant_video': False,
    'mute_upon_entry': True, 'auto_recording': 'none', 'meeting_authentication': False,
}
if os.path.exists(F):
    mid = json.load(open(F))['id']
    z('PATCH', f'/meetings/{mid}', {'settings': SETTINGS})
    print('exists', mid)
else:
    m = z('POST', '/users/me/meetings', {
        'topic': f"הדרכה: חצי מיליון לכל ילד{' · ' + a.label if a.label else ''}", 'type': 2,
        'start_time': f'{a.date}T{a.time}:00', 'timezone': 'Asia/Jerusalem', 'duration': a.minutes,
        'agenda': 'איך לתת חצי מיליון לכל ילד, עם עדי סומך · אמא משקיעה', 'settings': SETTINGS})
    mid = m['id']
    print('created', mid)

m = z('GET', f'/meetings/{mid}')
assert m.get('settings', {}).get('approval_type') == 2 and not m.get('registration_url'), \
    f"⚠️ לפגישה עדיין יש הרשמה: {m.get('registration_url')}"
out = {k: m.get(k) for k in ('id', 'join_url', 'start_time')}
os.makedirs(os.path.dirname(F), exist_ok=True)
json.dump(out, open(F, 'w'))
print(json.dumps(out, ensure_ascii=False, indent=1))
print('✅ בלי טופס הרשמה. הקישור לכל ההודעות:', m['join_url'])
