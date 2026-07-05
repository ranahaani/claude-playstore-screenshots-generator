#!/usr/bin/env python3
"""
Play Store asset generator — multi-provider image generation.

Supported providers:
  vertex    — Google Vertex AI Imagen 3 Fast (~$0.02/image, needs service account JSON)
  aistudio  — Google AI Studio API key (free tier available)
  replicate — Replicate.com (pay-per-use, no GCP needed)

Usage:
  python generate_assets.py --provider vertex --key /path/to/key.json --project my-project-id
  python generate_assets.py --provider aistudio --api-key AIza...
  python generate_assets.py --provider replicate --api-key r8_...
  python generate_assets.py --app-name "MyApp" --primary-color "#2563EB"
"""
import argparse
import os
import sys
from pathlib import Path


def _vertex_client(key_file: str, project_id: str):
    from google import genai
    from google.oauth2 import service_account
    creds = service_account.Credentials.from_service_account_file(
        key_file, scopes=["https://www.googleapis.com/auth/cloud-platform"]
    )
    return genai.Client(vertexai=True, project=project_id, location="us-central1", credentials=creds)


def _aistudio_client(api_key: str):
    from google import genai
    return genai.Client(api_key=api_key)


def generate_google(client, prompt: str, output_path: str, aspect: str = "1:1") -> str:
    from google.genai import types
    import warnings; warnings.filterwarnings("ignore")
    resp = client.models.generate_images(
        model="imagen-3.0-fast-generate-001",
        prompt=prompt,
        config=types.GenerateImagesConfig(
            number_of_images=1,
            aspect_ratio=aspect,
            output_mime_type="image/jpeg",
        ),
    )
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "wb") as f:
        f.write(resp.generated_images[0].image.image_bytes)
    print(f"  ✓ {output_path}")
    return output_path


def generate_replicate(api_key: str, prompt: str, output_path: str, aspect: str = "1:1") -> str:
    import replicate, requests
    os.environ["REPLICATE_API_TOKEN"] = api_key
    output = replicate.run(
        "black-forest-labs/flux-schnell",
        input={"prompt": prompt, "aspect_ratio": aspect, "output_format": "jpg"},
    )
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "wb") as f:
        f.write(requests.get(output[0]).content)
    print(f"  ✓ {output_path}")
    return output_path


def build_prompts(app_name: str, primary_color: str, tagline: str = "") -> dict:
    tag = f" Tagline: '{tagline}'." if tagline else ""
    return {
        "icon": (
            f"App icon for '{app_name}'. Minimal flat design, {primary_color} as dominant color, "
            f"white background, clean geometric shape representing the app concept. "
            f"Professional Play Store icon style. Absolutely NO text, NO letters, NO words.",
            "1:1",
        ),
        "feature_graphic": (
            f"Google Play Store feature graphic banner for '{app_name}'.{tag} "
            f"Wide cinematic layout, {primary_color} gradient background, "
            f"app concept illustrated centrally, modern marketing style. "
            f"Absolutely NO text overlay.",
            "16:9",
        ),
        "screenshot_1": (
            f"Google Play Store phone screenshot mockup for '{app_name}' home screen. "
            f"Modern Android UI, {primary_color} primary color, clean professional interface, "
            f"realistic phone frame. High quality marketing screenshot.",
            "9:16",
        ),
        "screenshot_2": (
            f"Google Play Store phone screenshot mockup for '{app_name}' feature detail screen. "
            f"Modern Android UI, {primary_color} accent, content-rich layout. "
            f"Realistic Android phone frame.",
            "9:16",
        ),
        "screenshot_3": (
            f"Google Play Store phone screenshot mockup for '{app_name}' settings or profile screen. "
            f"Clean minimal Android UI, {primary_color} highlights. Realistic phone frame.",
            "9:16",
        ),
    }


def main():
    parser = argparse.ArgumentParser(description="Generate Play Store assets")
    parser.add_argument("--provider", choices=["vertex", "aistudio", "replicate"], default="vertex")
    parser.add_argument("--key", help="Vertex AI service account JSON path OR Replicate API key")
    parser.add_argument("--api-key", help="AI Studio or Replicate API key")
    parser.add_argument("--project", help="GCP project ID (Vertex only)")
    parser.add_argument("--app-name", default="My App", help="App name for prompts")
    parser.add_argument("--primary-color", default="#2563EB", help="Primary brand color hex")
    parser.add_argument("--tagline", default="", help="Optional short tagline")
    parser.add_argument("--output-dir", default="store_assets", help="Output directory")
    parser.add_argument("--assets", nargs="+",
                        choices=["icon", "feature_graphic", "screenshot_1", "screenshot_2", "screenshot_3", "all"],
                        default=["all"], help="Which assets to generate")
    args = parser.parse_args()

    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)

    prompts = build_prompts(args.app_name, args.primary_color, args.tagline)
    targets = list(prompts.keys()) if "all" in args.assets else args.assets

    print(f"\n🎨 Generating {len(targets)} asset(s) for '{args.app_name}' via {args.provider}\n")

    if args.provider == "vertex":
        if not args.key or not args.project:
            print("ERROR: --key (service account JSON) and --project required for vertex provider")
            sys.exit(1)
        client = _vertex_client(args.key, args.project)
        fn = lambda prompt, path, aspect: generate_google(client, prompt, path, aspect)

    elif args.provider == "aistudio":
        api_key = args.api_key or os.environ.get("GEMINI_API_KEY")
        if not api_key:
            print("ERROR: --api-key or GEMINI_API_KEY env var required for aistudio provider")
            sys.exit(1)
        client = _aistudio_client(api_key)
        fn = lambda prompt, path, aspect: generate_google(client, prompt, path, aspect)

    elif args.provider == "replicate":
        api_key = args.api_key or args.key or os.environ.get("REPLICATE_API_TOKEN")
        if not api_key:
            print("ERROR: --api-key or REPLICATE_API_TOKEN env var required for replicate provider")
            sys.exit(1)
        fn = lambda prompt, path, aspect: generate_replicate(api_key, prompt, path, aspect)

    for name in targets:
        prompt, aspect = prompts[name]
        output_path = str(out / f"{name}.jpg")
        fn(prompt, output_path, aspect)

    print(f"\n✅ Done. Assets saved to: {out}/")
    print("\nPlay Console upload checklist:")
    print("  icon.jpg            → App icon (resize to 512×512 PNG)")
    print("  feature_graphic.jpg → Feature graphic (crop to 1024×500)")
    print("  screenshot_*.jpg    → Phone screenshots (min 2, max 8)")


if __name__ == "__main__":
    main()
