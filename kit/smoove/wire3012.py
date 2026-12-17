"""30.12: מחבר מפתחות לאוטומציות המשוכפלות 281983 (אישור) ו-281984 (תזכורות). שומר בלבד, לא מפעיל."""
import json, sb, bpmn_tool as b
K = json.load(open('keys3012.json'))
L = lambda bid: K[bid]['lists']['וובינר חצי מליון לכל ילד 30/12/26']
NAMES = {'281983': 'אישור הרשמה מיידי — וובינר 30.12', '281984': 'וובינר 30.12 — תזכורות (מתוזמן לרשימה)'}
p, bd, st, nm, al = b.get('281983'); assert st == 'Draft', st
for n in bd['nodes']:
    k, d = n['nodeKey'], n['nodeData']
    if k == 'list,t-added': d['listKey'] = L('281983'); d['applyOn'] = 'new'
    elif k == 'email,a-send': d['emailKey'] = K['281983']['mails']['55929155']
    elif k == 'whatsapp,a-send': d['omnichannelMessageKey'] = 'oqa4ddfgqmwbskg'
print('281983', b.save('281983', bd, NAMES['281983'])[:2])
M = K['281984']['mails']
SCHED = {'2026-12-14T20:30:00': ('2026-12-29T20:30:00', M['55929158']),   # מחר בערב
         '2026-12-15T10:00:00': ('2026-12-30T10:00:00', M['55929159']),   # נפגשות הערב
         '2026-12-15T20:00:00': ('2026-12-30T20:00:00', M['55929160']),   # עוד חצי שעה
         '2026-12-15T20:25:00': ('2026-12-30T20:25:00', 'oxa4ddfgqmwbzkg')}  # ווטסאפ 5 דקות
p, bd, st, nm, al = b.get('281984'); assert st == 'Draft', st
src = {n['nodeId'].split('_')[-1]: n['nodeData'].get('scheduledDate') for n in b.get('279949')[1]['nodes']}
ids = {n['nodeId']: n for n in bd['nodes']}
for c in bd['connections']:
    t = ids[c['nodeSourceId']]; a = ids[c['nodeTargetId']]
    new, key = SCHED[src[t['nodeId'].split('_')[-1]]]
    t['nodeData']['scheduledDate'] = new; t['nodeData']['listKey'] = L('281984')
    a['nodeData']['emailKey' if a['nodeKey'].startswith('email') else 'omnichannelMessageKey'] = key
print('281984', b.save('281984', bd, NAMES['281984'])[:2])
for i in ('281983', '281984'): sb.dump(i)
