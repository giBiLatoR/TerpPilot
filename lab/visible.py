"""What a real Firefox does on a desktop that can be seen, with real clicks and real keys. Runs only on a machine of GitHub's."""
import sys, os, time, threading, subprocess, http.server, ctypes as c, traceback
if os.environ.get("RUNNER_ENVIRONMENT") != "github-hosted": raise SystemExit("only on a machine of GitHub's: it moves the real mouse")
sys.coinit_flags = 0
sys.path[:0] = [os.path.abspath("src"), os.path.abspath("lab")]
os.environ["TERPPILOT_FIREFOX_PREFS"] = '{"app.update.disabledForTesting": true, "app.update.doorhanger": false, "browser.shell.pinNewTab": false, "browser.newtabpage.activity-stream.asrouter.userprefs.cfr.features": false, "messaging-system.rsexperimentloader.enabled": false}'
import lab_chrome as lc, lab_firefox as lf, native, page
from ctypes import wintypes as w
u, k32 = c.windll.user32, c.windll.kernel32; u.GetForegroundWindow.restype = w.HWND
HTML = b"<!doctype html><title>Boxes</title><style>input,textarea,div,button{font:18px sans-serif;margin:8px;display:block;width:300px}</style><input id=a aria-label=Name><textarea id=b aria-label=Message></textarea><div id=e contenteditable aria-label=Note style='border:1px solid;height:60px'></div><button id=go onclick='n=(window.n||0)+1;document.title=\"Pressed \"+n'>Go</button><script>log=[];for(const t of ['focus','blur'])addEventListener(t,()=>log.push(t))</script>" + b"".join(b"<p>line %d</p>" % i for i in range(200))
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(s): s.send_response(200); s.send_header("Content-Type", "text/html"); s.end_headers(); s.wfile.write(HTML)
    def log_message(s, *a): pass
v = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=v.serve_forever, daemon=True).start(); base = f"http://127.0.0.1:{v.server_port}/"
print("screen", u.GetSystemMetrics(0), u.GetSystemMetrics(1), "front at start", u.GetForegroundWindow())
p, B = lc.start(None, base + "mine"); time.sleep(2)
print("firefox", subprocess.run([lf.CH, "--version"], capture_output=True, text=True).stdout.strip() or lf.CH)
def wins():
    out = []
    def f(x, _):
        q = w.DWORD(); u.GetWindowThreadProcessId(w.HWND(x), c.byref(q))
        if q.value == p.pid and native.kind(x) == "MozillaWindowClass" and u.IsWindowVisible(w.HWND(x)): out.append(x)
        return True
    u.EnumWindows(native.PROC(f), 0); return out
try: lf.line.ask("browsingContext.create", type="window")
except RuntimeError as e: print("create", e)
for _ in range(80):
    new = [x for x in lc.pages() if x["url"] == "about:blank"]
    if new and len(wins()) == 2: break
    time.sleep(.25)
lf.line.ask("browsingContext.navigate", context=new[0]["id"], url=base + "his", wait="none"); time.sleep(2)
time.sleep(5)
for x in lc.pages():
    if not x["url"].endswith(("/his", "/mine")): print("closing", x["url"]); lf.line.ask("browsingContext.close", context=x["id"]); time.sleep(.5)
