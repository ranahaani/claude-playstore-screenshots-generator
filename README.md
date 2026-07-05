# claude-playstore-screenshots-generator

A Claude Code skill that automates the full **Google Play Store asset pipeline** for Android and Flutter apps.

Boot your emulator → capture real screenshots → extract brand colors → generate icon, feature graphic, and framed screenshots using AI — all in one command.

```
/play-store-forge
```

---

## What it does

| Step | Action |
|------|--------|
| 1 | Reads your app name, package ID, and brand colors from project files |
| 2 | Checks for a running Android emulator — boots one if needed |
| 3 | Captures screenshots from every key screen via `adb` |
| 4 | Extracts dominant brand colors from screenshots or theme files |
| 5 | Generates Play Store assets using AI image generation |
| 6 | Resizes and crops everything to exact Play Store specs |

**Output ready for Play Console upload:**
- `icon_512.png` — App icon (512×512)
- `feature_graphic_1024x500.jpg` — Feature graphic (1024×500)
- `screenshot_01.jpg` … `screenshot_05.jpg` — Phone screenshots

---

## Requirements

- [Claude Code](https://claude.ai/code) installed
- `adb` in PATH (part of Android SDK platform-tools)
- `python3` with `pip`
- A running Android emulator or connected device
- One of the image generation providers below

---

## Install

### 1. Add the skill to Claude Code

```bash
# Copy the skill to your Claude skills directory
cp -r . ~/.claude/skills/play-store-forge
```

### 2. Install Python dependencies

```bash
# Core (always needed)
pip install Pillow

# Pick your image generation provider:
pip install google-genai google-auth   # Vertex AI or AI Studio
pip install replicate requests         # Replicate
```

### 3. Set up credentials

```bash
cp .env.example .env
# Fill in your API key in .env
```

---

## Image generation providers

### Option A — Google Vertex AI (~$0.02/image) ⭐ Recommended

Best image quality. Needs a GCP project with Vertex AI enabled.

```bash
# 1. Create a service account key in GCP Console:
#    IAM & Admin → Service Accounts → Create → Grant "Vertex AI User" role → Create Key → JSON

python3 scripts/generate_assets.py \
  --provider vertex \
  --key /path/to/service-account.json \
  --project your-gcp-project-id \
  --app-name "My App" \
  --primary-color "#2563EB"
```

### Option B — Google AI Studio (free tier available)

```bash
# Get key at: aistudio.google.com → Get API key

python3 scripts/generate_assets.py \
  --provider aistudio \
  --api-key "AIza..." \
  --app-name "My App" \
  --primary-color "#2563EB"
```

### Option C — Replicate (no GCP required)

```bash
# Get token at: replicate.com → Account → API Tokens

python3 scripts/generate_assets.py \
  --provider replicate \
  --api-key "r8_..." \
  --app-name "My App" \
  --primary-color "#2563EB"
```

---

## Usage

### Full pipeline (recommended)

Open Claude Code in your Android/Flutter project and run:

```
/play-store-forge
```

Claude will walk through every step automatically.

### Run scripts directly

```bash
# 1. Capture screenshots from emulator
chmod +x scripts/capture_screenshots.sh
bash scripts/capture_screenshots.sh store_assets/raw_screenshots com.example.myapp

# 2. Extract brand colors
python3 scripts/extract_colors.py
# Flutter theme:  python3 scripts/extract_colors.py --from-theme lib/theme/tokens.dart
# Android colors: python3 scripts/extract_colors.py --from-xml res/values/colors.xml

# 3. Generate assets (all at once or pick specific ones)
python3 scripts/generate_assets.py \
  --provider aistudio --api-key "AIza..." \
  --app-name "My App" --primary-color "#2563EB" --tagline "Stay Protected" \
  --assets icon feature_graphic screenshot_1 screenshot_2 screenshot_3

# 4. Resize to Play Store specs
python3 scripts/resize_assets.py --all
```

---

## Scripts

| Script | Purpose |
|--------|---------|
| `scripts/generate_assets.py` | AI image generation (Vertex / AI Studio / Replicate) |
| `scripts/capture_screenshots.sh` | Guided adb screenshot capture from emulator |
| `scripts/extract_colors.py` | Brand color extraction from screenshots or source files |
| `scripts/resize_assets.py` | Resize/crop to exact Play Store specs |

---

## Play Store specs

| Asset | Size | Format |
|-------|------|--------|
| App icon | 512 × 512 | PNG |
| Feature graphic | 1024 × 500 | JPG or PNG |
| Phone screenshots | 320–3840px either side | JPG or PNG |

---

## Tips for better AI images

- Always include `Absolutely NO text, NO letters, NO words` for icons
- Use the exact hex color: `deep blue #1D4ED8` not just "blue"
- Add `Play Store icon style`, `flat design`, `minimal` for icon prompts
- Regenerate if you see text artifacts — never retry the exact same prompt

---

## Troubleshooting

| Error | Fix |
|-------|-----|
| `adb: no devices` | Start emulator or connect device |
| `emulator: command not found` | `export PATH=$PATH:$ANDROID_HOME/emulator` |
| `403 PERMISSION_DENIED` (Vertex) | IAM takes ~60s to propagate — wait and retry |
| `ModuleNotFoundError: PIL` | `pip install Pillow` |
| `ModuleNotFoundError: google.genai` | `pip install google-genai google-auth` |

---

## Contributing

PRs welcome. Ideas for improvement:

- [ ] iOS App Store support (Xcode Simulator + App Store specs)
- [ ] Auto-frame screenshots with device mockups
- [ ] Generate Play Store listing copy (short/long description)
- [ ] Support for more image providers (OpenAI DALL-E, Stability AI)
- [ ] Batch generation with multiple style variations

---

## License

MIT — free to use, modify, and distribute.
