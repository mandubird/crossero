# -*- coding: utf-8 -*-
"""어린양 칭찬 스티커 12종(6종류 × 2). build_stickers.py가 그림·PDF·PNG·페이지를 만든다.
(id, 종류 키, 스티커 글자, 그림 함수) — 글자는 아이가 한눈에 읽게 9글자 이하."""
import lamb_art as L

CATS = {  # 키: (이름, 바탕색, 띠 색, 언제 주나)
    "praise": ("칭찬", "#fff3c2", "#d99400", "잘한 일이 있을 때 언제든"),
    "pray": ("기도", "#ebe3fb", "#8566cf", "기도 시간에 함께했을 때"),
    "word": ("말씀", "#dcefff", "#2f86d6", "말씀을 배우고 퍼즐·암송을 마쳤을 때"),
    "join": ("참여", "#e6f4d2", "#6fa531", "손 들고 대답하고 찬양했을 때"),
    "love": ("사랑", "#ffe2e8", "#e0517a", "친구를 아끼고 나눴을 때"),
    "here": ("출석", "#ffe9d2", "#e9792b", "예배에 온 날, 새친구가 온 날"),
}


def art(n):
    """스티커 번호 → 어린양 그림(머리 가운데 (0,0) 기준 SVG)."""
    if n == 1:   # 참 잘했어요: 꽃 도장을 두 손으로
        return L.lamb("front", "happy", "open", front=L.badge(0, 50, 20), paws=[(-19, 52), (19, 52)]) + L.sparkle(-46, -30, 7) + L.dashes(40, -36)
    if n == 2:   # 최고예요: 별을 번쩍
        return L.lamb("raise", "happy", "open", front=L.star(52, -22, 16)) + L.sparkle(-44, -34, 7) + L.sparkle(28, -50, 5)
    if n == 3:   # 기도했어요: 눈 감고 두 손 모아
        return L.rays(0, -10, 52, 62) + L.lamb("pray", "closed", "smile")
    if n == 4:   # 아멘!: 기도 끝, 활짝 만세
        return L.lamb("up", "happy", "open") + L.heart(-30, -50, 0.62) + L.heart(32, -52, 0.5, fill="#ff8fa8")
    if n == 5:   # 말씀을 배웠어요: 성경을 펼쳐 들고
        return L.lamb("front", "open", "smile", front=L.bible(0, 52, 46), paws=[(-23, 56), (23, 56)]) + L.sparkle(42, -38, 6)
    if n == 6:   # 성경 퍼즐 완성!: 십자가로세로 퍼즐판
        return L.lamb("front", "happy", "open", front=L.puzzle_grid(0, 54, 11), paws=[(-22, 58), (22, 58)]) + L.dashes(40, -36) + L.sparkle(-44, -32, 7)
    if n == 7:   # 발표했어요: 손 번쩍
        return L.lamb("raise", "open", "open") + L.dashes(-44, -30, side=-1)
    if n == 8:   # 찬양했어요
        return L.lamb("down", "happy", "sing") + L.note(-42, -26, 1.15) + L.note(44, -34, 0.95, fill=L.GREEN2) + L.note(-50, 6, 0.75, fill="#f2607e")
    if n == 9:   # 친구를 사랑해요: 큰 하트를 꼭
        return L.lamb("hug", "happy", "smile", front=L.heart(0, 58, 1.45), paws=[(-14, 46), (14, 46)]) + L.heart(44, -40, 0.5, fill="#ff8fa8")
    if n == 10:  # 친구와 나눴어요: 선물을 내밀며
        return L.lamb("front", "wink", "open", front=L.gift(0, 54, 15), paws=[(-17, 58), (17, 58)]) + L.sparkle(44, -34, 6)
    if n == 11:  # 오늘도 반가워요: 손 흔들기
        return L.lamb("wave", "happy", "open", tail=-1) + L.dashes(54, -24)
    if n == 12:  # 새친구 환영해요: 깃발 흔들기
        return L.lamb("wave", "happy", "open", tail=-1, front=L.flag(41, 30, 54)) + L.sparkle(-44, -32, 6) + L.sparkle(-32, -50, 4)
    raise ValueError(n)


STICKERS = [  # (번호, 종류, 글자, 파일 이름)
    (1, "praise", "참 잘했어요!", "praise-good"),
    (2, "praise", "최고예요!", "praise-best"),
    (3, "pray", "기도했어요", "pray-prayed"),
    (4, "pray", "아멘!", "pray-amen"),
    (5, "word", "말씀을 배웠어요", "word-learned"),
    (6, "word", "성경 퍼즐 완성!", "word-puzzle"),
    (7, "join", "발표했어요!", "join-answer"),
    (8, "join", "찬양했어요", "join-sing"),
    (9, "love", "친구를 사랑해요", "love-friend"),
    (10, "love", "친구와 나눴어요", "love-share"),
    (11, "here", "오늘도 반가워요!", "here-hello"),
    (12, "here", "새친구 환영해요!", "here-welcome"),
]
