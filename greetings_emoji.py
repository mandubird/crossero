# -*- coding: utf-8 -*-
"""인사말 문구 끝에 붙이는 이모티콘 고르기 (/greetings/ '이모티콘 사용' 설정). build_greetings.py 가 쓴다.

규칙
- 붙이는 자리: 문장 끝(. ! ?). 1~2문장 문구는 마지막 문장만, 3문장 이상은 첫 문장과 마지막 문장.
- '.' 로 끝나는 문장은 마침표 대신 이모티콘(…받으세요🙏), '!' '?' 는 그 뒤에 붙인다(…보자!🤗).
- 문장 낱말(RULES, 위에서부터 먼저 맞는 것) → 말투(p 정중 / w 친근 / m 마음 / f 재치)별 이모티콘.
  목사님께 보내는 문구와 정중한 문구는 차분한 것만(UP_OK), 신앙 문구는 FAITH_OK 안에서 고른다.
- 한 문구 안에서 같은 이모티콘은 두 번 쓰지 않는다.
- 아이폰·안드로이드·카카오톡에서 다 보이는 표준 유니코드 이모티콘만 쓴다.
  한국에서 다르게 읽히는 것(🙂 비꼬는 느낌, 😏, 🧧·🎍 중국·일본 설 장식, 👌)은 쓰지 않는다.
- 어색한 문구는 FIX 에 문구 첫머리 → [자리별 이모티콘] 으로 직접 정한다.

화면: <span class="gr-e" data-e="🙏" data-p=".">.</span> — 설정이 '사용'이면 greet.js 가 글자를 바꾼다(복사도 보이는 그대로)."""
import re

from build_dictionary import esc

ALL = {"p", "w", "m", "f"}
RULES = [
    (r"사랑해|사랑합니다|사랑해요", {"*": "❤️"}),
    (r"양껏|양처럼|양털|양띠|양 한 마리", {"*": "🐑"}),
    (r"교회에", {"*": "⛪"}),
    (r"기도|주님|하나님|예배|목자|은혜|평강|섬겨|말씀", {"*": "🙏"}),
    (r"월급|통장", {"*": "💰"}),
    (r"달력", {"*": "📅"}),
    (r"잠 푹|푹 자", {"*": "😴"}),
    (r"잘해 봐요|잘해 봅시다|잘해 보자", {"*": "💪"}),
    (r"야근", {"*": "😂"}),
    (r"다이어트|맛있", {"*": "😋"}),
    (r"해돋이|아침", {"*": "🌅"}),
    (r"선물|포장|유효기간", {"*": "🎁"}),
    (r"데이트", {"*": "😍"}),
    (r"송년회|얼굴|보자|만나|모여|찾아뵐|찾아갈", {"p": "😊", "*": "🤗"}),
    (r"추운|추워|감기|따뜻|포근", {"*": "🧣"}),
    (r"푹 쉬|쉬세요|쉬시길|쉼을", {"*": "😌"}),
    (r"건강", {"f": "💪", "*": "🍀"}),
    (r"응원", {"*": "📣"}),
    (r"빛날|대단|잘했", {"*": "✨"}),
    (r"성장|보답|결실|열매|이루", {"p": "🌱", "*": "✨"}),
    (r"웃|행복|즐겁|기쁨", {"p": "😊", "m": "😊", "w": "😄", "f": "😆"}),
    (r"고마|감사", {"p": "🙏", "w": "🥰", "m": "💛", "f": "😊"}),
    (r"잘 부탁", {"*": "😊"}),
    (r"연말|12월|성탄", {"*": "🎄"}),
    (r"복 많이|새해|2027", {"p": "✨", "*": "🎉"}),
    (r"바랍니다|기원", {"*": "🍀"}),
]
FALLBACK = {"p": ["😊", "✨"], "w": ["😊", "✨"], "m": ["💛", "😊"], "f": ["😆", "🎉"]}
# 정중한 문구·목사님께 쓰는 이모티콘
UP_OK = {"🙏", "😊", "✨", "🍀", "🌱", "🌅", "🧣", "🎄", "💛", "🐑", "🕊️", "⛪", "❤️", "📅"}
# 신앙 문구에 쓰는 이모티콘 (🙏 가 이미 쓰였으면 🕊️)
FAITH_OK = UP_OK | {"🎉", "😄", "🥰", "🤗", "😌", "💪"}
FAITH_ALT = {"🙏": "🕊️"}

# 문구 첫머리 → 자리별 이모티콘 (자동 고르기가 어색할 때)
FIX = {
    "올 한 해 내 편이 되어 줘서": ["💛", "💑"],
    "새해 인사가 늦었지?": ["😅", "🎉"],
    "한 해 동안 같이 일하면서": ["🥰", "😊"],
    "양 한 마리도 놓치지": ["🐑"],
}

SENT = re.compile(r"[^.!?]*?[.!?]+(?=\s|$)|[^.!?]+$")


def sentences(text):
    out = [s for s in SENT.findall(text) if s.strip()]
    assert "".join(out) == text, text
    return out


def slots(n):
    return [n - 1] if n <= 2 else [0, n - 1]


def _choices(sent, reg):
    """문장 끝에 가까운 낱말의 이모티콘부터 (같은 자리면 RULES 순서)"""
    hits = []
    for order, (pat, mp) in enumerate(RULES):
        ends = [x.end() for x in re.finditer(pat, sent)]
        if ends:
            hits.append((-max(ends), order, mp.get(reg, mp.get("*"))))
    for _, _, e in sorted(hits):
        yield e


def pick(m):
    """문구 하나 → {문장 번호: 이모티콘}"""
    text, to = m["text"], set(m["to"])
    reg = "p" if (m["tone"] == "p" or "pastor" in to) else m["tone"]
    ok = UP_OK if reg == "p" else (FAITH_OK if m["faith"] else None)
    ss = sentences(text)
    pos = slots(len(ss))
    for k, v in FIX.items():
        if text.startswith(k):
            return dict(zip(pos, v))
    used, out = set(), {}
    for i in pos:
        got = None
        for e in list(_choices(ss[i], reg)) + FALLBACK[reg]:
            if e in used and m["faith"]:
                e = FAITH_ALT.get(e, e)
            if e in used or (ok and e not in ok):
                continue
            got = e
            break
        got = got or "✨"
        used.add(got)
        out[i] = got
    return out


def text_html(m):
    """카드 본문 HTML: 이름 자리 <mark>, 문장 끝 이모티콘 자리 <span class="gr-e">"""
    em = pick(m)
    parts = []
    for i, s in enumerate(sentences(m["text"])):
        body = s.rstrip()
        tail = s[len(body):]
        if i in em:
            p = re.search(r"[.!?]+$", body)
            punct = p.group(0) if p else ""
            body = body[:len(body) - len(punct)]
            h = esc(body).replace("○○", "<mark>○○</mark>") + f'<span class="gr-e" data-e="{em[i]}" data-p="{esc(punct)}">{esc(punct)}</span>'
        else:
            h = esc(body).replace("○○", "<mark>○○</mark>")
        parts.append(h + esc(tail))
    return "".join(parts)


def with_emoji(m):
    """화면 '사용'일 때 복사되는 글자 (검사·미리보기용)"""
    em = pick(m)
    out = []
    for i, s in enumerate(sentences(m["text"])):
        body = s.rstrip()
        tail = s[len(body):]
        if i in em:
            p = re.search(r"[.!?]+$", body)
            punct = p.group(0) if p else ""
            body = body[:len(body) - len(punct)] + ("" if punct == "." else punct) + em[i]
        out.append(body + tail)
    return "".join(out)
