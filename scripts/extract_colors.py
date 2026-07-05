#!/usr/bin/env python3
"""
Extract dominant brand colors from app screenshots or source files.

Usage:
  python extract_colors.py                        # auto-finds screenshots
  python extract_colors.py store_assets/raw_screenshots/01_home.png
  python extract_colors.py --from-theme lib/theme/tokens.dart

Output:
  JSON with primary, background, accent colors — used by generate_assets.py
"""
import argparse
import glob
import json
import re
import sys
from pathlib import Path


def from_image(image_path: str, n_colors: int = 8) -> list[str]:
    try:
        from PIL import Image
        from collections import Counter
    except ImportError:
        print("Install Pillow: pip install Pillow")
        sys.exit(1)

    img = Image.open(image_path).convert("RGB").resize((200, 200))
    pixels = list(img.getdata())

    # Filter out near-white and near-black (UI chrome colors)
    def is_interesting(r, g, b):
        brightness = (r + g + b) / 3
        saturation = max(r, g, b) - min(r, g, b)
        return 30 < brightness < 220 and saturation > 20

    filtered = [p for p in pixels if is_interesting(*p)]
    if not filtered:
        filtered = pixels

    # Quantize to reduce similar shades
    quantized = [(r // 16 * 16, g // 16 * 16, b // 16 * 16) for r, g, b in filtered]
    counts = Counter(quantized).most_common(n_colors)
    return ["#{:02x}{:02x}{:02x}".format(*c) for c, _ in counts]


def from_dart_theme(file_path: str) -> dict:
    """Parse Flutter tokens.dart / colors.dart for hex values."""
    text = Path(file_path).read_text()
    pattern = r"(\w+)\s*=\s*(?:Color\(0xFF|Color\(0xff)?([0-9a-fA-F]{6})\)?"
    matches = re.findall(pattern, text)

    # Also match #RRGGBB style
    hex_pattern = r"(\w+)\s*=.*?['\"]#([0-9a-fA-F]{6})['\"]"
    matches += re.findall(hex_pattern, text)

    return {name: f"#{hex_val.upper()}" for name, hex_val in matches if hex_val}


def from_android_colors(file_path: str) -> dict:
    """Parse res/values/colors.xml."""
    text = Path(file_path).read_text()
    pattern = r'<color name="([^"]+)">#([0-9a-fA-F]{6,8})</color>'
    matches = re.findall(pattern, text)
    return {name: f"#{hex_val[-6:].upper()}" for name, hex_val in matches}


def main():
    parser = argparse.ArgumentParser(description="Extract brand colors")
    parser.add_argument("image", nargs="?", help="Screenshot path (optional)")
    parser.add_argument("--from-theme", help="Path to Flutter tokens.dart or colors.dart")
    parser.add_argument("--from-xml", help="Path to Android res/values/colors.xml")
    parser.add_argument("--screenshots-dir", default="store_assets/raw_screenshots")
    args = parser.parse_args()

    result = {}

    if args.from_theme:
        result["theme_colors"] = from_dart_theme(args.from_theme)
        print(f"From Flutter theme ({args.from_theme}):")
        for name, color in result["theme_colors"].items():
            print(f"  {name}: {color}")

    elif args.from_xml:
        result["theme_colors"] = from_android_colors(args.from_xml)
        print(f"From Android colors ({args.from_xml}):")
        for name, color in result["theme_colors"].items():
            print(f"  {name}: {color}")

    else:
        # Image-based extraction
        target = args.image
        if not target:
            shots = sorted(glob.glob(f"{args.screenshots_dir}/*.png"))
            if shots:
                target = shots[0]
                print(f"Auto-selected: {target}")
            else:
                print("No screenshots found. Run capture_screenshots.sh first, or pass an image path.")
                sys.exit(1)

        colors = from_image(target)
        result["dominant_colors"] = colors
        print(f"\nDominant colors from {target}:")
        for i, c in enumerate(colors):
            print(f"  [{i+1}] {c}")

        if colors:
            result["suggested_primary"] = colors[0]
            print(f"\n→ Suggested primary color: {colors[0]}")
            print(f'  Use: --primary-color "{colors[0]}"')

    # Write result for other scripts to consume
    out = Path("store_assets/colors.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2))
    print(f"\nSaved → {out}")


if __name__ == "__main__":
    main()
