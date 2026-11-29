package io.github.jqssun.displayextend.job;

import android.content.Context;
import android.content.SharedPreferences;
import io.github.jqssun.displayextend.Pref;
import rikka.shizuku.Shizuku;
import android.hardware.display.DisplayManager;
import android.hardware.input.IInputManager;
import android.hardware.input.InputManager;
import android.os.Handler;
import android.os.Looper;
import android.view.Display;
import android.view.DisplayAddress;
import android.view.DisplayInfo;
import android.view.InputDevice;
import io.github.jqssun.displayextend.State;
import io.github.jqssun.displayextend.shizuku.ServiceUtils;
import io.github.jqssun.displayextend.shizuku.ShizukuUtils;
import java.util.HashMap;
import java.util.Map;

/**
 * Integration candidate for Extend v0.0.27, not a standalone APK.
 * One owner, one selected physical HDMI. No Activity launches or key injection.
 * Call start/stop/permissionsChanged on the main thread from the owning service.
 */
public final class GamepadAutoRouter implements
    DisplayManager.DisplayListener, InputManager.InputDeviceListener {
  private static final int MAX_ATTEMPTS = 3;
  private final SharedPreferences settings;
  private final DisplayManager displays;
  private final InputManager inputs;
  private final Handler handler = new Handler(Looper.getMainLooper());
  private final Map<String, String> applied = new HashMap<>();
  private boolean running;
  private int remaining;
  private final Shizuku.OnBinderReceivedListener binderReceived = () -> handler.post(this::permissionsChanged);
  private final Shizuku.OnBinderDeadListener binderDead = () -> handler.post(() -> applied.clear());
  private final Shizuku.OnRequestPermissionResultListener permissionResult = (code, result) -> handler.post(this::permissionsChanged);
  private final SharedPreferences.OnSharedPreferenceChangeListener settingChanged = (prefs, key) -> {
    if (Pref.KEY_AUTO_BIND_INPUT.equals(key)) handler.post(this::permissionsChanged);
  };
  // A product-defined selector may be injected later for multi-HDMI setups.
  private final Runnable reconcileJob = this::reconcile;

  public GamepadAutoRouter(Context context) {
    settings = context.getSharedPreferences("settings", Context.MODE_PRIVATE);
    displays = context.getSystemService(DisplayManager.class);
    inputs = context.getSystemService(InputManager.class);
  }

  public void start() {
    if (running) return;
    running = true;
    displays.registerDisplayListener(this, handler);
    inputs.registerInputDeviceListener(this, handler);
    settings.registerOnSharedPreferenceChangeListener(settingChanged);
    Shizuku.addBinderReceivedListenerSticky(binderReceived);
    Shizuku.addBinderDeadListener(binderDead);
    Shizuku.addRequestPermissionResultListener(permissionResult);
    schedule();
  }

  public void stop() {
    if (!running) return;
    running = false;
    handler.removeCallbacks(reconcileJob);
    displays.unregisterDisplayListener(this);
    inputs.unregisterInputDeviceListener(this);
    settings.unregisterOnSharedPreferenceChangeListener(settingChanged);
    Shizuku.removeBinderReceivedListener(binderReceived);
    Shizuku.removeBinderDeadListener(binderDead);
    Shizuku.removeRequestPermissionResultListener(permissionResult);
    // Do not remove unknown mappings: existing Extend/manual bindings may coexist.
    applied.clear();
  }

  public void permissionsChanged() {
    applied.clear();
    schedule();
  }

  @Override public void onDisplayAdded(int id) { schedule(); }
  @Override public void onDisplayRemoved(int id) { schedule(); }
  @Override public void onDisplayChanged(int id) { schedule(); }
  @Override public void onInputDeviceAdded(int id) {
    forget(id);
    schedule();
  }
  @Override public void onInputDeviceRemoved(int id) {
    // Device IDs are transient; reconcile the currently attached descriptors.
    schedule();
  }
  @Override public void onInputDeviceChanged(int id) { schedule(); }

  private void forget(int id) {
    InputDevice device = inputs.getInputDevice(id);
    if (device != null) applied.remove(device.getDescriptor());
  }

  private void schedule() {
    if (!running) return;
    remaining = MAX_ATTEMPTS;
    handler.removeCallbacks(reconcileJob);
    handler.postDelayed(reconcileJob, 500);
  }

  private void retry() {
    if (running && --remaining > 0) handler.postDelayed(reconcileJob, 1500);
  }

  private static boolean isGamepad(InputDevice device) {
    return device != null && device.isExternal() && !device.isVirtual()
        && (device.supportsSource(InputDevice.SOURCE_GAMEPAD)
            || device.supportsSource(InputDevice.SOURCE_JOYSTICK));
  }

  private void reconcile() {
    if (!running || !settings.getBoolean(Pref.KEY_AUTO_BIND_INPUT, true)
        || !ShizukuUtils.hasPermission()) return;
    try {
      DisplayInfo hdmi = null;
      for (Display display : displays.getDisplays()) {
        if (display.getDisplayId() == Display.DEFAULT_DISPLAY) continue;
        DisplayInfo info = ServiceUtils.getDisplayManager().getDisplayInfo(display.getDisplayId());
        // Known target-device naming + physical-address check; no private mirror displays.
        if (info == null || !(info.address instanceof DisplayAddress.Physical)
            || !display.getName().toLowerCase(java.util.Locale.ROOT).contains("hdmi")
            || info.uniqueId == null) continue;
        if (hdmi != null) {
          State.log("gamepad router: multiple HDMI displays; explicit selection required");
          return;
        }
        hdmi = info;
      }
      Map<String, InputDevice> attached = new HashMap<>();
      for (int id : inputs.getInputDeviceIds()) {
        InputDevice device = inputs.getInputDevice(id);
        if (isGamepad(device)) attached.put(device.getDescriptor(), device);
      }
      applied.keySet().retainAll(attached.keySet());
      if (hdmi == null) {
        // No automatic clearing of mappings owned by other components.
        applied.clear();
        return;
      }
      final String target = String.valueOf(hdmi.uniqueId);
      IInputManager service = ServiceUtils.getInputManager();
      boolean failed = false;
      for (Map.Entry<String, InputDevice> item : attached.entrySet()) {
        String descriptor = item.getKey();
        if (target.equals(applied.get(descriptor))) continue;
        try {
          // Existing descriptor association setter is used directly. No blind remove/add.
          service.addUniqueIdAssociationByDescriptor(descriptor, target);
          applied.put(descriptor, target);
          State.log("gamepad router: association requested for " + item.getValue().getName());
        } catch (Exception | LinkageError e) {
          failed = true;
          State.log("gamepad router: association failed: " + e.getClass().getSimpleName());
        }
      }
      if (failed) retry();
    } catch (Exception | LinkageError e) {
      State.log("gamepad router: reconcile failed: " + e.getClass().getSimpleName());
      retry();
    }
  }
}
