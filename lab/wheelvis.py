"""Where the turn of a wheel goes that is sent to one window, while the real mouse is somewhere else. Runs only on a machine of GitHub's."""
import sys, os, time, threading, subprocess, http.server, ctypes as c
if os.environ.get("RUNNER_ENVIRONMENT") != "github-hosted": raise SystemExit("only on a machine of GitHub's: it moves the real mouse")
sys.coinit_flags = 0
sys.path[:0] = [os.path.abspath("src"), os.path.abspath("lab")]
import lab_chrome as lc, native, page
hands = None
from ctypes import wintypes as w
u = c.windll.user32
HTML = b"<!doctype html><title>Boxes</title><button>Go</button>" + b"".join(b"<p>line %d</p>" % i for i in range(300))
class S(http.server.BaseHTTPRequestHandler):
    def do_GET(s): s.send_response(200); s.send_header("Content-Type", "text/html"); s.end_headers(); s.wfile.write(HTML)
    def log_message(s, *a): pass
v = http.server.ThreadingHTTPServer(("127.0.0.1", 0), S); threading.Thread(target=v.serve_forever, daemon=True).start(); base = f"http://127.0.0.1:{v.server_port}/"
p, B = lc.start(hands, base + "mine"); time.sleep(3)
def wins():
    out = []
    def f(x, _):
        q = w.DWORD(); u.GetWindowThreadProcessId(w.HWND(x), c.byref(q))
        if q.value == p.pid and native.kind(x) == native.kind(B) and u.IsWindowVisible(w.HWND(x)) and u.GetWindowTextLengthW(w.HWND(x)): out.append(x)
        return True
    u.EnumWindows(native.PROC(f), 0); return out
lc.window(base + "his"); time.sleep(4)
A = next(x for x in wins() if x != B); tab = lambda n: lc.Tab(next(x["webSocketDebuggerUrl"] for x in lc.pages() if x["url"].endswith(n))); TA, TB = tab("/his"), tab("/mine")
W, H = u.GetSystemMetrics(0), u.GetSystemMetrics(1); print("WHEEL screen", W, H, os.environ.get("TERPPILOT_BROWSER", "chrome"))
u.SetWindowPos(w.HWND(A), None, 0, 0, W // 2, H * 6 // 10, 0x14); u.SetWindowPos(w.HWND(B), None, W // 2, 0, W // 2, H * 6 // 10, 0x14)
open("cover.py", "w").write("import tkinter as t\nr = t.Tk(); r.title('Other'); r.geometry('%dx%d+0+%d'); r.mainloop()\n" % (W, H // 4, H * 7 // 10))
subprocess.Popen([sys.executable, "cover.py"]); time.sleep(3); O = u.FindWindowW(None, "Other")
def mid(h): r = w.RECT(); u.GetWindowRect(w.HWND(h), c.byref(r)); return (r.left + r.right) // 2, (r.top + r.bottom) // 2 + 60 * (h != O)
def wheel(h, a, n=5):
    x, y = mid(h)
    for _ in range(n): u.PostMessageW(w.HWND(h), 0x20A, a, (y & 0xFFFF) << 16 | x & 0xFFFF); time.sleep(.05)
    time.sleep(1.2)
def at(h): x, y = mid(h); u.SetCursorPos(x, y); time.sleep(.3)
def go(what, over, to=B):
    for t in (TA, TB): t.js("scrollTo(0,0)")
    time.sleep(.3); at(over); wheel(to, (-120 & 0xFFFF) << 16); pt = w.POINT(); u.GetCursorPos(c.byref(pt)); print(f"WHEEL for mine, {what}: mine {TB.js('scrollY')}, his {TA.js('scrollY')}, mouse at {(pt.x, pt.y)}, spot {mid(to)}", flush=True)
go("the mouse over mine", B); go("the mouse over his window of the same browser", A); go("the mouse over another program", O)
u.SetWindowPos(w.HWND(A), w.HWND(0), W // 2, 0, W // 2, H * 6 // 10, 0x10); time.sleep(1); go("covered by his window, the mouse there", A); go("covered by his window, the mouse over another program", O)
u.SetWindowPos(w.HWND(A), w.HWND(0), 0, 0, W // 2, H * 6 // 10, 0x10); u.SetWindowPos(w.HWND(O), w.HWND(-1), W // 2, 0, W // 2, H * 6 // 10, 0x10); time.sleep(1); go("covered by another program, the mouse there", O); go("covered by another program, the mouse over his window", A)
P = page.Page(hands, p.pid, B, None); P.read()
from roll import Roll
u.SetWindowPos(w.HWND(O), w.HWND(-1), 0, H * 7 // 10, W, H // 4, 0x10); time.sleep(1)
for what, over in (("the mouse over mine", B), ("the mouse over his window", A), ("the mouse over another program", O)):
    for t in (TA, TB): t.js("scrollTo(0,0)")
    time.sleep(.3); at(over); r = Roll(lambda why: None)
    try: r.start(P); why = ""
    except RuntimeError as e: why = str(e)
    time.sleep(1.5); r.stop(); print(f"WHEEL start scrolling, {what}: mine {TB.js('scrollY')}, his {TA.js('scrollY')} {why}", flush=True)
lc.stop() if hasattr(lc, "stop") else None; sys.stdout.flush(); os._exit(0)
