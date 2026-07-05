#!/usr/bin/env python3
"""
Resize and crop generated images to exact Play Store specs.

Play Store requirements:
  Icon:            512×512 PNG
  Feature graphic: 1024×500 JPG/PNG
  Screenshots:     min 320px short side, max 3840px long side

Usage:
  python resize_assets.py                  # process all assets in store_assets/
  python resize_assets.py --icon icon.jpg
  python resize_assets.py --feature feature_graphic.jpg
"""
import argparse
import glob
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    print("Install Pillow: pip install Pillow")
    raise


def center_crop(img: "Image.Image", target_w: int, target_h: int) -> "Image.Image":
    w, h = img.size
    target_ratio = target_w / target_h
    current_ratio = w / h

    if current_ratio > target_ratio:
        new_w = int(h * target_ratio)
        left = (w - new_w) // 2
        img = img.crop((left, 0, left + new_w, h))
    else:
        new_h = int(w / target_ratio)
        top = (h - new_h) // 2
        img = img.crop((0, top, w, top + new_h))

    return img.resize((target_w, target_h), Image.LANCZOS)


def process_icon(src: str, dst: str = None) -> str:
    dst = dst or str(Path(src).parent / "icon_512.png")
    img = Image.open(src).convert("RGBA")
    img = img.resize((512, 512), Image.LANCZOS)
    img.save(dst, "PNG", optimize=True)
    print(f"  ✓ Icon → {dst} (512×512 PNG)")
    return dst


def process_feature_graphic(src: str, dst: str = None) -> str:
    dst = dst or str(Path(src).parent / "feature_graphic_1024x500.jpg")
    img = Image.open(src).convert("RGB")
    img = center_crop(img, 1024, 500)
    img.save(dst, "JPEG", quality=95, optimize=True)
    print(f"  ✓ Feature graphic → {dst} (1024×500 JPG)")
    return dst


def process_screenshot(src: str, dst: str = None) -> str:
    img = Image.open(src).convert("RGB")
    w, h = img.size
    # Ensure min 320px on short side
    short = min(w, h)
    if short < 320:
        scale = 320 / short
        img = img.resize((int(w * scale), int(h * scale)), Image.LANCZOS)
    dst = dst or src.replace(".jpg", "_ready.jpg").replace(".png", "_ready.jpg")
    img.save(dst, "JPEG", quality=92, optimize=True)
    print(f"  ✓ Screenshot → {dst} ({img.width}×{img.height})")
    return dst


def main():
    parser = argparse.ArgumentParser(description="Resize assets to Play Store specs")
    parser.add_argument("--icon", help="Icon image path")
    parser.add_argument("--feature", help="Feature graphic path")
    parser.add_argument("--screenshots", nargs="+", help="Screenshot paths")
    parser.add_argument("--all", action="store_true", help="Auto-process all assets in store_assets/")
    parser.add_argument("--dir", default="store_assets", help="Assets directory (used with --all)")
    args = parser.parse_args()

    print("\n🖼  Resizing to Play Store specs\n")

    if args.icon:
        process_icon(args.icon)

    if args.feature:
        process_feature_graphic(args.feature)

    if args.screenshots:
        for s in args.screenshots:
            process_screenshot(s)

    if args.all or (not args.icon and not args.feature and not args.screenshots):
        d = Path(args.dir)
        # Icon
        for f in glob.glob(str(d / "icon*.jpg")) + glob.glob(str(d / "icon*.png")):
            if "_512" not in f and "_ready" not in f:
                process_icon(f)
        # Feature graphic
        for f in glob.glob(str(d / "feature_graphic*.jpg")):
            if "1024x500" not in f:
                process_feature_graphic(f)
        # Screenshots
        for f in sorted(glob.glob(str(d / "screenshot_*.jpg"))):
            if "_ready" not in f:
                process_screenshot(f)

    print("\n✅ All assets resized and ready for Play Console upload")


if __name__ == "__main__":
    main()
