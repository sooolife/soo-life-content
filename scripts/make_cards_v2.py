"""인스타그램 카드뉴스(캐러셀) 생성기 v2 — 1080x1350 JPEG.

사용법:  python scripts/make_cards.py posts/D/cards.json

cards.json 형식 (기존 형식과 호환, 새 항목은 모두 선택):
{
  "out_dir": "cards/D",
  "cover": {
    "kicker": "원룸 배치 팁",            # 작은 머리말
    "title": "침대 자리와\\n생활 자리 나누기", # 2줄 이내
    "sub": "큰 가구 없이 선 하나로",       # 선택: 부제
    "image": "assets/photos/xxx.jpg"      # 선택: 저장소 안 사진 경로 또는 URL
  },
  "slides": [
    {"title": "머리 둘 벽 정하기",          # 번호는 자동으로 붙음
     "body": "문과 창문 위치를 보고 …",      # 2~3문장
     "tip": "문 바로 옆 벽은 피하는 게 편해요", # 선택: 한 줄 팁 상자
     "image": "assets/photos/yyy.jpg"},     # 선택
    ...
  ],
  "recap_title": "한눈에 정리",             # 선택: 마지막 정리 카드 제목
  "outro": "줄자로 먼저 재 보고 시작해요"     # 선택: 정리 카드 아래 한 줄
}
마지막 장은 slides 제목을 체크리스트로 모은 '정리 카드'가 자동으로 붙는다.
"""

import io
import json
import os
import sys
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
CONFIG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
STYLE = CONFIG["card_style"]
W, H = STYLE["size"]
PAD = 96


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    return tuple(round(a[i] * (1 - t) + b[i] * t) for i in range(3))


BG = hex_rgb(STYLE["background"])
ACCENT = hex_rgb(STYLE["accent"])
INK = hex_rgb(STYLE["text"])
WHITE = (255, 255, 255)
ACCENT_SOFT = mix(BG, ACCENT, 0.16)
ACCENT_DEEP = mix(ACCENT, INK, 0.25)
MUTED = mix(INK, BG, 0.45)

FONT_CANDIDATES = {
    "bold": [
        ROOT / "fonts" / "NotoSansKR-Bold.ttf",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
        "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc",
        "/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf",
        "C:/Windows/Fonts/malgunbd.ttf",
    ],
    "regular": [
        ROOT / "fonts" / "NotoSansKR-Regular.ttf",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/nanum/NanumGothic.ttf",
        "C:/Windows/Fonts/malgun.ttf",
    ],
}
_font_cache = {}


def font(weight, size):
    key = (weight, size)
    if key in _font_cache:
        return _font_cache[key]
    for p in FONT_CANDIDATES[weight]:
        if os.path.exists(p):
            if str(p).endswith(".ttc"):
                for idx in (1, 0):  # 1 = KR
                    try:
                        f = ImageFont.truetype(str(p), size, index=idx)
                        _font_cache[key] = f
                        return f
                    except OSError:
                        continue
            f = ImageFont.truetype(str(p), size)
            _font_cache[key] = f
            return f
    sys.exit("한글 폰트를 찾지 못했습니다: apt-get install -y fonts-noto-cjk")


def wrap(draw, text, fnt, max_w):
    lines = []
    for para in str(text).split("\n"):
        cur = ""
        for word in para.split(" "):
            trial = f"{cur} {word}".strip()
            if draw.textlength(trial, font=fnt) <= max_w:
                cur = trial
                continue
            if cur:
                lines.append(cur)
            cur = ""
            for ch in word:
                if draw.textlength(cur + ch, font=fnt) > max_w and cur:
                    lines.append(cur)
                    cur = ch
                else:
                    cur += ch
        lines.append(cur)
    return [l for l in lines if l is not None]


def text_block(draw, lines, fnt, x, y, fill, gap):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += int(fnt.size * gap)
    return y


def block_height(lines, fnt, gap):
    return int(fnt.size * gap) * len(lines)


def load_image(src):
    if not src:
        return None
    try:
        if str(src).startswith("http"):
            data = urllib.request.urlopen(src, timeout=20).read()
            return Image.open(io.BytesIO(data)).convert("RGB")
        p = ROOT / src
        if p.exists():
            return Image.open(p).convert("RGB")
    except Exception as e:  # 사진이 없어도 카드는 만든다
        print(f"사진 불러오기 실패({src}): {e}", file=sys.stderr)
    return None


def paste_rounded(canvas, img, box, radius=36):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    fitted = ImageOps.fit(img, (w, h), method=Image.LANCZOS)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w, h], radius=radius, fill=255)
    canvas.paste(fitted, (x0, y0), mask)


def footer(draw, page, total, on_dark=False):
    f = font("regular", 28)
    col = WHITE if on_dark else MUTED
    draw.text((PAD, H - 72), STYLE["handle"], font=f, fill=col, anchor="ls")
    # 진행 점
    n = total
    dot, gap = 10, 14
    width = n * dot + (n - 1) * gap
    x = W - PAD - width
    for i in range(n):
        active = (i + 1) == page
        fill = (WHITE if on_dark else ACCENT) if active else (mix(ACCENT, WHITE, 0.55) if on_dark else mix(BG, INK, 0.18))
        draw.ellipse([x, H - 82, x + dot, H - 82 + dot], fill=fill)
        x += dot + gap


