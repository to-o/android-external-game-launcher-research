#!/usr/bin/env python3
"""HDMI edge-triggered Jarn launcher. Run on phone's local ADB host."""
import argparse
import datetime
import fcntl
import pathlib
import re
import subprocess
import sys
import time

COMPONENT = "jr.brian.home/jr.brian.jarnfe.shell.JarnStageActivity"
FRONTENDS = ("jr.brian.jarnfe.shell.JarnStageActivity",
             "jr.brian.jarnfe.shell.JarnDeckActivity")
DISPLAY = re.compile(r'mBaseDisplayInfo=DisplayInfo\{"([^"]+)", displayId (\d+),([^\n]*)')
HEADER = re.compile(r"^\s*Display #(\d+)\s*\(", re.M)

def hdmi_ids(data):
    return sorted({int(m.group(2)) for m in DISPLAY.finditer(data)
                   if "hdmi" in m.group(1).lower()
                   and "FLAG_PRESENTATION" in m.group(3)
                   and "FLAG_TRUSTED" in m.group(3)
                   and int(m.group(2)) > 1})

def foreground_component(data, display):
    matches = list(HEADER.finditer(data))
    for i, m in enumerate(matches):
        if int(m.group(1)) == display:
            body = data[m.end():matches[i+1].start() if i+1 < len(matches) else len(data)]
            line = next((line for line in body.splitlines() if "topResumedActivity=" in line), "")
            return next((name for name in FRONTENDS if name in line), None)
    return None

def foreground(data, display):
    return foreground_component(data, display) is not None

def log(message):
    print(datetime.datetime.now().astimezone().isoformat(timespec="seconds"), message, flush=True)

def adb(serial, *args):
    result = subprocess.run(["adb", "-s", serial, *args], capture_output=True,
                            text=True, timeout=15, check=True)
    return result.stdout

def detect(serial):
    data = adb(serial, "shell", "dumpsys", "display")
    if "mBaseDisplayInfo=DisplayInfo" not in data:
        raise RuntimeError("display dump incomplete")
    return tuple(hdmi_ids(data))

def show_deck(serial, display):
    # Deck is not exported; use Jarn's own X (Switch Screen) action.
    # Apps is persisted by Jarn itself (JarnDeckTabMemory.kt).
    if display not in detect(serial):
        return False
    current = foreground_component(adb(serial, "shell", "dumpsys", "activity", "activities"), display)
    if current == FRONTENDS[1]:
        log(f"HDMI {display}: Deck foreground (last tab restored by Jarn)")
        return True
    if current != FRONTENDS[0]:
        log(f"HDMI {display}: Stage not foreground; skip switch")
        return False
    adb(serial, "shell", "input", "-d", str(display), "keyevent", "99")
    for _ in range(4):
        time.sleep(1)
        if display not in detect(serial):
            return False
        if foreground_component(adb(serial, "shell", "dumpsys", "activity", "activities"), display) == FRONTENDS[1]:
            log(f"HDMI {display}: verified Deck foreground (last tab restored by Jarn)")
            return True
    log(f"HDMI {display}: Deck verification failed; no repeated switch")
    return False

def launch(serial, display):
    if display not in detect(serial):
        log(f"HDMI {display} vanished; skip")
        return False
    if foreground(adb(serial, "shell", "dumpsys", "activity", "activities"), display):
        return show_deck(serial, display)
    out = adb(serial, "shell", "am", "start", "-W", "--display", str(display),
              "--windowingMode", "1", "-n", COMPONENT)
    log(f"HDMI {display}: " + " | ".join(line.strip() for line in out.splitlines()
                                        if line.startswith(("Status:", "Activity:", "TotalTime:", "Warning:", "Error:"))))
    for _ in range(5):
        time.sleep(1)
        if display not in detect(serial):
            return False
        if foreground(adb(serial, "shell", "dumpsys", "activity", "activities"), display):
            return show_deck(serial, display)
    log(f"HDMI {display}: foreground verification failed; no repeated launch")
    return False

def size_info(data):
    physical = re.search(r"Physical size:\s*(\d+)x(\d+)", data)
    override = re.search(r"Override size:\s*(\d+)x(\d+)", data)
    if not physical:
        raise RuntimeError("physical size unavailable")
    return tuple(map(int, physical.groups())), tuple(map(int, override.groups())) if override else None

def apply_resolution(serial, display):
    # Only adjust newly attached UHD-class HDMI displays, not inner or virtual screens.
    if display not in detect(serial):
        return False
    physical, override = size_info(adb(serial, "shell", "wm", "size", "-d", str(display)))
    if physical[0] < 3840 or physical[1] < 2160:
        return True
    if override == (1920, 1080):
        log(f"HDMI {display}: 1080p override already set")
        return True
    if display not in detect(serial):
        return False
    adb(serial, "shell", "wm", "size", "1920x1080", "-d", str(display))
    _, actual = size_info(adb(serial, "shell", "wm", "size", "-d", str(display)))
    log(f"HDMI {display}: 1080p override {'verified' if actual == (1920, 1080) else 'FAILED'} (physical {physical[0]}x{physical[1]})")
    return actual == (1920, 1080)

