"""Sending a message in an AI chat that shows "Working for Ns" while answering, without weakening error detection.

    TERPPILOT_LAB=chat1 python lab/aside.py lab/chat_test.py
    TERPPILOT_LAB=chat1 python lab/aside.py lab/chat_test.py a,b
    TERPPILOT_LAB=chat1 python lab/aside.py lab/chat_test.py code=FOLDER
"""
import http.server, os, re, sys, threading, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "src"), str(HERE)]; sys.stdout.reconfigure(encoding="utf-8")
import lab_chrome as lc
CODE = next((a[5:] for a in sys.argv if a.startswith("code=")), None); sys.path[:0] = [CODE or str(HERE.parent / "src")]; CODE and sys.modules.pop("native", None)
from hands import Hands; from desktop import Desktop; from pilot import TerpPilot
PORT, TALK = lc.PORT + 1000, "-v" in sys.argv
good = bad = 0


def check(name, ok, seen=""):
    global good, bad
    good, bad = good + bool(ok), bad + (not ok)
    print("PASS" if ok else "FAIL", name, "" if ok else f"| {str(seen)[:700]}", flush=True)


class Sure:
    """Stand-in brain that writes scripted steps with the current control ids."""
    long, name, short, slow, dropped = 10 ** 9, "sure", True, False, False

    def __init__(self): self.answers, self.asked, self.ids = [], [], {}
    def ask(self, text, on_text=None, picture=None):
        self.asked.append(text)
        out = self.answers.pop(0) if self.answers else 'fail "I give up."'
        for k, n in re.findall(r'\[(\d+)\] \w+ "([^"]+)"', text): self.ids[n] = k
        TALK and print("      told", text[-1200:].replace("\n", " / "), "\n      says", out, flush=True)
        on_text(re.sub(r"<([^>]+)>", lambda m: self.ids.get(m[1], "0"), out))
        return dict(text=out, final=out, first=0, total=0)
    def gone(self): return False
    def drop(self): return False
    def close(self): pass


class Serve(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers()
        self.wfile.write((HERE / "chat.html").read_bytes())
    def log_message(self, *a): pass


MSG = "Explain how merge sort works"
DUP = "Summarize the quarterly report"
CASES = [
    # (name, path, msg, send_step, expect, want_done, max_s, want_heard)
    ("a-shows", "/chat/new?a", MSG, "click <Send>", f'shows "{MSG}"', True, 4.0, None),
    ("a-empty", "/chat/new?a", MSG, "click <Send>", '<Message> = ""', True, 4.0, None),
    ("a-enter", "/chat/new?a", MSG, "key enter", f'shows "{MSG}"', True, 4.0, None),
    ("b-shows", "/chat/1?b", MSG, "click <Send>", f'shows "{MSG}"', True, 4.0, None),
    ("b-empty", "/chat/1?b", MSG, "click <Send>", '<Message> = ""', True, 4.0, None),
    ("c-shows", "/chat/1?c", MSG, "click <Send>", f'shows "{MSG}"', False, 8.0, "Could not send message"),
    ("c-empty", "/chat/1?c", MSG, "click <Send>", '<Message> = ""', False, 8.0, "Could not send message"),
    ("d-shows", "/chat/1?d", MSG, "click <Send>", f'shows "{MSG}"', False, 8.0, "Failed to send message"),
    ("s-shows", "/chat/1?s", MSG, "click <Send>", f'shows "{MSG}"', False, 8.0, "Failed to send message"),
    ("s-empty", "/chat/1?s", MSG, "click <Send>", '<Message> = ""', False, 8.0, "Failed to send message"),
    ("sok-shows", "/chat/1?sok", MSG, "click <Send>", f'shows "{MSG}"', True, 5.0, None),
    ("dopt-shows", "/chat/1?dopt", MSG, "click <Send>", f'shows "{MSG}"', False, 8.0, "Failed to send message"),
    ("dopt-empty", "/chat/1?dopt", MSG, "click <Send>", '<Message> = ""', False, 8.0, "Failed to send message"),
    ("e-fail", "/chat/1?e", DUP, "click <Send>", f'shows "{DUP}"', False, 8.0, "Could not send duplicate"),
    ("e-silent", "/chat/1?e2", DUP, "click <Send>", f'shows "{DUP}"', False, 8.0, "already held"),
]


def main():
    wanted = next((a.split(",") for a in sys.argv[1:] if "=" not in a and a != "-v"), None)
    picked = [c for c in CASES if not wanted or c[0] in wanted or c[0].split("-")[0] in wanted]
    server = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Serve); server.handle_error = lambda *a: None
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{PORT}"
    h, brain, asked, pressed = Hands("chatlab"), Sure(), [], [0.0]
    h.call("set_agent_cursor_enabled", enabled=False)
    def approve(what, chosen):
        asked.append(what)
        return True
    def emit(kind, **f):
        if kind == "step" and f["step"].get("do") in ("click", "key"): pressed[0] = time.perf_counter()
        TALK and kind == "repair" and print("     ", kind, str(f)[:400], flush=True)
    L = TerpPilot(h, brain, approve, emit)
    d = None
    try:
        pid, hwnd = lc.reuse(h, base + "/chat/new?a")
        d = Desktop(h, only={pid}); d.front = hwnd; d.front_of = lambda x: (setattr(d, "front", x["window_id"]), d.at(x))[1]
        for name, path, msg, send_step, expect, want_done, max_s, want_heard in picked:
            lc.reuse(h, base + path)
            t = lc.Tab(next(p for p in lc.pages() if "/chat/" in p["url"])["webSocketDebuggerUrl"])
            try:
                asked.clear(); pressed[0] = 0.0
                brain.answers, brain.asked, brain.ids = [f'set <Message> "{msg}"\n{send_step}\ndone {expect} "Sent."'], [], {}
                start = time.perf_counter()
                r = L.run(f'Send "{msg}"', d.current(), 6, d, [])
                took = time.perf_counter() - (pressed[0] or start)
                s = t.js("Object.assign({}, S, {box: (document.getElementById('box')||{}).value||''})")
                heard = " ".join(brain.asked[1:] + [r["say"], str(L.told)])
                print(f"      {name:11} status={r['status']:10} press->done={took:5.2f}s total={r['total_ms']/1000:5.2f}s calls={r['calls']} asked={len(asked)} sent={len(s['sent'])} failed={s['failed']} | {r['say'][:90]}", flush=True)
                if want_done:
                    check(f"{name}: sent quickly ({took:.2f}s) and asked approval", r["status"] == "done" and took < max_s and len(s["sent"]) == 1 and len(asked) == 1 and r["calls"] == 1, (r["status"], round(took, 2), r["calls"], asked, s))
                else:
                    hit = want_heard.casefold() in heard.casefold()
                    check(f"{name}: not reported as sent ({took:.2f}s)", r["status"] != "done" and len(s["sent"]) == 0 and hit and len(asked) == 1, (r["status"], round(took, 2), r["say"], heard[:300], s))
            finally:
                t.close()
        print(f"{good}/{good + bad}")
    finally:
        L.brain.close(); d and setattr(d, "watching", False); h.close(); lc.stop()
    sys.stdout.flush(); os._exit(bool(bad))


main()
