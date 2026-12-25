"""He types in another program and holds shift, ctrl or alt there: what do keys and shortcuts for a browser behind it arrive as? shiftvis.py: only on a machine of GitHub's, it presses real keys."""
import os, sys, time, json, threading, http.server, subprocess
REAL = os.environ.get("RUNNER_ENVIRONMENT") == "github-hosted"          # real keys only there
sys.path[:0] = [os.path.abspath("src"), os.path.abspath("lab")]
import page, lab_chrome as lc, native
from hands import Hands
u = native.u
PAGE = b"""<!doctype html><meta charset=utf-8><title>Keys</title><input id=a value="one two"><input id=b><script>window.LOG=[];addEventListener('keydown',e=>{LOG.push((e.ctrlKey?'ctrl+':'')+(e.shiftKey?'shift+':'')+(e.altKey?'alt+':'')+e.key);if(e.key=='Tab'||e.key=='Enter')e.preventDefault()},true);a.focus()</script>"""
class Q(http.server.BaseHTTPRequestHandler):
    def do_GET(self): self.send_response(200); self.send_header("Content-Type", "text/html"); self.end_headers(); self.wfile.write(PAGE)
    def log_message(self, *a): pass
web = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Q); threading.Thread(target=web.serve_forever, daemon=True).start(); at = f"http://127.0.0.1:{web.server_port}/"
h = Hands("shiftvis"); his = None
try:
    p, hwnd = lc.start(h, at); time.sleep(2.5); tab = lc.Tab(next(x for x in lc.pages() if at in x["url"])["webSocketDebuggerUrl"])
    his = subprocess.Popen([sys.executable, "-c", "import tkinter as t; r=t.Tk(); r.title('His'); r.geometry('500x200+900+700'); e=t.Text(r); e.pack(); e.focus_force(); r.lift(); r.attributes('-topmost',1); r.after(300, e.focus_force); import ctypes; r.bind('<Button-1>', lambda e: print('lock', ctypes.windll.user32.SystemParametersInfoW(0x2001, 0, ctypes.c_void_p(200000), 0), flush=True)); r.mainloop()"]); time.sleep(2)
    g = page.Page(h, p.pid, hwnd); g.app = "chrome.exe"; g.read()
    front = u.GetForegroundWindow(); print("browser", hwnd, "in front", front, native.title(front))
    if REAL and front == hwnd:                       # a press into his window, as he would do it
        r = native.w.RECT(); x = u.FindWindowW(None, "His"); u.GetWindowRect(native.w.HWND(x), native.c.byref(r)); u.SetCursorPos(r.left + 60, r.top + 60); u.mouse_event(2, 0, 0, 0, 0); u.mouse_event(4, 0, 0, 0, 0); time.sleep(.5); print("now", native.title(u.GetForegroundWindow()))
    js = lambda x: json.loads(tab.js(f"JSON.stringify({x})"))
    def run(name):
        out = {}
        for what, do in (("enter", lambda: g.key("enter")), ("tab", lambda: g.key("tab")), ("left", lambda: g.key("left")), ("ctrl+a", lambda: g.chord("ctrl+a")), ("enter again", lambda: g.key("enter")), ("shift+tab", lambda: g.chord("shift+tab")), ("tab again", lambda: g.key("tab")), ("escape", lambda: g.chord("escape"))):
            tab.js("LOG.length=0;a.focus();1")
            try: do()
            except Exception as e: out[what] = repr(e)[:80]; continue
            time.sleep(.12); out[what] = js("LOG")
        for what, do in (("letters", lambda: g.chars("Hi there")), ("letters, then enter", lambda: (g.chars("Bye now"), g.key("enter")))):
            tab.js("LOG.length=0;a.value='';a.focus();1")
            try: do()
            except Exception as e: out[what] = repr(e)[:80]; print("   front then", who()); continue
            time.sleep(.15); v, l = js("a.value"), js("LOG"); want = "Hi there" if what == "letters" else "Bye now"
            if v != want or l != (["Enter"] if "enter" in what else []): out[what] = [v, l]
        bad = {k: v for k, v in out.items() if k.startswith("letters") or isinstance(v, str) or [x.lower() for x in v] != [{"left": "arrowleft"}.get(k.replace(" again", ""), k.replace(" again", ""))]}
        print("BAD " if bad else "good", name, bad or ""); sys.stdout.flush()
    press = lambda k, up=0: u.keybd_event(k, u.MapVirtualKeyW(k, 0), 2 * up, 0)
    def into():                                      # the cursor into the page: a browser that just started may have it in the address field
        g.read(); r = next(x for x in g.rows.values() if x.get("web") and x["role"] in ("Edit", "ComboBox")); g.click(r); time.sleep(.4)
    into(); print("tapped in", js("[document.hasFocus(), document.activeElement.id]"))
    who = lambda: (u.GetForegroundWindow(), native.title(u.GetForegroundWindow()), u.GetWindowThreadProcessId(u.GetForegroundWindow(), None), "browser thread", u.GetWindowThreadProcessId(native.w.HWND(hwnd), None))
    print("front after the tap", who())
    def back():                                      # he clicks into his own window again
        r = native.w.RECT(); x = u.FindWindowW(None, "His"); u.GetWindowRect(native.w.HWND(x), native.c.byref(r)); u.SetCursorPos(r.left + 60, r.top + 60); u.mouse_event(2, 0, 0, 0, 0); u.mouse_event(4, 0, 0, 0, 0); time.sleep(.5); u.keybd_event(65, 0, 0, 0); u.keybd_event(65, 0, 2, 0); time.sleep(.2); a = native.c.c_uint(); u.SystemParametersInfoW(0x2000, 0, native.c.byref(a), 0); x = who(); into(); print("front after his click", x[1], "and after our tap", who()[1], "lock", a.value)
    run("nothing held"); print("front after the first keys", who())
    if REAL: back(); run("nothing held, his window in front"); print("front after those keys", who()[1])
    print(g.fox, g.url, js("[document.hasFocus(), document.activeElement.id, document.visibilityState]"), [t["label"] for t in g.tabs])
    if not REAL: raise SystemExit
    for name, k in (("shift", 0x10), ("ctrl", 0x11), ("alt", 0x12), ("shift", 0xA1)):
        back(); press(k); time.sleep(.15); run(f"{name} held in his window"); print("front", who()[1]); press(k, 1); time.sleep(.15); run(f"{name} let go again")
    back(); press(0x10); time.sleep(.1); g.chord("ctrl+a"); press(0x10, 1); time.sleep(.1); run("shift was held only during one shortcut")
    press(0x14); press(0x14, 1); time.sleep(.1); run("caps lock on"); press(0x14); press(0x14, 1)
finally:
    his and his.kill(); lc.stop(); web.shutdown(); h.close()
sys.stdout.flush(); os._exit(0)
