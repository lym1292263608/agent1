"""生成应用图标/启动图（移动端）与 Windows exe 图标。需要 Pillow。

产物：
  mobile/icon.png       512x512   （安卓应用图标）
  mobile/presplash.png  1080x1920 （安卓启动图）
  assets/app_icon.ico   多尺寸    （Windows exe 图标）
"""

from __future__ import annotations

import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
MOBILE = ROOT / "mobile"
ASSETS = ROOT / "assets"

BG = (46, 134, 222, 255)      # #2E86DE
ACCENT = (255, 255, 255, 255)

FONT_CANDIDATES_CN = [
    "C:/Windows/Fonts/msyhbd.ttc",
    "C:/Windows/Fonts/msyh.ttc",
    "C:/Windows/Fonts/simhei.ttf",
    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
]
FONT_CANDIDATES_EN = [
    "C:/Windows/Fonts/arialbd.ttf",
    "C:/Windows/Fonts/arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]


def load_font(size: int, cn: bool = False) -> ImageFont.FreeTypeFont:
    candidates = FONT_CANDIDATES_CN if cn else FONT_CANDIDATES_EN
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:  # noqa: BLE001
                continue
    return ImageFont.load_default()


def center_text(draw: ImageDraw.ImageDraw, text: str, font, fill, cx: int, cy: int) -> None:
    bbox = draw.textbbox((0, 0), text, font=font)
    w = bbox[2] - bbox[0]
    h = bbox[3] - bbox[1]
    draw.text((cx - w / 2 - bbox[0], cy - h / 2 - bbox[1]), text, font=font, fill=fill)


def make_icon(size: int = 512) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    radius = int(size * 0.2)
    draw.rounded_rectangle([0, 0, size, size], radius=radius, fill=BG)
    # 内部浅色圆环点缀
    draw.ellipse(
        [size * 0.60, size * 0.06, size * 1.02, size * 0.48],
        outline=(255, 255, 255, 60), width=max(2, size // 90),
    )
    f_cet = load_font(int(size * 0.34), cn=False)
    f_cn = load_font(int(size * 0.17), cn=True)
    center_text(draw, "CET", f_cet, ACCENT, size // 2, int(size * 0.40))
    center_text(draw, "四六级", f_cn, ACCENT, size // 2, int(size * 0.66))
    return img


def make_presplash(w: int = 1080, h: int = 1920) -> Image.Image:
    img = Image.new("RGB", (w, h), BG[:3])
    draw = ImageDraw.Draw(img)
    # 顶部圆环装饰
    draw.ellipse([w * 0.6, -h * 0.06, w * 1.15, h * 0.18], outline=(255, 255, 255), width=6)
    f_title = load_font(int(w * 0.085), cn=True)
    f_sub = load_font(int(w * 0.05), cn=True)
    f_en = load_font(int(w * 0.045), cn=False)
    center_text(draw, "英语四六级", f_title, ACCENT, w // 2, int(h * 0.42))
    center_text(draw, "学习助手", f_title, ACCENT, w // 2, int(h * 0.42) + int(w * 0.11))
    center_text(draw, "CET-4 / CET-6 Vocabulary", f_en, (255, 255, 255), w // 2, int(h * 0.42) + int(w * 0.22))
    center_text(draw, "单词 · 搭配 · 例句 · 练习", f_sub, (235, 245, 255), w // 2, int(h * 0.62))
    return img


def main() -> None:
    MOBILE.mkdir(parents=True, exist_ok=True)
    ASSETS.mkdir(parents=True, exist_ok=True)

    icon = make_icon(512)
    icon.save(MOBILE / "icon.png")
    icon.save(ASSETS / "app_icon.png")

    presplash = make_presplash()
    presplash.save(MOBILE / "presplash.png")

    icon.save(
        ASSETS / "app_icon.ico",
        sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
    )
    print("assets generated:")
    for p in [MOBILE / "icon.png", MOBILE / "presplash.png", ASSETS / "app_icon.ico"]:
        print(" ", p.relative_to(ROOT), p.stat().st_size, "B")


if __name__ == "__main__":
    main()
