#!/usr/bin/env python3
"""Headless Chrome screenshot with a hard timeout (Chrome tends to hang on exit here)."""
import os, shutil, signal, subprocess, sys, tempfile, time
url, out, w, h = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
scheme = sys.argv[5] if len(sys.argv) > 5 else "light"
prof = tempfile.mkdtemp(prefix="chrome-shot-")
cmd = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless=new", "--disable-gpu", "--no-first-run",
       f"--user-data-dir={prof}", f"--window-size={w},{h}", "--hide-scrollbars", "--virtual-time-budget=6000",
       f"--force-prefers-color-scheme={scheme}" if False else "--disable-features=Translate", f"--screenshot={out}", url]
p = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
t0 = time.time()
while time.time() - t0 < 45:
    if os.path.exists(out) and os.path.getsize(out) > 2000 and time.time() - t0 > 4:
        break
    if p.poll() is not None:
        break
    time.sleep(0.5)
try:
    os.killpg(os.getpgid(p.pid), signal.SIGKILL)
except Exception:
    pass
shutil.rmtree(prof, ignore_errors=True)
print("screenshot:", out, os.path.getsize(out) if os.path.exists(out) else "MISSING")
