#!/usr/bin/env python3
"""Apply the gamepad router to a clean Extend v0.0.27 checkout. No install."""
import argparse
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = Path("app/src/main/java/io/github/jqssun/displayextend")
SERVICE = BASE / "TouchpadAccessibilityService.java"
ROUTER = BASE / "job/GamepadAutoRouter.java"

def replace_once(text, before, after):
    if text.count(before) != 1:
        raise ValueError("upstream changed or patch already applied: " + before)
    return text.replace(before, after, 1)

def patch(text):
    text = replace_once(text, "import io.github.jqssun.displayextend.shizuku.PermissionManager;",
        "import io.github.jqssun.displayextend.job.GamepadAutoRouter;\nimport io.github.jqssun.displayextend.shizuku.PermissionManager;")
    text = replace_once(text, "  private static TouchpadAccessibilityService instance;",
        "  private static TouchpadAccessibilityService instance;\n  private GamepadAutoRouter gamepadRouter;")
    text = replace_once(text, "    instance = this;\n    State.log",
        "    instance = this;\n    if (gamepadRouter == null) gamepadRouter = new GamepadAutoRouter(this);\n    gamepadRouter.start();\n    State.log")
    text = replace_once(text, "  public boolean onUnbind(Intent intent) {\n",
        "  public boolean onUnbind(Intent intent) {\n    stopGamepadRouter();\n")
    text = replace_once(text, "  public boolean showCursor(int displayId, int iconRes) {",
        "  private void stopGamepadRouter() {\n    if (gamepadRouter != null) {\n      gamepadRouter.stop();\n      gamepadRouter = null;\n    }\n  }\n\n  @Override\n  public void onDestroy() {\n    stopGamepadRouter();\n    super.onDestroy();\n  }\n\n  public boolean showCursor(int displayId, int iconRes) {")
    # Allow a separately signed debug APK to use its own accessibility component.
    text = replace_once(text, 'String newService = "io.github.jqssun.displayextend/.TouchpadAccessibilityService";',
        "String newService = new ComponentName(context, TouchpadAccessibilityService.class).flattenToString();")
    return text

def main():
    p = argparse.ArgumentParser()
    p.add_argument("upstream", type=Path)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    root = args.upstream.resolve()
    service = root / SERVICE
    router = root / ROUTER
    gradle = root / "app/build.gradle"
    if 'versionName = "0.0.27"' not in gradle.read_text():
        raise SystemExit("Expected Extend v0.0.27")
    if router.exists():
        raise SystemExit("Router already exists; use a clean checkout")
    result = patch(service.read_text())
    source = (HERE / "GamepadAutoRouter.java").read_text()
    # Debug-only suffix: coexist with official APK, no signing conflict.
    original = gradle.read_text()
    build = replace_once(original, "    buildTypes {", '    buildTypes {\n        debug {\n            applicationIdSuffix ".gamepadtest"\n            versionNameSuffix "-gamepadtest"\n        }')
    if not args.check:
        service.write_text(result)
        router.write_text(source)
        gradle.write_text(build)
    print("Patch anchors validated" if args.check else "Patch applied (debug APK only; no device changes)")

if __name__ == "__main__":
    main()
