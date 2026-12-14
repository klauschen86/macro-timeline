#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2026-12-11 推送前双向比对：远程 calendar.json vs 本地。"""
import json, subprocess, urllib.request, base64

r = subprocess.run(["git", "credential", "fill"],
                   input="protocol=https\nhost=github.com\n\n", capture_output=True, text=True)
TOKEN = [l for l in r.stdout.splitlines() if l.startswith("password=")][0].split("=", 1)[1]
H = {"Authorization": "token " + TOKEN, "User-Agent": "bot", "Accept": "application/vnd.github+json"}

def api(url):
    return json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=60).read())

c = api("https://api.github.com/repos/klauschen86/macro-timeline/commits/main")
print("remote HEAD:", c["sha"][:10], c["commit"]["message"][:60])
tree = api("https://api.github.com/repos/klauschen86/macro-timeline/git/trees/" + c["commit"]["tree"]["sha"] + "?recursive=1")
blob = [t for t in tree["tree"] if t["path"] == "data/calendar.json"][0]
raw = api("https://api.github.com/repos/klauschen86/macro-timeline/git/blobs/" + blob["sha"])
remote_cal = json.loads(base64.b64decode(raw["content"]).decode("utf-8"))
remote_ev = {e["id"]: e for e in remote_cal["events"]}
local_cal = json.load(open("data/calendar.json", encoding="utf-8"))
local_ev = {e["id"]: e for e in local_cal["events"]}
print("remote events:", len(remote_ev), "| local events:", len(local_ev))
ro = set(remote_ev) - set(local_ev)
lo = set(local_ev) - set(remote_ev)
print("remote-only ids:", sorted(ro)[:10])
print("local-only ids:", sorted(lo)[:10])
diffs = []
for i in set(remote_ev) & set(local_ev):
    a, b = remote_ev[i], local_ev[i]
    for k in ("actual", "forecast", "previous", "status", "release_date"):
        if a.get(k) != b.get(k):
            diffs.append((i, k, a.get(k), b.get(k)))
print("field diffs:", len(diffs))
for d in diffs[:20]:
    print("  ", d)
