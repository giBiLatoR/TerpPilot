"""Throw-away: "go back" and "go forward" in the real File Explorer and the Windows settings, as Windows names the buttons and as if it were in another language."""
import os, sys, tempfile, threading, time
from pathlib import Path
from types import SimpleNamespace as Fake
ROOT = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT / "src"), str(ROOT / "lab")]
import native, reflex, system
from hands import Hands; from desktop import Desktop; from pilot import TerpPilot
bad = 0
def check(name, ok, more=""):
    global bad; bad += not ok; print("PASS" if ok else "FAIL", name, more, flush=True)
def windows():
    import carry; out = []; t = threading.Thread(target=lambda: out.extend(carry.folders())); t.start(); t.join(20); return out
class Brain:
    long, name, short, slow, dropped = 10 ** 9, "none", True, False, False
    asked = 0
    def ask(self, text, on_text=None, picture=None): Brain.asked += 1; on_text and on_text('fail "asked the model"'); return dict(text="", final='fail "asked the model"', first=0, total=0)
    def gone(self): return False
    def drop(self): return False
    def close(self): pass
print(sys.getwindowsversion(), flush=True)
h = Hands("goback"); L = TerpPilot(h, Brain(), lambda *a: True, lambda *a, **k: None); d = Desktop(h)
real = reflex.own_way; last = []; other = False
def seen(way, rows, app=""):
    rows = list(rows or [])
    names = dict(Back="\u623b\u308b", Forward="\u9032\u3080", Up="\u4e0a")
    if other: rows = [dict(r, label=(names.get((r.get("label") or "").split(" ")[0]) or "") + ("".join(__import__("re").findall(r" \([^()]*\+[^()]*\)$", r["label"]))) if (r.get("label") or "").split(" ")[0] in names else r.get("label")) for r in rows]
    r = real(way, rows, app); last[:] = [r and {k: r.get(k) for k in ("role", "label", "automation_id", "hint", "enabled")}, len(rows), [{k: x.get(k) for k in ("role", "label", "automation_id", "hint", "enabled")} for x in rows if "Button" in x["role"]][:12]]; return r
reflex.own_way = seen
def say(text, hwnd):
    n, start = Brain.asked, time.perf_counter(); r = L.run(text, d.known(hwnd), 4, d, []); print(f"      {text}: {r['status']}, {time.perf_counter() - start:.2f} s, model asked {Brain.asked - n}, pressed {last[0] if last else None}", flush=True)
    if Brain.asked != n: print("      buttons", last[2] if last else None, flush=True)
    return Brain.asked == n
folder = os.path.realpath(tempfile.mkdtemp()); os.mkdir(os.path.join(folder, "Harbor")); os.startfile(folder)
same = lambda a, b: os.path.normcase(a) == os.path.normcase(b)
system.until(lambda: any(same(p, folder) for _, p, _ in windows()), 30, .5); hwnd = next(h_ for h_, p, _ in windows() if same(p, folder)); shows = lambda: [p for x, p, _ in windows() if x == hwnd]
s = system.System.__new__(system.System); s.host, s.open = Fake(approve=lambda *a: False), lambda *a: None
s.enter(Fake(at=dict(window_id=hwnd), rows={}), "Harbor"); time.sleep(1.5); inside = os.path.join(folder, "Harbor"); check("in the inner folder", shows() == [inside], shows())
for other in (False, True):
    how = "with names of another language" if other else "as Windows names them"
    ok = say("Go back", hwnd); system.until(lambda: shows() == [folder], 4, .1); check(f"Explorer, back, {how}", ok and shows() == [folder], shows()); time.sleep(1)
    ok = say("Go forward", hwnd); system.until(lambda: shows() == [inside], 4, .1); check(f"Explorer, forward, {how}", ok and shows() == [inside], shows()); time.sleep(1)
native.u.PostMessageW(hwnd, 0x10, 0, 0)
os.startfile("ms-settings:display"); time.sleep(8)
w = next((x for x in d.windows() if "Settings" in x.get("title", "")), None)
if w:
    title = lambda: sorted(r["label"] for r in d.at(w).look().rows.values() if r["role"] in ("Text", "Heading") and r.get("label"))[:400]
    os.startfile("ms-settings:sound"); time.sleep(5); before = title()
    for other in (False, True):
        ok = say("Go back", w["window_id"]); time.sleep(3); check(f"Settings, back, {'with a name of another language' if other else 'as Windows names it'}", ok and title() != before, len(before)); os.startfile("ms-settings:sound"); time.sleep(4); before = title()
else: print("no settings window", [x.get("title") for x in d.windows()])
print("all good" if not bad else f"{bad} failed"); sys.stdout.flush(); h.close(); os._exit(bool(bad))