def cover(spec, n_steps, total):
    img = Image.new("RGB", (W, H), ACCENT)
    d = ImageDraw.Draw(img)
    photo = load_image(spec.get("image"))
    # 장식 원
    d.ellipse([W - 420, -260, W + 200, 360], fill=mix(ACCENT, WHITE, 0.14))
    d.ellipse([-220, H - 420, 260, H + 60], fill=mix(ACCENT, INK, 0.10))

    y = PAD + 40
    if photo:
        paste_rounded(img, photo, (PAD, y, W - PAD, y + 560), radius=40)
        y += 560 + 64
    else:
        y = 300

    # 머리말 알약
    kf = font("bold", 34)
    kicker = spec.get("kicker", "")
    if kicker:
        tw = d.textlength(kicker, font=kf)
        d.rounded_rectangle([PAD, y, PAD + tw + 56, y + 64], radius=32, outline=WHITE, width=3)
        d.text((PAD + 28, y + 32), kicker, font=kf, fill=WHITE, anchor="lm")
        y += 64 + 48

    tf = font("bold", 92 if not photo else 78)
    lines = wrap(d, spec["title"], tf, W - PAD * 2)
    y = text_block(d, lines, tf, PAD, y, WHITE, 1.28)

    if spec.get("sub"):
        y += 24
        sf = font("regular", 42)
        y = text_block(d, wrap(d, spec["sub"], sf, W - PAD * 2), sf, PAD, y, mix(WHITE, ACCENT, 0.15), 1.5)

    if n_steps and not photo:
        nf = font("bold", 40)
        label = f"{n_steps}단계로 정리했어요  →"
        d.text((PAD, H - 170), label, font=nf, fill=WHITE)

    footer(d, 1, total, on_dark=True)
    return img


def step(spec, num, page, total):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    photo = load_image(spec.get("image"))
    max_w = W - PAD * 2

    tf = font("bold", 66)
    bf = font("regular", 44)
    pf = font("regular", 38)
    t_lines = wrap(d, spec["title"], tf, max_w)
    b_lines = wrap(d, spec.get("body", ""), bf, max_w)
    tip = spec.get("tip")
    p_lines = wrap(d, tip, pf, max_w - 80) if tip else []

    badge = 112
    content_h = badge + 44 + block_height(t_lines, tf, 1.3) + 28 + block_height(b_lines, bf, 1.62)
    if tip:
        content_h += 48 + 56 + block_height(p_lines, pf, 1.55) + 40

    if photo:
        top = PAD + 20
        paste_rounded(img, photo, (PAD, top, W - PAD, top + 470), radius=36)
        y = top + 470 + 56
    else:
        y = max(PAD + 60, (H - 110 - content_h) // 2)

    # 번호 배지
    d.ellipse([PAD, y, PAD + badge, y + badge], fill=ACCENT)
    d.text((PAD + badge // 2, y + badge // 2), str(num), font=font("bold", 58), fill=WHITE, anchor="mm")
    y += badge + 44

    y = text_block(d, t_lines, tf, PAD, y, INK, 1.3)
    d.rectangle([PAD, y + 6, PAD + 72, y + 12], fill=ACCENT)
    y += 40
    y = text_block(d, b_lines, bf, PAD, y, mix(INK, BG, 0.12), 1.62)

    if tip:
        y += 48
        box_h = 56 + block_height(p_lines, pf, 1.55) + 40
        d.rounded_rectangle([PAD, y, W - PAD, y + box_h], radius=28, fill=ACCENT_SOFT)
        d.text((PAD + 40, y + 34), "TIP", font=font("bold", 30), fill=ACCENT_DEEP)
        text_block(d, p_lines, pf, PAD + 40, y + 82, INK, 1.55)

    footer(d, page, total)
    return img


def recap(titles, title, outro, page, total):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    hf = font("bold", 70)
    rf = font("bold", 46)
    of = font("regular", 38)
    max_w = W - PAD * 2 - 100

    rows = [wrap(d, t, rf, max_w) for t in titles]
    rows_h = sum(block_height(r, rf, 1.35) + 52 for r in rows)
    total_h = 110 + 60 + rows_h + (120 if outro else 0)
    y = max(PAD + 40, (H - 110 - total_h) // 2)

    d.text((PAD, y), title, font=hf, fill=INK)
    y += 110
    d.rectangle([PAD, y, W - PAD, y + 4], fill=mix(BG, INK, 0.15))
    y += 60

    for r in rows:
        cy = y + int(rf.size * 0.65)
        d.ellipse([PAD, cy - 26, PAD + 52, cy + 26], fill=ACCENT)
        # 체크 표시
        d.line([(PAD + 14, cy), (PAD + 23, cy + 10), (PAD + 39, cy - 10)], fill=WHITE, width=6, joint="curve")
        y = text_block(d, r, rf, PAD + 84, y, INK, 1.35) + 52

    if outro:
        y += 20
        text_block(d, wrap(d, outro, of, W - PAD * 2), of, PAD, y, MUTED, 1.5)

    footer(d, page, total)
    return img


def strip_number(t):
    # "1. 제목" → "제목" (번호는 배지로 표시)
    t = str(t).strip()
    head, _, rest = t.partition(" ")
    if head.rstrip(".)").isdigit() and rest:
        return rest
    return t


def main(spec_path):
    spec = json.loads(Path(spec_path).read_text(encoding="utf-8"))
    out = ROOT / spec["out_dir"]
    out.mkdir(parents=True, exist_ok=True)
    slides = spec.get("slides", [])[:7]
    for s in slides:
        s["title"] = strip_number(s["title"])
    total = 1 + len(slides) + 1

    pages = [cover(spec["cover"], len(slides), total)]
    pages += [step(s, i + 1, i + 2, total) for i, s in enumerate(slides)]
    pages.append(recap([s["title"] for s in slides], spec.get("recap_title", "한눈에 정리"), spec.get("outro"), total, total))

    for old in out.glob("*.jpg"):
        old.unlink()
    for i, img in enumerate(pages, 1):
        path = out / f"{i:02d}.jpg"
        img.save(path, "JPEG", quality=92, optimize=True)
        print(path.relative_to(ROOT).as_posix())


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