def on_attach(serial, display):
    # One UI may ignore wm size on a freshly connected display without an activity.
    # Initialize the frontend before retrying; never force-stop games.
    ready = apply_resolution(serial, display)
    shown = launch(serial, display)
    if not shown:
        log(f"HDMI {display}: frontend not verified")
        return False
    for delay in (1, 2, 3):
        time.sleep(delay)
        if display not in detect(serial):
            return False
        state = adb(serial, "shell", "dumpsys", "activity", "activities")
        if not foreground(state, display):
            log(f"HDMI {display}: frontend no longer foreground; skip resolution retry")
            return ready
        ready = apply_resolution(serial, display)
        if ready:
            return True
    log(f"HDMI {display}: resolution still not verified after frontend initialization")
    return False

def self_test():
    assert size_info("Physical size: 3840x2160\nOverride size: 1920x1080") == ((3840,2160),(1920,1080))
    assert size_info("Physical size: 2560x1440") == ((2560,1440),None)
    assert hdmi_ids('mBaseDisplayInfo=DisplayInfo{"HDMI 屏幕", displayId 23, FLAG_PRESENTATION, FLAG_TRUSTED\n'
                    'mBaseDisplayInfo=DisplayInfo{"内置屏幕", displayId 1, FLAG_PRESENTATION, FLAG_TRUSTED\n'
                    'mBaseDisplayInfo=DisplayInfo{"Virtual", displayId 24, FLAG_PRESENTATION, FLAG_TRUSTED') == [23]
    assert hdmi_ids('mBaseDisplayInfo=DisplayInfo{"HDMI 屏幕", displayId 6, FLAG_PRESENTATION, FLAG_TRUSTED') == [6]
    assert hdmi_ids('mBaseDisplayInfo=DisplayInfo{"内置屏幕", displayId 0, FLAG_TRUSTED') == []
    assert foreground('Display #23 (activities from top to bottom):\n topResumedActivity=ActivityRecord{abc u0 jr.brian.home/jr.brian.jarnfe.shell.JarnStageActivity t1}\nDisplay #0 (activities from top to bottom):',23)
    assert not foreground('Display #23 (activities from top to bottom):\n topResumedActivity=ActivityRecord{abc u0 game/.Main t1}\nDisplay #0 (activities from top to bottom):\n topResumedActivity=ActivityRecord{abc u0 jr.brian.home/jr.brian.jarnfe.shell.JarnStageActivity t1}',23)
    assert foreground_component('Display #23 (activities from top to bottom):\n topResumedActivity=ActivityRecord{abc u0 jr.brian.home/jr.brian.jarnfe.shell.JarnDeckActivity t1}',23) == FRONTENDS[1]
    # Two consecutive identical samples required; a missing ADB sample never means unplug.
    def edges(samples):
        stable, candidate, count, added = (), None, 0, []
        for sample in samples:
            if sample is None:
                candidate, count = None, 0
                continue
            count = count + 1 if sample == candidate else 1
            candidate = sample
            if count >= 2 and stable != sample:
                added.extend(set(sample) - set(stable))
                stable = sample
        return added
    assert edges([(6,), (6,), (6,), None, (6,), (6,), (), (), (23,), (23,)]) == [6, 23]
    print("self-test PASS")

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--serial", default="127.0.0.1:5555")
    p.add_argument("--interval", type=float, default=3)
    p.add_argument("--once", action="store_true")
    p.add_argument("--self-test", action="store_true")
    p.add_argument("--lock", default=str(pathlib.Path.home()/".local/state/hdmi-game-center/watch.lock"))
    args = p.parse_args()
    if args.self_test:
        self_test()
        return 0
    if args.interval < 1:
        p.error("interval must be >= 1 second")
    path = pathlib.Path(args.lock)
    path.parent.mkdir(parents=True, exist_ok=True)
    lock = path.open("a+")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        log("another watcher is running")
        return 2
    if args.once:
        ids = detect(args.serial)
        log(f"HDMI displays: {ids}")
        return 0 if ids and all(on_attach(args.serial, d) for d in ids) else 1
    log("watch started; UHD HDMI 1080p policy on stable connection only")
    stable, candidate, count = (), None, 0
    error = False
    while True:
        try:
            sample = detect(args.serial)
            if error:
                log("ADB recovered")
                error = False
            count = count + 1 if sample == candidate else 1
            candidate = sample
            if count >= 2 and stable != sample:
                old, stable = stable, sample
                log(f"HDMI change {old} -> {stable}")
                for d in sorted(set(stable) - set(old)):
                    try:
                        on_attach(args.serial, d)
                    except (subprocess.SubprocessError, OSError, RuntimeError) as e:
                        log(f"launch error: {e}")
        except (subprocess.SubprocessError, OSError, RuntimeError) as e:
            candidate, count = None, 0
            if not error:
                log(f"ADB unavailable: {e}")
                error = True
        time.sleep(args.interval)

if __name__ == "__main__":
    sys.exit(main())

