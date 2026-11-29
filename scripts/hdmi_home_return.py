#!/usr/bin/env python3
"""Samsung HDMI Home return prototype: observe only Home policy events, never kill games."""
import argparse
import pathlib
import re
import subprocess
import time
import fcntl
from hdmi_autolaunch import adb, detect, foreground_component, launch, log, FRONTENDS, HEADER

EVENT = re.compile(r"interceptKeyTi code=3 down=(true|false) repeatCount=(\d+) displayId=(\d+) interactive=true\b")
DEFAULT_GAMES = ("org.nx2a.supermarioodyssey", "dev.eden.eden_emulator")

def active_package(data, display):
    matches = list(HEADER.finditer(data))
    for i, match in enumerate(matches):
        if int(match.group(1)) != display:
            continue
        body = data[match.end():matches[i+1].start() if i+1 < len(matches) else len(data)]
        line = next((s for s in body.splitlines() if "topResumedActivity=" in s), "")
        pkg = re.search(r"\bu\d+\s+([A-Za-z0-9_.]+)/", line)
        return pkg.group(1) if pkg else None
    return None

def self_test():
    assert EVENT.search("D/PhoneWindowManagerExt: interceptKeyTi code=3 down=false repeatCount=0 displayId=41 interactive=true").groups() == ("false","0","41")
    assert not EVENT.search("interceptKeyTi code=96 down=false repeatCount=0 displayId=41 interactive=true")
    assert not EVENT.search("interceptKeyTq code=3 down=false repeatCount=0 displayId=41 interactive=true")
    assert active_package("Display #41 (activities from top to bottom):\n topResumedActivity=ActivityRecord{abc u0 org.nx2a.supermarioodyssey/android.app.NativeActivity t86}",41) == DEFAULT_GAMES[0]
    print("self-test PASS")

def watch(serial, games):
    # -T 1 follows new lines after at most one historic line; require paired down/up.
    while True:
        downs = {}
        last = 0
        proc = None
        try:
            proc = subprocess.Popen(["adb","-s",serial,"logcat","-T","1","-v","brief","-s","PhoneWindowManagerExt:D","*:S"],
                                    stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, bufsize=1)
            log("Home observer connected (HDMI only)")
            for line in proc.stdout:
                m = EVENT.search(line)
                if not m:
                    continue
                down, repeat, display = m.groups()
                d = int(display)
                if d <= 1:
                    continue
                now = time.monotonic()
                if down == "true":
                    if repeat == "0":
                        downs[d] = now
                    continue
                began = downs.pop(d, None)
                if began is None or now - began > 0.8 or now - last < 1.5:
                    continue
                last = now
                try:
                    if d not in detect(serial):
                        continue
                    state = adb(serial,"shell","dumpsys","activity","activities")
                    pkg = active_package(state,d)
                    if pkg not in games:
                        continue
                    # Samsung policy already handled the key; wait briefly then restore only
                    # if the same game is still frontmost. No key suppression or force-stop.
                    time.sleep(0.35)
                    if d not in detect(serial):
                        continue
                    state = adb(serial,"shell","dumpsys","activity","activities")
                    if active_package(state,d) != pkg:
                        continue
                    log(f"HDMI {d}: short Home on managed game; restoring Jarn")
                    log(f"HDMI {d}: Home restore {'PASS' if launch(serial,d) else 'FAILED'}")
                except (subprocess.SubprocessError,OSError,RuntimeError) as e:
                    log(f"Home restore error: {e}")
        except (OSError,subprocess.SubprocessError) as e:
            log(f"Home observer error: {e}")
        finally:
            if proc is not None:
                proc.terminate()
                try:
                    proc.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()
        time.sleep(3)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--serial",default="127.0.0.1:5555")
    p.add_argument("--game",action="append",default=None,help="Managed game package; repeat to specify allowlist")
    p.add_argument("--self-test",action="store_true")
    args = p.parse_args()
    if args.self_test:
        self_test()
        return 0
    path=pathlib.Path.home()/".local/state/hdmi-game-center/home.lock"
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("a+") as lock:
        try:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:
            log("another Home observer is running")
            return 2
        watch(args.serial, set(args.game or DEFAULT_GAMES))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

