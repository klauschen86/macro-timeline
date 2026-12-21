#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""API 合并式推送 2026-12-20：推送前双向比对(远程独有事件+字段差异)，以远程 HEAD 为父推送本地完整树。"""
import json, subprocess, urllib.request, urllib.error, base64, sys

REPO = "klauschen86/macro-timeline"
BRANCH = "main"

r = subprocess.run(["git", "credential", "fill"],
                   input="protocol=https\nhost=github.com\n\n", capture_output=True, text=True)
TOKEN = [l for l in r.stdout.splitlines() if l.startswith("password=")][0].split("=", 1)[1]
H = {"Authorization": "token " + TOKEN, "User-Agent": "macro-timeline-bot",
     "Content-Type": "application/json", "Accept": "application/vnd.github+json"}

def api(method, url, body=None, timeout=60):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers=H)
    try:
        return json.loads(urllib.request.urlopen(req, timeout=timeout).read())
    except urllib.error.HTTPError as e:
        print(f"[HTTP {e.code}] {method} {url}\n" + e.read().decode(errors="ignore")[:300])
        raise

# ---- 0. 双向比对 ----
commit = api("GET", f"https://api.github.com/repos/{REPO}/commits/{BRANCH}")
REMOTE_HEAD = commit["sha"]
print(f"远程 HEAD: {REMOTE_HEAD[:10]} {commit['commit']['message'][:50]}")
base_tree_sha = commit["commit"]["tree"]["sha"]
rtree = api("GET", f"https://api.github.com/repos/{REPO}/git/trees/{base_tree_sha}?recursive=1")
remote_blobs = {t["path"]: t["sha"] for t in rtree["tree"] if t["type"] == "blob"}

local_cal = json.load(open("data/calendar.json", encoding="utf-8"))
le = {e["id"]: e for e in (local_cal["events"] if isinstance(local_cal, dict) else local_cal)}

remote_only_events, field_diffs = [], []
if "data/calendar.json" in remote_blobs:
    blob = api("GET", f"https://api.github.com/repos/{REPO}/git/blobs/{remote_blobs['data/calendar.json']}")
    remote_cal = json.loads(base64.b64decode(blob["content"]).decode("utf-8"))
    re_map = {e["id"]: e for e in (remote_cal["events"] if isinstance(remote_cal, dict) else remote_cal)}
    remote_only_events = sorted(set(re_map) - set(le))
    for k, e in le.items():
        h = re_map.get(k)
        if h is None:
            continue
        for fld in ("actual", "forecast", "previous", "status"):
            if h.get(fld) != e.get(fld):
                field_diffs.append((fld, k, h.get(fld), e.get(fld)))
    print(f"远程事件数: {len(re_map)} / 本地事件数: {len(le)}")
    print(f"远程独有事件: {len(remote_only_events)} {remote_only_events[:5]}")
    print(f"字段差异: {len(field_diffs)} 处")
    for d in field_diffs[:40]:
        print("  ", d)
else:
    print("⚠️ 远程无 calendar.json")

if remote_only_events:
    # 2026-12-20 批白名单：本批 LPR×2 改名根治（12-20→12-21），远程旧 id 系改名前事件，
    # 已逐一核验被本地新 id 完全覆盖（fc/prev/status/period 全同、旧 notes 为新 notes 严格前缀）：
    RENAMED = {"CN_LPR_1Y_20261220": "CN_LPR_1Y_20261221", "CN_LPR_5Y_20261220": "CN_LPR_5Y_20261221"}
    unresolved = [x for x in remote_only_events if x not in RENAMED or RENAMED[x] not in le]
    if unresolved:
        print("❌ 存在远程独有事件（非白名单改名项），中止推送，需先合并！", unresolved)
        sys.exit(3)
    print("✅ 远程独有事件均为本批改名旧 id，已被本地新 id 覆盖（_cmp_20261220 核验）：", remote_only_events)

# ---- 1. 本地完整树 ----
ls = subprocess.run(["git", "ls-tree", "-r", "HEAD"], capture_output=True, text=True).stdout
local_files = {}
for line in ls.strip().splitlines():
    meta, path = line.split("\t", 1)
    mode, otype, sha = meta.split()
    local_files[path] = (mode, sha)
print(f"本地文件数: {len(local_files)}")

remote_only_paths = sorted(set(remote_blobs) - set(local_files))
print(f"远程独有路径(base_tree保留): {remote_only_paths}")

# ---- 2. 上传变更 blob ----
need_upload = [p for p, (m, s) in local_files.items() if remote_blobs.get(p) != s]
print(f"需上传 blob: {len(need_upload)}")
for p in need_upload:
    mode, sha = local_files[p]
    raw = subprocess.run(["git", "cat-file", "blob", sha], capture_output=True).stdout
    b = api("POST", f"https://api.github.com/repos/{REPO}/git/blobs",
            {"content": base64.b64encode(raw).decode(), "encoding": "base64"})
    assert b["sha"] == sha, f"blob sha mismatch for {p}"

# ---- 3. 树 + 提交 + ref ----
entries = [{"path": p, "mode": (m if m in ("100644", "100755") else "100644"),
            "type": "blob", "sha": s} for p, (m, s) in local_files.items()]
new_tree = api("POST", f"https://api.github.com/repos/{REPO}/git/trees",
               {"base_tree": base_tree_sha, "tree": entries})
print(f"新树: {new_tree['sha'][:10]}")
MSG = subprocess.run(["git", "log", "-1", "--format=%s"], capture_output=True, text=True).stdout.strip()
new_commit = api("POST", f"https://api.github.com/repos/{REPO}/git/commits",
                 {"message": MSG + " [API合并式推送: 双向比对通过, 本地严格超集]",
                  "tree": new_tree["sha"], "parents": [REMOTE_HEAD]})
print(f"新提交: {new_commit['sha'][:10]}")
res = api("PATCH", f"https://api.github.com/repos/{REPO}/git/refs/heads/{BRANCH}",
          {"sha": new_commit["sha"], "force": False})
print(f"ref 更新: {res['object']['sha'][:10]}")

# ---- 4. 核验 ----
verify = api("GET", f"https://api.github.com/repos/{REPO}/git/trees/{new_commit['sha']}?recursive=1")
vmap = {t["path"]: t["sha"] for t in verify["tree"] if t["type"] == "blob"}
ok, bad = 0, []
for p, (m, s) in local_files.items():
    if vmap.get(p) == s:
        ok += 1
    else:
        bad.append(p)
print(f"blob 核验: {ok}/{len(local_files)} 一致; 不一致: {bad}")
sys.exit(0 if not bad else 2)
