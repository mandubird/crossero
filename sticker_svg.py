# -*- coding: utf-8 -*-
"""스티커 한 장(원형) SVG. 200×200 단위 = 실제 크기는 쓰는 곳에서 정한다(40mm 등)."""
import lamb_art as L
import stickers_data as D

FONT = "Pretendard, 'Apple SD Gothic Neo', 'Malgun Gothic', sans-serif"


def sticker_inner(n, text=True, edge=True):
    num, cat, label, _ = D.STICKERS[n - 1]
    _, bg, band, _ = D.CATS[cat]
    out = []
    if edge:
        out.append('<circle cx="100" cy="100" r="99.5" fill="#fff"/>')
    out.append(f'<circle cx="100" cy="100" r="93" fill="{bg}" stroke="{L.INK}" stroke-width="3.4"/>')
    ly, sc = (68, 0.92) if text else (82, 1.05)
    out.append(f'<g transform="translate(100,{ly}) scale({sc})">{D.art(n)}</g>')
    if text:
        size = min(24, 148 / max(len(label), 5) * 1.08)
        out.append(f'<rect x="20" y="143" width="160" height="33" rx="16.5" fill="{band}" stroke="{L.INK}" stroke-width="3"/>')
        out.append(f'<text x="100" y="{159.5 + size * 0.36:.1f}" text-anchor="middle" font-family="{FONT}" font-weight="800" font-size="{size:.1f}" fill="#fff" letter-spacing="-0.5">{label}</text>')
    return "".join(out)


def sticker_svg(n, text=True, px=None):
    size = f' width="{px}" height="{px}"' if px else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200"{size}>{sticker_inner(n, text)}</svg>'
