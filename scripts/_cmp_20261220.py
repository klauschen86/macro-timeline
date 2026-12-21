# -*- coding: utf-8 -*-
"""_cmp_20261220.py — 比对远程旧 id LPR 事件与本地改名事件，确认严格超集"""
import json, subprocess, urllib.request, base64

r = subprocess.run(['git', 'credential', 'fill'],
                   input='protocol=https\nhost=github.com\n\n', capture_output=True, text=True)
TOKEN = [l for l in r.stdout.splitlines() if l.startswith('password=')][0].split('=', 1)[1]
H = {'Authorization': 'token ' + TOKEN, 'User-Agent': 'bot', 'Accept': 'application/vnd.github+json'}

req = urllib.request.Request('https://api.github.com/repos/klauschen86/macro-timeline/git/trees/5ca3ac5aa9?recursive=1', headers=H)
tree = json.loads(urllib.request.urlopen(req, timeout=60).read())
sha = {t['path']: t['sha'] for t in tree['tree'] if t['type'] == 'blob'}['data/calendar.json']
req2 = urllib.request.Request('https://api.github.com/repos/klauschen86/macro-timeline/git/blobs/' + sha, headers=H)
blob = json.loads(urllib.request.urlopen(req2, timeout=60).read())
remote = json.loads(base64.b64decode(blob['content']).decode('utf-8'))
re_map = {e['id']: e for e in remote['events']}
local = json.load(open('data/calendar.json', encoding='utf-8'))
le = {e['id']: e for e in local['events']}

for old, new in [('CN_LPR_1Y_20261220', 'CN_LPR_1Y_20261221'), ('CN_LPR_5Y_20261220', 'CN_LPR_5Y_20261221')]:
    o, n = re_map[old], le[new]
    print(old, '->', new)
    for fld in ('forecast', 'previous', 'status', 'release_date', 'period'):
        print('  ', fld, 'remote_old=', o.get(fld), 'local_new=', n.get(fld))
    on, nn = (o.get('notes') or ''), (n.get('notes') or '')
    print('  notes: old是new前缀=', nn.startswith(on), '| old_len=', len(on), 'new_len=', len(nn))
