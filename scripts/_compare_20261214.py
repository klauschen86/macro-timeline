# -*- coding: utf-8 -*-
"""2026-12-14 推送前双向比对：远程 vs 本地 calendar.json"""
import json, subprocess, urllib.request, base64

r = subprocess.run(["git", "credential", "fill"],
                   input="protocol=https\nhost=github.com\n\n", capture_output=True, text=True)
TOKEN = [l for l in r.stdout.splitlines() if l.startswith("password=")][0].split("=", 1)[1]
H = {"Authorization": "token " + TOKEN, "User-Agent": "mt-bot", "Accept": "application/vnd.github+json"}

c = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://api.github.com/repos/klauschen86/macro-timeline/commits/main", headers=H), timeout=60).read())
print("remote HEAD:", c["sha"][:10], "|", c["commit"]["author"]["name"], c["commit"]["author"]["date"], "|", c["commit"]["message"][:50])
tree_sha = c["commit"]["tree"]["sha"]
t = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://api.github.com/repos/klauschen86/macro-timeline/git/trees/%s?recursive=1" % tree_sha, headers=H), timeout=60).read())
bmap = {x["path"]: x["sha"] for x in t["tree"] if x["type"] == "blob"}
cb = bmap.get("data/calendar.json")
raw = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://api.github.com/repos/klauschen86/macro-timeline/git/blobs/%s" % cb, headers=H), timeout=60).read())
remote_cal = json.loads(base64.b64decode(raw["content"]))
remote_events = {e["id"]: e for e in (remote_cal["events"] if isinstance(remote_cal, dict) else remote_cal)}
local = json.load(open("data/calendar.json", encoding="utf-8"))
local_events = {e["id"]: e for e in (local["events"] if isinstance(local, dict) else local)}
print("remote events:", len(remote_events), "| local events:", len(local_events))
ro = set(remote_events) - set(local_events)
lo = set(local_events) - set(remote_events)
print("远程独有:", len(ro), sorted(ro)[:10])
print("本地独有:", len(lo), sorted(lo)[:15])
diffs = []
for eid in set(remote_events) & set(local_events):
    ra, la = remote_events[eid].get("actual"), local_events[eid].get("actual")
    if ra != la:
        diffs.append((eid, ra, la))
print("actual 差异:", len(diffs))
for d in diffs[:20]:
    print("  ", d)
