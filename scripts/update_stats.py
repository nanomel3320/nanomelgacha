"""index.html に載っている曲の YouTube 再生数・高評価数を取り直して stats.json に書く。
取得元は Return YouTube Dislike API（ゲーム内の数値と同じ）。取れなかった曲は前回の値を残す。"""
import json, re, time, urllib.request, datetime, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
html = (ROOT / "index.html").read_text(encoding="utf-8")
block = html[html.index("const SONGS=["): html.index("\n];", html.index("const SONGS=["))]
ids = list(dict.fromkeys(re.findall(r'yt:"([\w-]{11})"', block)))

out_path = ROOT / "stats.json"
old = {}
if out_path.exists():
    try:
        old = json.loads(out_path.read_text(encoding="utf-8")).get("data", {})
    except Exception:
        old = {}

today = (datetime.datetime.utcnow() + datetime.timedelta(hours=9)).strftime("%Y-%m-%d")
data, ok, ng = {}, 0, 0
for vid in ids:
    got = None
    for wait in (0, 5, 20):
        time.sleep(wait or 0.6)
        try:
            req = urllib.request.Request(f"https://returnyoutubedislikeapi.com/votes?videoId={vid}",
                                         headers={"User-Agent": "vocagacha-stats/1.0"})
            with urllib.request.urlopen(req, timeout=20) as r:
                j = json.loads(r.read().decode("utf-8"))
            if j.get("viewCount"):
                got = [int(j["viewCount"]), int(j.get("likes") or 0), today]
            break
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503):
                continue
            break
        except Exception:
            continue
    if got:
        data[vid] = got; ok += 1
    elif vid in old:
        data[vid] = old[vid]; ng += 1
    else:
        ng += 1

out_path.write_text(json.dumps({"updated": today, "data": data}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print(f"取得 {ok}曲 / 取得できず {ng}曲（前回の値を維持）/ 全{len(ids)}曲")
