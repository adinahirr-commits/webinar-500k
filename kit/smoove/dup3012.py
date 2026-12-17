"""30.12: שכפול 279948 (אישור) ו-279949 (תזכורות) לטיוטות חדשות. לא מפעיל."""
import sys, os, re, json, urllib.parse
import sb, bpmn_tool as bt
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'auto3012.json')
res = json.load(open(F)) if os.path.exists(F) else {}
P = 'ctl00$BodyContentPlaceHolder$'
for src in ('279948', '279949'):
    if src in res: print('exists', src, res[src]); continue
    page = sb._req(bt.url(src)); f = bt.Form(); f.feed(page)
    fields = [(n, v) for n, v in f.f if n != P + 'bpmnIsUnsaved'] + [(P + 'bpmnIsUnsaved', 'false'), (P + 'bpmnDuplicate', 'שכפול')]
    r = sb._req(bt.url(src), urllib.parse.urlencode(fields).encode())
    m = re.findall(r'BpmnEdit\.aspx\?iid=(\d+)', r)
    new = sorted({x for x in m if x != src}, key=int)
    print(src, '→ candidates', new[-5:])
    res[src] = new[-1] if new else None
json.dump(res, open(F, 'w')); print(res)
