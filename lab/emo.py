"""How many emoji Firefox loses, for several ways to send them. Only for a try on GitHub's machines."""
import sys, os, time, threading, multiprocessing as mp, http.server, ctypes as c, collections
from pathlib import Path
top_ = str(Path(__file__).resolve().parents[1]); sys.path[:0] = [top_ + "/src", top_ + "/lab"]


def burn(stop):
    while not stop.is_set(): sum(i * i for i in range(20000))


if __name__ == "__main__":
    import lab_chrome as lc, lab_firefox as lf, page, native
    from hands import Hands
    class Site(http.server.BaseHTTPRequestHandler):
        def do_GET(s): s.send_response(200); s.send_header("Content-Type", "text/html;charset=utf-8"); s.end_headers(); s.wfile.write(b"<title>one</title><div id=c contenteditable aria-label=Message style='height:300px;border:1px solid'></div>")
        def log_message(s, *_): pass
    web = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Site); threading.Thread(target=web.serve_forever, daemon=True).start()
    hands = Hands("emo"); p, h = lc.start(hands, f"http://127.0.0.1:{web.server_port}/one"); P = page.Page(hands, p.pid, h, None); end = time.time() + 20
    while time.time() < end and not P.read().doc: time.sleep(.1)
    T = lf.Tab(lf.top()[0]["context"]); k = c.windll.kernel32; k.GetCurrentThread.restype = c.c_void_p; k.SetThreadPriority.argtypes = [c.c_void_p, c.c_int]; k.GetThreadPriority.argtypes = [c.c_void_p]
    two = "\U0001F375\U0001F33F"
    def variant(prio, cushion, how):
        def emoji(self, high, low):
            hwnd, out = self.at["window_id"], c.byref(c.c_size_t())
            all_ = ((hwnd, 0, 0, 0),) * cushion + ((hwnd, 0x100, 0xE7, 1), (hwnd, 0x102, high, 1), (hwnd, 0x102, low, 1), (hwnd, 0x101, 0xE7, 1 | 3 << 30))
            self.aimed(); me = k.GetCurrentThread(); was = k.GetThreadPriority(me); cols = tuple(zip(*all_))
            if prio: k.SetThreadPriority(me, 15)
            try:
                if how == "c": collections.deque(map(page.at_once, *cols), 0)
                else:
                    for m in all_: page.at_once(*m)
            finally:
                if prio: k.SetThreadPriority(me, was)
            for _ in range(16 + cushion):
                if not page.u.SendMessageTimeoutW(hwnd, 0, 0, 0, 2, 3000, out): raise page.Stop("no answer")
        return emoji
    def go(what):
        lost = 0; t0 = time.time()
        for _ in range(int(os.environ.get("ROUNDS", "10"))):
            T.js("c.innerText=''"); T.js("c.focus()"); time.sleep(.1); P.chars(two * 50); end = time.time() + 3
            while time.time() < end and len(T.js("c.innerText")) < 100: time.sleep(.05)
            lost += 100 - len(T.js("c.innerText"))
        print(f"EMOJI {what}: lost {lost} of {100 * int(os.environ.get('ROUNDS', '10'))}, {time.time() - t0:.0f} s", flush=True)
    P.tap(*(lambda b: ((b.left + b.right) // 2, b.top + 100))(P.doc.CurrentBoundingRectangle)); time.sleep(.5)
    V = {"as before": variant(0, 0, "py"), "24": variant(0, 24, "py"), "24, one go": variant(0, 24, "c"), "24, one go, first": variant(1, 24, "c"), "80, one go, first": variant(1, 80, "c"), "one go, first": variant(1, 0, "c")}
    print("EMOJI cores", os.cpu_count(), flush=True)
    for name, f in V.items(): page.Page.emoji = f; go("quiet, " + name)
    stop = mp.Event(); ps = [mp.Process(target=burn, args=(stop,), daemon=True) for _ in range(os.cpu_count() + 1)]; [x.start() for x in ps]; time.sleep(1)
    for name, f in V.items(): page.Page.emoji = f; go("busy, " + name)
    stop.set(); lc.stop(); sys.stdout.flush(); os._exit(0)
