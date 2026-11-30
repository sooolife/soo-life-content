"""인스타그램용 텍스트 카드(캐러셀) 생성기.

사용법:
    python scripts/make_cards.py posts/2026-12-01/cards.json

cards.json 형식:
    {
      "out_dir": "cards/2026-12-01",
      "cover": {"kicker": "오늘의 일상 팁", "title": "월요병을 덜어주는\n출근 전 30분 루틴"},
      "slides": [
        {"title": "1. 커튼부터 열기", "body": "햇빛을 보면 몸이 아침이라는 걸 알아채요."},
        ...
      ],
      "outro": "저장해두고 내일 아침에 하나만 해봐요"
    }

결과: out_dir/01.jpg, 02.jpg ... (JPEG, RGB, quality 92) (1080x1350, 인스타 세로 비율)
"""

import json
import os
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
CONFIG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
STYLE = CONFIG["card_style"]
W, H = STYLE["size"]
PAD = 110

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


def load_font(weight: str, size: int) -> ImageFont.FreeTypeFont:
    for path in FONT_CANDIDATES[weight]:
        if os.path.exists(path):
            # .ttc 의 0번은 보통 JP. KR 서브폰트(index 1)를 우선 시도
            if str(path).endswith(".ttc"):
                for idx in (1, 0):
                    try:
                        return ImageFont.truetype(str(path), size, index=idx)
                    except OSError:
                        continue
            return ImageFont.truetype(str(path), size)
    sys.exit(
        "한글 폰트를 찾지 못했습니다. 다음 중 하나를 실행하세요:\n"
        "  sudo apt-get install -y fonts-noto-cjk\n"
        "  또는 fonts/ 폴더에 NotoSansKR-Bold.ttf / NotoSansKR-Regular.ttf 를 넣으세요."
    )


def wrap(draw: ImageDraw.ImageDraw, text: str, font, max_w: int) -> list[str]:
    """한글은 어절 단위, 너무 긴 어절은 글자 단위로 줄바꿈."""
    lines: list[str] = []
    for para in text.split("\n"):
        cur = ""
        for word in para.split(" "):
            trial = f"{cur} {word}".strip()
            if draw.textlength(trial, font=font) <= max_w:
                cur = trial
                continue
            if cur:
                lines.append(cur)
            cur = ""
            for ch in word:
                if draw.textlength(cur + ch, font=font) > max_w and cur:
                    lines.append(cur)
                    cur = ch
                else:
                    cur += ch
        lines.append(cur)
    return lines


def draw_lines(draw, lines, font, x, y, fill, gap=1.45) -> int:
    size = font.size
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += int(size * gap)
    return y


def base(page: int, total: int) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (W, H), STYLE["background"])
    d = ImageDraw.Draw(img)
    small = load_font("regular", 30)
    d.text((PAD, H - PAD), STYLE["handle"], font=small, fill=STYLE["accent"], anchor="ls")
    d.text((W - PAD, H - PAD), f"{page}/{total}", font=small, fill=STYLE["text"], anchor="rs")
    return img, d


def cover(spec, page, total):
    img, d = base(page, total)
    kicker_f = load_font("bold", 40)
    title_f = load_font("bold", 92)
    max_w = W - PAD * 2
    lines = wrap(d, spec["title"], title_f, max_w)
    block_h = int(title_f.size * 1.3) * len(lines) + 90
    y = (H - block_h) // 2
    d.text((PAD, y), spec.get("kicker", ""), font=kicker_f, fill=STYLE["accent"])
    d.rectangle([PAD, y + 70, PAD + 80, y + 76], fill=STYLE["accent"])
    draw_lines(d, lines, title_f, PAD, y + 110, STYLE["text"], gap=1.3)
    return img


def slide(spec, page, total):
    img, d = base(page, total)
    title_f = load_font("bold", 64)
    body_f = load_font("regular", 46)
    max_w = W - PAD * 2
    y = PAD + 80
    y = draw_lines(d, wrap(d, spec["title"], title_f, max_w), title_f, PAD, y, STYLE["accent"], 1.3)
    y += 50
    draw_lines(d, wrap(d, spec.get("body", ""), body_f, max_w), body_f, PAD, y, STYLE["text"], 1.6)
    return img


def outro(text, page, total):
    img, d = base(page, total)
    f = load_font("bold", 66)
    lines = wrap(d, text, f, W - PAD * 2)
    y = (H - int(f.size * 1.4) * len(lines)) // 2
    for line in lines:
        d.text((W // 2, y), line, font=f, fill=STYLE["text"], anchor="ma")
        y += int(f.size * 1.4)
    return img


def main(spec_path: str) -> None:
    spec = json.loads(Path(spec_path).read_text(encoding="utf-8"))
    out = ROOT / spec["out_dir"]
    out.mkdir(parents=True, exist_ok=True)
    slides = spec.get("slides", [])[:8]
    total = 1 + len(slides) + (1 if spec.get("outro") else 0)

    pages = [cover(spec["cover"], 1, total)]
    pages += [slide(s, i + 2, total) for i, s in enumerate(slides)]
    if spec.get("outro"):
        pages.append(outro(spec["outro"], total, total))

    for i, img in enumerate(pages, 1):
        path = out / f"{i:02d}.jpg"
        img.convert("RGB").save(path, "JPEG", quality=92)
        print(path.relative_to(ROOT).as_posix())


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
