"""30.12: שתי הודעות ווטסאפ שמורות (לא נשלחות) מתבניות מאושרות: ברוכה הבאה (webinar_welcome, 30/12 20:30) ו-5 דקות (webinar_5min_hadracha)."""
import sys, os, re, json, urllib.parse, html
sys.path.insert(0, os.path.expanduser('~/webinar-500k-0709/kit/smoove')); import sb, bpmn_tool as t
P = 'ctl00$BodyContentPlaceHolder$'
NAME = {"index": 1, "type": "customField", "value": "[[שם פרטי]]"}
MSGS = [("welcome 30.12 (20:30)", "22749", [NAME, {"index": 2, "type": "freeText", "value": "30/12"}, {"index": 3, "type": "freeText", "value": "20:30"}]),
        ("5min 30.12 (20:25, הדרכה)", "25183", [])]
have = {m['Name'] for m in sb.svc('GetOmnichannelMessages', {'bpmnId': '281983'})}
U = 'https://admin.smoove.io/modules/OmnichannelMessage/Whatsapp/WhatsappEdit.aspx'
for name, ref, params in MSGS:
    if name in have: print('exists', name); continue
    page = t.req(U); f = t.Form(); f.feed(page); d = dict(f.f)
    d[P + 'CampaignName$uxTextBox'] = name
    d[P + 'recipients$hGroupsAndContacts'] = 'g1197764'; d[P + 'recipients$txtGroupsAndContacts'] = 'וובינר חצי מליון לכל ילד 30/12/26'
    d[P + 'templateReferenceId$uxDropDownList'] = ref
    d[P + 'from$uxDropDownList'] = '972559963741'
    d[P + 'templateParametersJson'] = json.dumps(params, ensure_ascii=False)
    d[P + 'templatesContentsJson'] = html.unescape(re.search(r'name="ctl00\$BodyContentPlaceHolder\$templatesContentsJson"[^>]*?value="([^"]*)"', page).group(1))
    d[P + 'messageState'] = 'Saved'
    d[P + 'uxSave'] = 'שמירה'
    act = re.search(r'<form[^>]*action="([^"]*)"', page).group(1).replace('&amp;', '&')
    r = t.req(urllib.parse.urljoin(U, act), urllib.parse.urlencode(d).encode())
    st = re.search(r'messageState"[^>]*value="([^"]*)"', r)
    print('saved', name, st.group(1) if st else '')
for b in ('281983', '281984'):
    for m in sb.svc('GetOmnichannelMessages', {'bpmnId': b}):
        if '30.12' in m['Name']: print(b, m['Id'], m['Name'], '|', m['Content'].replace('\n', ' / ')[:400])
