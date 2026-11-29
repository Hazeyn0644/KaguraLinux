#!/usr/bin/env python3
"""Generate all KaguraLinux brand PNG, wallpaper, and Plymouth assets."""

from collections import deque
import math
from pathlib import Path
import shutil
from PIL import Image, ImageDraw, ImageFont

ROOT = Path("/repo") if Path("/repo").exists() else Path(__file__).resolve().parent.parent
SRC_PNG = ROOT / "assets" / "logo-master.png"
SRC_JPG = ROOT / "assets" / "logo-master.jpg"
WALLPAPERS = (
    "kagura-clouds-default.jpg",
    "kagura-clouds-center.jpg",
    "kagura-clouds-large.jpg",
    "kagura-clouds-bottom-right.jpg",
)


def remove_background(img: Image.Image) -> Image.Image:
    if img.mode == "RGBA":
        w, h = img.size
        corners = (
            img.getpixel((0, 0))[3],
            img.getpixel((w - 1, 0))[3],
            img.getpixel((0, h - 1))[3],
            img.getpixel((w - 1, h - 1))[3],
        )
        if all(a == 0 for a in corners):
            return img.copy()

    rgba = img.convert("RGBA")
    w, h = rgba.size
    px = rgba.load()

    # 1. Flood-fill near-white connected to image borders (keeps interior white kanji/bevels intact)
    visited = bytearray(w * h)
    q = deque()
    for sx, sy in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        q.append((sx, sy))
        visited[sy * w + sx] = 1

    while q:
        x, y = q.popleft()
        r, g, b, _ = px[x, y]
        if r >= 238 and g >= 238 and b >= 238:
            px[x, y] = (r, g, b, 0)
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= nx < w and 0 <= ny < h:
                    idx = ny * w + nx
                    if not visited[idx]:
                        visited[idx] = 1
                        q.append((nx, ny))

    # 2. Clear enclosed near-white counters inside the wordmark (y > 760)
    for y in range(760, h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a > 0 and r >= 235 and g >= 235 and b >= 235:
                px[x, y] = (r, g, b, 0)

    return rgba


def fit_square(img: Image.Image, size: int, pad: int = 0) -> Image.Image:
    bbox = img.getbbox()
    cropped = img.crop(bbox) if bbox else img
    inner = size - 2 * pad
    scale = min(inner / cropped.width, inner / cropped.height)
    nw = max(1, round(cropped.width * scale))
    nh = max(1, round(cropped.height * scale))
    resized = cropped.resize((nw, nh), Image.Resampling.NEAREST)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    canvas.paste(resized, ((size - nw) // 2, (size - nh) // 2), resized)
    return canvas


def make_bevel_panel(w: int, h: int, logo: Image.Image, logo_size: int) -> Image.Image:
    img = Image.new("RGBA", (w, h), (0, 128, 128, 255))
    draw = ImageDraw.Draw(img)
    pad_x, pad_y = 24, 18
    x0, y0, x1, y1 = pad_x, pad_y, w - pad_x - 1, h - pad_y - 1
    draw.rectangle([x0, y0, x1, y1], fill=(192, 192, 192, 255))
    # Classic Win95 raised 3D bevel
    draw.line([(x0, y0), (x1, y0)], fill=(255, 255, 255, 255), width=2)
    draw.line([(x0, y0), (x0, y1)], fill=(255, 255, 255, 255), width=2)
    draw.line([(x0, y1), (x1, y1)], fill=(64, 64, 64, 255), width=2)
    draw.line([(x1, y0), (x1, y1)], fill=(64, 64, 64, 255), width=2)

    icon = fit_square(logo, logo_size, pad=6)
    img.paste(icon, ((w - logo_size) // 2, (h - logo_size) // 2), icon)
    return img


def make_grub_bg(w: int, h: int, badge: Image.Image, badge_size: int, top_logo: Image.Image = None) -> Image.Image:
    img = Image.new("RGB", (w, h), (9, 27, 46))
    draw = ImageDraw.Draw(img)
    for y in range(0, h, 4):
        draw.line([(0, y), (w, y)], fill=(13, 36, 59))
    draw.rectangle([0, 0, w, 6], fill=(0, 128, 128))

    if top_logo is not None:
        logo_sq = fit_square(top_logo, 132, pad=4)
        img.paste(logo_sq, ((w - 132) // 2, 42), logo_sq)
    else:
        b = fit_square(badge, badge_size, pad=0)
        img.paste(b, (w - badge_size - 32, h - badge_size - 32), b)
    return img


def make_start_sidebar(w: int = 30, h: int = 320) -> Image.Image:
    """Create a Windows 95-style vertical grey Start menu sidebar ('KaguraLinux')."""
    img = Image.new("RGBA", (w, h), (128, 128, 128, 255))
    font_candidates = (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    )
    font = None
    for font_path in font_candidates:
        if Path(font_path).exists():
            try:
                idx = 1 if font_path.endswith(".ttc") else 0
                font = ImageFont.truetype(font_path, 20, index=idx)
                break
            except OSError:
                continue
    if font is None:
        font = ImageFont.load_default(size=20)

    txt_canvas = Image.new("RGBA", (h, w), (0, 0, 0, 0))
    td = ImageDraw.Draw(txt_canvas)
    bbox = td.textbbox((0, 0), "KaguraLinux", font=font)
    text_h = bbox[3] - bbox[1]
    x = 16
    y = (w - text_h) // 2 - bbox[1]
    td.text((x + 1, y + 1), "KaguraLinux", font=font, fill=(64, 64, 64, 255))
    td.text((x, y), "KaguraLinux", font=font, fill=(255, 255, 255, 255))

    rotated = txt_canvas.rotate(90, expand=True)
    img.alpha_composite(rotated)
    return img


def make_bootbar(w: int = 512, h: int = 20) -> Image.Image:
    """Create a seamless horizontal Windows 95/98 animated boot bar."""
    img = Image.new("RGB", (w, h))
    px = img.load()
    navy = (27, 79, 156)     # #1b4f9c
    sky = (59, 130, 214)     # #3b82d6
    cyan = (184, 235, 255)   # #b8ebff

    for x in range(w):
        # Seamless cosine wave in [0, 1] across width w
        phase = 0.5 - 0.5 * math.cos(2.0 * math.pi * x / w)
        if phase < 0.5:
            t = phase * 2.0
            r = round(navy[0] + (sky[0] - navy[0]) * t)
            g = round(navy[1] + (sky[1] - navy[1]) * t)
            b = round(navy[2] + (sky[2] - navy[2]) * t)
        else:
            t = (phase - 0.5) * 2.0
            r = round(sky[0] + (cyan[0] - sky[0]) * t)
            g = round(sky[1] + (cyan[1] - sky[1]) * t)
            b = round(sky[2] + (cyan[2] - sky[2]) * t)

        for y in range(h):
            if y == 0:
                px[x, y] = (28, 63, 99)      # #1c3f63 top dark bevel
            elif y == 1:
                px[x, y] = (185, 226, 250)   # #b9e2fa bright highlight bevel
            elif y == h - 1:
                px[x, y] = (20, 48, 80)      # #143050 bottom dark bevel
            else:
                px[x, y] = (r, g, b)
    return img


def save_png(img: Image.Image, rel_path: str) -> None:
    out = ROOT / rel_path
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, format="PNG")


def install_wallpapers() -> None:
    src_dir = ROOT / "assets" / "wallpapers"
    dst_dir = ROOT / "packages" / "kaguralinux-base" / "usr" / "share" / "backgrounds" / "kaguralinux"
    xfce_dir = ROOT / "packages" / "kaguralinux-base" / "usr" / "share" / "backgrounds" / "xfce"
    dst_dir.mkdir(parents=True, exist_ok=True)
    xfce_dir.mkdir(parents=True, exist_ok=True)

    for name in WALLPAPERS:
        src = src_dir / name
        dst = dst_dir / name
        shutil.copy2(src, dst)
        link = xfce_dir / name
        link.unlink(missing_ok=True)
        link.symlink_to(f"../kaguralinux/{name}")

    # Convert large-center Clouds image to RGB PNG for Plymouth script plugin
    plymouth_splash = Image.open(src_dir / "kagura-clouds-large.jpg").convert("RGB")
    save_png(plymouth_splash, "packages/kaguralinux-base/usr/share/plymouth/themes/kaguralinux/splash.png")
    save_png(make_bootbar(512, 20), "packages/kaguralinux-base/usr/share/plymouth/themes/kaguralinux/bootbar.png")


def main() -> None:
    src = SRC_PNG if SRC_PNG.exists() else SRC_JPG
    master = Image.open(src)
    full_rgba = remove_background(master)

    # Verify center interior pixel remains opaque
    center_alpha = full_rgba.getpixel((full_rgba.width // 2, int(full_rgba.height * 450 / 1024)))[3]
    assert center_alpha > 200, f"Center alpha unexpectedly low: {center_alpha}"

    # Extract square badge region (top 775/1024)
    badge_raw = full_rgba.crop((0, 0, full_rgba.width, int(full_rgba.height * 775 / 1024)))
    badge_bbox = badge_raw.getbbox()
    badge_cropped = badge_raw.crop(badge_bbox)

    full_512 = fit_square(full_rgba, 512, pad=16)
    badge_256 = fit_square(badge_cropped, 256, pad=8)
    badge_200 = fit_square(badge_cropped, 200, pad=6)
    badge_128 = fit_square(badge_cropped, 128, pad=4)
    badge_64 = fit_square(badge_cropped, 64, pad=2)
    badge_24 = fit_square(badge_cropped, 24, pad=1)

    # 1. kaguralinux-base assets
    save_png(full_512, "packages/kaguralinux-base/usr/share/pixmaps/kaguralinux-logo.png")
    save_png(badge_256, "packages/kaguralinux-base/usr/share/pixmaps/kaguralinux-badge.png")
    save_png(badge_64, "packages/kaguralinux-base/usr/share/icons/hicolor/64x64/apps/kaguralinux.png")
    save_png(badge_24, "packages/kaguralinux-base/usr/share/icons/hicolor/24x24/apps/kaguralinux.png")
    save_png(badge_200, "packages/kaguralinux-base/usr/share/plymouth/themes/kaguralinux/logo.png")
    save_png(make_grub_bg(1280, 800, badge_cropped, 96), "packages/kaguralinux-base/usr/share/kaguralinux/grub-background.png")
    save_png(make_start_sidebar(30, 320), "packages/kaguralinux-base/usr/share/kaguralinux/start-sidebar.png")
    install_wallpapers()

    # 2. Live GRUB splash (640x480, logo placed in top half above boot menu)
    save_png(make_grub_bg(640, 480, badge_cropped, 96, top_logo=full_rgba), "config/bootloaders-assets/splash.png")

    # 3. Calamares branding assets
    save_png(badge_128, "config/includes.chroot/etc/calamares/branding/kaguralinux/kagura-logo.png")
    save_png(make_bevel_panel(520, 320, full_rgba, 250), "config/includes.chroot/etc/calamares/branding/kaguralinux/welcome.png")
    save_png(make_bevel_panel(467, 280, full_rgba, 210), "config/includes.chroot/etc/calamares/branding/kaguralinux/slide1.png")

    # 4. Website assets
    save_png(full_512, "docs/assets/logo.png")
    save_png(badge_128, "docs/assets/badge.png")

    print("BRAND_ASSETS_OK")


if __name__ == "__main__":
    main()