print("windows", len(wins()), [x["url"] for x in lc.pages()])
A = next(x for x in wins() if x != B); TA, TB = (lc.Tab(next(x["webSocketDebuggerUrl"] for x in lc.pages() if x["url"].endswith(n))) for n in ("/his", "/mine"))
W, Hh = u.GetSystemMetrics(0), u.GetSystemMetrics(1)
u.SetWindowPos(w.HWND(A), None, 0, 0, W // 2, Hh * 6 // 10, 0x14); u.SetWindowPos(w.HWND(B), None, W // 2, 0, W // 2, Hh * 6 // 10, 0x14)
open("cover.py", "w").write("""import sys, tkinter as t
name, x = sys.argv[1], sys.argv[2]
r = t.Tk(); r.title(name); r.geometry(x); e = t.Entry(r, font=("Arial", 20)); e.pack(side="bottom", pady=20)
def k():
    open(name + ".txt", "w").write(e.get()); r.after(50, k)
k(); r.mainloop()
""")
more = [subprocess.Popen([sys.executable, "cover.py", n, f"{W // 2}x{Hh // 2}+{x}+{Hh * 4 // 10}"]) for n, x in (("Other", W // 2 - 60), ("Cover", W // 8))]; time.sleep(4)
C, O = u.FindWindowW(None, "Cover"), u.FindWindowW(None, "Other"); name = {A: "his Firefox", B: "my Firefox", C: "cover", O: "other"}
def front(): f = u.GetForegroundWindow(); return name.get(f, f"{f} {native.kind(f) if f else ''}")
def order():
    out = []
    u.EnumWindows(native.PROC(lambda x, _: (out.append(name[x][:3]) if x in name else None) or True), 0); return " > ".join(out)
class G(c.Structure): _fields_ = [("n", w.DWORD), ("flags", w.DWORD), ("active", w.HWND), ("focus", w.HWND), ("capture", w.HWND), ("menu", w.HWND), ("move", w.HWND), ("caret", w.HWND), ("r", w.RECT)]
def gui(h): g = G(); g.n = c.sizeof(g); u.GetGUIThreadInfo(u.GetWindowThreadProcessId(w.HWND(h), None), c.byref(g)); return name.get(g.active, g.active), name.get(g.focus, g.focus)
def who(T): return f"focus={T.js('document.hasFocus()')} in={T.js('document.activeElement.id')!r} a={T.js('a.value')!r} b={T.js('b.value')!r} e={T.js('e.innerText')!r} y={round(T.js('scrollY'))} {T.js('document.title')} log={','.join(T.js('log.splice(0).join()').split(','))}"
N = [0]
def shot(tag):
    from PIL import ImageGrab
    N[0] += 1; os.makedirs("shots", exist_ok=True); ImageGrab.grab().save(f"shots/{N[0]:02} {''.join(x for x in tag if x.isalnum() or x==' ')[:60]}.png")
def show(tag):
    shot(tag)
    time.sleep(.35); typed = open("Cover.txt").read()
    print(f"\n== {tag}\n   front={front()} order={order()} firefox's own active/focus={gui(B)} cover={typed!r}\n   his : {who(TA)}\n   mine: {who(TB)}", flush=True)
def press(x, y): u.SetCursorPos(x, y); time.sleep(.05); u.mouse_event(2, 0, 0, 0, 0); time.sleep(.03); u.mouse_event(4, 0, 0, 0, 0); time.sleep(.4)
def keys(t):
    for ch in t:
        z = u.VkKeyScanW(ord(ch)) & 0xFF; u.keybd_event(z, 0, 0, 0); u.keybd_event(z, 0, 2, 0); time.sleep(.02)
    time.sleep(.2)
def at(h, T, id):
    """where a part of the page is on the screen"""
    x = T.js(f"(()=>{{const r={id}.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2].join()}})()").split(","); d = page.Page(None, 0, h, None).read().doc.CurrentBoundingRectangle; s = T.js("devicePixelRatio"); return int(d.left + float(x[0]) * s), int(d.top + float(x[1]) * s)
def click(h, T, id): press(*at(h, T, id))
out = c.c_size_t()
def send(h, m, a, b): u.SendMessageTimeoutW(w.HWND(h), m, w.WPARAM(a), w.LPARAM(b), 2, 2000, c.byref(out))
def letters(h, t):
    for ch in t: send(h, 0x102, ord(ch), 1)
def wake(h): send(h, 0x86, 1, 0); send(h, 6, 1, 0); send(h, 7, 0, 0)
def rest(h): send(h, 0x86, 0, 0); send(h, 6, 0, 0); send(h, 8, 0, 0)
def tap(h, T, id):
    x, y = at(h, T, id); q = w.POINT(x, y); u.ScreenToClient(w.HWND(h), c.byref(q)); s = (q.y & 0xFFFF) << 16 | q.x & 0xFFFF; me, them, was = k32.GetCurrentThreadId(), u.GetWindowThreadProcessId(w.HWND(h), None), (c.c_ubyte * 256)()
    for m, kk in ((0x200, 0), (0x201, 1), (0x202, 0)):
        u.AttachThreadInput(me, them, True); u.GetKeyboardState(was); now = (c.c_ubyte * 256)(*was); now[1] = 0x80 if kk else 0; u.SetKeyboardState(now); send(h, m, kk, s); u.SetKeyboardState(was); u.AttachThreadInput(me, them, False); time.sleep(.012)
def wheel(h, T, id, n=3):
    x, y = at(h, T, id)
    for _ in range(n): u.PostMessageW(w.HWND(h), 0x20A, (-120 & 0xFFFF) << 16, (y & 0xFFFF) << 16 | x & 0xFFFF); time.sleep(.03)
    time.sleep(.6)
def low(h): r = w.RECT(); u.GetWindowRect(w.HWND(h), c.byref(r)); return (r.left + r.right) // 2, r.bottom - 45
def cov(): press(*low(O)); press(*low(C))          # real clicks into the boxes of the other programs: cover > other > the rest
def reset():
    for T in (TA, TB): T.js("a.value=b.value='';e.innerText='';scrollTo(0,0);n=0;document.title='Boxes';document.activeElement.blur();log.length=0")
E = lambda f: None
def part(tag, f):
    try: f()
    except Exception: print(f"\n== {tag}: "); traceback.print_exc(limit=3, file=sys.stdout)

import gecko
gecko.IDLE = 1.5
from hands import Hands
P, Q = page.Page(None, p.pid, B, None), page.Page(None, p.pid, A, None); bad = []
def check(name, ok, more=""): print(("PASS  " if ok else "FAIL  ") + name + ("" if ok else f"   {more!r}"[:600]), flush=True); ok or bad.append(name)
row = lambda name, g=P: next(r for r in g.read().body if r["label"] == name and r["role"] != "Text")
has = lambda T: (T.js("a.value"), T.js("b.value"), T.js("e.innerText.trim()"))
typed = lambda: (time.sleep(.2), open("Cover.txt").read())[1]
none = ("", "", "")
def said(f):
    try: f(); return ""
    except page.Stop as e: return str(e)
def slowly(f):
    """he goes on typing with his real keyboard while it works"""
    on, n = [True], [0]
    def type_():
        while on[0]: keys("k"); n[0] += 1
    t = threading.Thread(target=type_); t.start()
    try: f()
    finally: on[0] = False; t.join()
    return n[0]
def other():
    reset(); click(A, TA, "b"); cov(); was = typed(); z = order(); print("   order", z)
    n = slowly(lambda: (P.set(row("Name"), "Ada"), P.add(row("Name"), "Lovelace"), P.set(row("Message"), "one\ntwo"), P.add(row("Message"), "three"), P.set(row("Note"), "Milk"), P.click(row("Go")))); shot("working behind"); time.sleep(.3)
    check("he types in another program while boxes are filled in a window behind it", has(TB) == ("Ada Lovelace", "one\ntwo\nthree", "Milk") and TB.js("document.title") == "Pressed 1", (has(TB), TB.js("document.title")))
    check("  his letters all arrived where he was, and nothing in his window of Firefox", typed()[len(was):] == "k" * n and has(TA) == none, (typed()[len(was):], n, has(TA)))
    check("  what he had in front is still there, and the order of all windows", front() == "cover" and order() == z, (front(), order(), z))
    time.sleep(3); check("  it came to rest", not gecko.woken and not gecko.state(B).active and not TB.js("document.hasFocus()"), (gecko.woken, gui(B)))
    click(B, TB, "a"); keys("x"); check("he clicks into it: it takes his keys, and the page knows that it has them", "x" in has(TB)[0] and TB.js("document.hasFocus()") and front() == "my Firefox", (has(TB), TB.js("document.hasFocus()"), front()))
    cov(); w0 = typed(); P.add(row("Name"), "Byron"); click(A, TA, "a"); keys("his"); check("woken, and before it rests he clicks into his window: his keys go there", has(TA)[0] == "his" and TA.js("document.hasFocus()") and "Byron" in has(TB)[0], (has(TA), has(TB)))
    time.sleep(2.5); keys("own"); check("  and still do when the time to rest is over", has(TA)[0] == "hisown" and front() == "his Firefox", (has(TA), front()))
def beside():
    reset(); click(A, TA, "b"); time.sleep(.3)
    n = slowly(lambda: (P.set(row("Name"), "Ada"), P.add(row("Name"), "Lovelace"), P.set(row("Message"), "one\ntwo"), P.click(row("Go")), P.scroll("down"))); shot("beside"); time.sleep(.3)
    check("he types in another window of Firefox meanwhile", has(TB)[:2] == ("Ada Lovelace", "one\ntwo") and TB.js("document.title") == "Pressed 1" and TB.js("scrollY") > 100, (has(TB), TB.js("document.title"), TB.js("scrollY")))
    check("  his letters all arrived where he was, and nothing else did", has(TA) == ("", "k" * n, ""), (has(TA), n)); TB.js("scrollTo(0,0)"); time.sleep(.8)
    why = [said(f) for f in (lambda: P.set(row("Note"), "Milk"), lambda: P.key("x"), lambda: P.key("enter"), lambda: P.chord("ctrl+a"), lambda: P.visit(base + "two"))]; check("  what needs a key is not done, and he hears why", all("another window of Firefox" in x for x in why) and has(TA)[1] == "k" * n, (why, has(TA)))
    check("  his window is still in front", front() == "his Firefox" and TA.js("document.hasFocus()"), front())
def tabs():
    reset(); cov(); was = typed(); lc.tab(base + "third"); time.sleep(2); print("   front after a new tab", front(), [(g_, [x["label"] for x in g_.read().tabs]) for g_ in (P, Q)]); cov()
    g = P if len(P.read().tabs) > 1 else Q; g.click(g.tabs[-1]); time.sleep(1); T3 = lc.Tab(next(x["webSocketDebuggerUrl"] for x in lc.pages() if x["url"].endswith("/third"))); g.set(row("Name", g), "third"); check("another tab of a window behind", has(T3)[0] == "third" and has(TB) == has(TA) == none and front() == "cover", (has(T3), has(TB), has(TA), front()))
    pen = __import__("strokes").Pen(g.at["window_id"]); x, y = at(g.at["window_id"], T3, "b"); T3.js("moves=0;ups=0;addEventListener('mousemove',e=>{moves+=e.buttons==1});addEventListener('mouseup',e=>ups++)"); pen.stroke([(x, y + 90), (x + 120, y + 190)], 400); time.sleep(.3)
    check("a drag in a window behind", T3.js("moves") > 5 and T3.js("ups") == 1 and front() == "cover", (T3.js("moves"), T3.js("ups"), front()))
    g.visit(base + "fourth"); check("an address typed into a window behind", g.read().url.endswith("/fourth") and front() == "cover" and typed() == was, (g.url, front(), typed(), was)); shot("address")
    g.travel("back"); check("back", g.read().url.endswith("/third") and front() == "cover", (g.url, front()))
def suggests():
    """The list under the address field lies over the page. Without the guard first, to see what a press does there then."""
    real = getattr(page.Page, "fold", None)
    under = lambda: (TB.js("b.style.cssText='z-index:9;position:fixed;left:45%;top:30px;width:200px;height:60px';go.style.cssText='z-index:9;position:fixed;left:45%;top:140px;width:200px'"), time.sleep(.3))
    for guard in (False, True):
        if real: page.Page.fold = real if guard else lambda *_: None
        opened = []
        for k in range(6):
            reset(); under(); click(B, TB, "a"); time.sleep(.3); f = page.field(B); b = f.CurrentBoundingRectangle; P.tap((b.left + b.right) // 2, (b.top + b.bottom) // 2); end = time.time() + 3
            while time.time() < end and f.GetCurrentPropertyValue(30070) != 1: time.sleep(.02)
            up = f.GetCurrentPropertyValue(30070) == 1; time.sleep(.5); shot("list" + str(guard)); why = said(lambda: P.click(row("Go")) if k % 2 else P.set(row("Message"), "milk")); time.sleep(1.2); where = page.address(B); fine = "127.0.0.1" in (where or "") and (TB.js("document.title") == "Pressed 1" if k % 2 else has(TB)[1] == "milk")
            if not (up and fine and not why): opened.append((k, up, why, where))
            if "127.0.0.1" not in (where or ""): P.travel("back"); time.sleep(3)
        if guard: check("the list under the address field is open: a press on the page below opens none of it", not opened, opened)
        else: print("   without the guard:", len(opened), "of 6 went wrong", opened)
for f in (other, beside, tabs, suggests):
    try: f()
    except Exception: bad.append(f.__name__); traceback.print_exc(limit=6, file=sys.stdout); shot("fault")
print(f"{len(bad)} bad: {bad}")
for x in more: x.kill()
sys.stdout.flush(); os._exit(bool(bad))
