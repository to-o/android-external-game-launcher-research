# Extend gamepad routing integration (experimental)

Base: jqssun/android-display-extend tag v0.0.27. This branch is a patch integration, not an upstream fork. The installed official Extend is untouched.

## Build

Use a normal Android build host with JDK 21, Android SDK platform 37, upstream Gradle wrapper and build-tools compatible with upstream AGP 9.4.1.

```sh
git clone --branch v0.0.27 --depth 1 https://github.com/jqssun/android-display-extend.git extend-upstream
python3 prototypes/extend/apply_integration.py extend-upstream --check
python3 prototypes/extend/apply_integration.py extend-upstream
cd extend-upstream
./gradlew :app:assembleDebug
```

The debug application ID is `io.github.jqssun.displayextend.gamepadtest` (separate signing and data). Never use assembleRelease to replace the installed application. Test APK requires separate Shizuku authorization and explicit accessibility-service enablement. Keep the official APK installed. Do not enable both services to manage input concurrently; only test after an independent ADB/recovery channel is verified. Existing hard-coded package integrations beyond the accessibility component have not been fully audited for a suffixed application ID.

## Integration

- TouchpadAccessibilityService owns GamepadAutoRouter. Start in onServiceConnected; stop onUnbind/onDestroy.
- DisplayManager and InputManager listeners coalesce events for 500 ms.
- Existing AutoBindInput preference controls the router. Shizuku binder and permission callbacks reschedule.
- Only external, nonvirtual GAMEPAD/JOYSTICK sources and one selected physical HDMI are accepted; ambiguous multi-HDMI is skipped.
- No Activity launch, simulated input, game termination or default launcher change.

## Remaining blockers before device deployment

- Compile SDK 37 unavailable on the phone; no actual APK or Android compiler verification yet.
- Need authoritative association readback (InputReader dump or supported API), ownership tracking and safe detach cleanup. A successful Binder invocation is NOT evidence of correct routing. The memory cache may miss mappings changed by other components.
- Cached ServiceUtils Binder after Shizuku restart, finite retry under self-generated input change events, background Binder latency and old Extend launch-time all-input binding need integration testing.
- Existing app suffix changes must be tested, including provider, preferences, user service, accessibility enablement and external intents.
- Verify real GameSir and second controller, USB/Bluetooth reconnect, HDMI reconnect, input focus, and controller behavior while scrcpy controls inner display. Confirm no game restart or unintended navigation.
- Never reboot or remove the original service until recovery with broken internal screen is proven.

Patch application validated using the actual v0.0.27 service/build files; duplicate patch rejected. No Android APK installed, no binding changed.
