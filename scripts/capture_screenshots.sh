#!/usr/bin/env bash
# Capture Play Store screenshots from a running Android emulator or device.
# Usage: ./capture_screenshots.sh [output_dir] [package_name]
#
# Steps:
#   1. Checks adb connection
#   2. Launches the app
#   3. Prompts you to navigate to each screen, then captures on Enter
#
# Requirements: adb in PATH (part of Android SDK platform-tools)

set -e

OUTPUT_DIR="${1:-store_assets/raw_screenshots}"
PACKAGE="${2:-}"
mkdir -p "$OUTPUT_DIR"

# ── helpers ──────────────────────────────────────────────────────────────────
check_device() {
  if ! adb devices | grep -qE "(emulator|device)\s"; then
    echo "❌ No adb device found. Start an emulator or connect a device first."
    exit 1
  fi
  echo "✓ Device connected: $(adb devices | grep -E '(emulator|device)\s' | head -1 | awk '{print $1}')"
}

boot_wait() {
  echo "⏳ Waiting for boot..."
  until adb shell getprop sys.boot_completed 2>/dev/null | grep -q "1"; do sleep 2; done
  echo "✓ Device ready"
}

launch_app() {
  if [ -n "$PACKAGE" ]; then
    echo "🚀 Launching $PACKAGE..."
    adb shell monkey -p "$PACKAGE" -c android.intent.category.LAUNCHER 1 > /dev/null 2>&1
    sleep 2
    echo "✓ App launched"
  else
    echo "ℹ️  No package specified — launch your app manually before capturing"
  fi
}

capture() {
  local name="$1"
  local path="$OUTPUT_DIR/${name}.png"
  adb exec-out screencap -p > "$path"
  echo "  📸 Saved: $path"
}

# ── main ─────────────────────────────────────────────────────────────────────
echo ""
echo "═══════════════════════════════════════"
echo "  Play Store Screenshot Capture Tool   "
echo "═══════════════════════════════════════"
echo ""

check_device
launch_app

SCREENS=("home" "feature" "detail" "settings" "onboarding")
COUNT=0

echo ""
echo "Navigate to each screen on the device, then press Enter to capture."
echo "Press Ctrl+C when done."
echo ""

for SCREEN in "${SCREENS[@]}"; do
  read -rp "📱 Navigate to '$SCREEN' screen, then press Enter (or 's' to skip): " INPUT
  if [ "$INPUT" = "s" ] || [ "$INPUT" = "S" ]; then
    echo "  ⏭  Skipped $SCREEN"
    continue
  fi
  capture "$(printf '%02d' $((COUNT+1)))_${SCREEN}"
  COUNT=$((COUNT+1))
done

echo ""
echo "✅ Captured $COUNT screenshot(s) in: $OUTPUT_DIR/"
echo ""
ls -la "$OUTPUT_DIR/"
