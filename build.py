#!/usr/bin/env python3
"""index.html 안의 데이터 블록을 data/lessons.json 으로 다시 채웁니다.

  python3 build.py

lessons.json 을 고친 뒤 이 스크립트를 한 번 돌리면, index.html 하나만 열어도
(인터넷·서버 없이) 같은 화면이 나옵니다. GitHub/Vercel 에 올릴 때도 이 파일
그대로 쓰면 되고, 서버에서는 data/lessons.json 을 먼저 읽습니다.
"""
import json, pathlib, re

HERE = pathlib.Path(__file__).parent
data = json.loads((HERE / "data" / "lessons.json").read_text(encoding="utf-8"))
payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

html = (HERE / "index.html").read_text(encoding="utf-8")
pattern = re.compile(r'(<script type="application/json" id="data-fallback">)(.*?)(</script>)', re.S)
if not pattern.search(html):
    raise SystemExit("data-fallback 블록을 찾지 못했습니다.")
html = pattern.sub(lambda m: m.group(1) + payload + m.group(3), html, count=1)
(HERE / "index.html").write_text(html, encoding="utf-8")

sessions = data["sessions"]
prompts = sum(1 for s in sessions for st in s["steps"] for b in st["blocks"] if b["type"] == "prompt")
checks = sum(1 for s in sessions for st in s["steps"] for b in st["blocks"] if b["type"] == "check")
widgets = sum(1 for s in sessions for st in s["steps"] for b in st["blocks"] if b["type"] == "widget")
print("OK  %d강 · 프롬프트 %d개 · 체크리스트 %d개 · 위젯 %d개 · %.1f KB" % (
    len(sessions), prompts, checks, widgets, len(html.encode("utf-8")) / 1024))
