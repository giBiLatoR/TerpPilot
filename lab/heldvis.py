"""Only the part of held_test that is about a key held while the cursor goes elsewhere: about a minute. roam.py [behind|front]"""
import sys, os, threading, time, http.server, subprocess
if os.environ.get("RUNNER_ENVIRONMENT") != "github-hosted": raise SystemExit("only on a machine of GitHub's")
sys.path[:0] = [os.path.abspath("src"), os.path.abspath("lab")]
import page, held_test as t, strokes, json, lab_chrome as lc
from hands import Hands
h = Hands("roam"); h.call("set_agent_cursor_enabled", enabled=False)
class Serve(http.server.BaseHTTPRequestHandler):
    def do_GET(self): self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers(); self.wfile.write((t.LAB / "held.html").read_bytes())
    def log_message(self, *a): pass
port = lc.port(); web = http.server.ThreadingHTTPServer(("127.0.0.1", port), Serve); threading.Thread(target=web.serve_forever, daemon=True).start(); at = f"http://127.0.0.1:{port}/"
try:
    p, hwnd = lc.start(h, at); time.sleep(2.5); tab = lc.Tab(next(x for x in lc.pages() if at in x["url"])["webSocketDebuggerUrl"]); his = subprocess.Popen([sys.executable, "-c", "import tkinter as t; r=t.Tk(); r.title('His'); r.geometry('500x300+700+500'); t.Entry(r).pack(); r.mainloop()"]); time.sleep(3); front = t.HIS_WINDOW[0] = t.u.FindWindowW(None, "His"); t.raise_(front); time.sleep(.5)
    g = page.Page(h, p.pid, hwnd); g.app = "chrome.exe"; g.read(); js = lambda x: json.loads(tab.js(f"JSON.stringify({x})") or "null"); S = strokes.Strokes(t.host())
    go = t.tries(S, g, lambda: js("{keys}"))
    print("in front at first:", front, t.native_kind(front) if hasattr(t, "native_kind") else page.native.kind(front), "mine:", hwnd)
    for way in ["behind", "front", "front"]:
        if way == "front":
            for name, do in (("raise_", lambda: t.raise_(hwnd)), ("driver", lambda: h.call("bring_to_front", pid=p.pid, window_id=hwnd))):
                do(); time.sleep(.6); print(name, t.u.GetForegroundWindow() == hwnd, t.u.GetForegroundWindow())
                if t.u.GetForegroundWindow() == hwnd: break
        if way == "behind": t.raise_(front); time.sleep(.6)
        for _ in range(100):
            a = time.perf_counter(); g.with_cursor(); b = time.perf_counter() - a
        print(way, f"one question: {1000 * b:.2f} ms")
        t.roams(tab, js, S, g, go, "in front" if t.u.GetForegroundWindow() == hwnd else "behind")
    print(f"{sum(t.good)}/{len(t.good)}")
finally:
    his.kill(); t.held.let_go(); lc.stop(); web.shutdown(); h.close()
sys.stdout.flush(); os._exit(not all(t.good))
