#!/usr/bin/env python3
"""스레드·인스타그램 장기 토큰(60일) 갱신. 새 토큰을 표준 출력 한 줄로만 낸다(GitHub Actions 가 받아 Secret 에 저장).

  THREADS_ACCESS_TOKEN=... python3 sns/sns_refresh_token.py threads
  INSTAGRAM_ACCESS_TOKEN=... python3 sns/sns_refresh_token.py instagram

토큰이 24시간 이상 지났고 아직 만료되지 않았을 때만 갱신된다. 만료되면 SNS_AUTOPOST.md 1번대로 새로 발급한다.
"""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

CONF = {
    "threads": ("THREADS_ACCESS_TOKEN", "https://graph.threads.net/refresh_access_token", "th_refresh_token"),
    "instagram": ("INSTAGRAM_ACCESS_TOKEN", "https://graph.instagram.com/refresh_access_token", "ig_refresh_token"),
}

if len(sys.argv) != 2 or sys.argv[1] not in CONF:
    sys.exit("사용법: sns_refresh_token.py threads|instagram")
env, base, grant = CONF[sys.argv[1]]
token = os.environ.get(env, "")
if not token:
    sys.exit(f"{env} 이 없음")
url = base + "?" + urllib.parse.urlencode({"grant_type": grant, "access_token": token})
try:
    with urllib.request.urlopen(url, timeout=30) as r:
        data = json.load(r)
except urllib.error.HTTPError as exc:
    sys.exit(f"토큰 갱신 실패 {exc.code}: {exc.read().decode(errors='replace')}")
new = data.get("access_token")
if not new:
    sys.exit(f"응답에 토큰 없음: { {k: v for k, v in data.items() if k != 'access_token'} }")
print(f"{sys.argv[1]} 새 토큰 유효 기간: 약 {int(data.get('expires_in', 0)) // 86400}일", file=sys.stderr)
print(new)
