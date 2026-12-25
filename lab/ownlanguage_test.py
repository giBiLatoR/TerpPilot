"""The 60 most useful requests in the six languages (lab/sixty.txt), what must never do anything, the questions that wait for a yes, and the lines of its own.
No model, no window: what a sentence would do is written down instead of done.

    python lab/ownlanguage_test.py            all of it
    python lab/ownlanguage_test.py table      only the table, with every sentence that goes to the model
"""
import ast, collections, itertools, os, re, sys, threading, time
from unittest.mock import patch
from pathlib import Path
from types import SimpleNamespace as Fake
sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "src"), str(Path(__file__).resolve().parent)]; sys.stdout.reconfigure(encoding="utf-8")
import soak_test as soak                        # the app with every program around it as a stand-in
import bulk, host, late, parts, pc, plain, proof, reflex, tongue, when, words
CODES = "en de es fr pt it".split()
good = bad = 0


def check(name, ok, seen=""):
    global good, bad
    good, bad = good + bool(ok), bad + (not ok)
    if not ok: print("FAIL", name, f"| {seen!r}"[:900], flush=True)


def row(i, role, label, value=None): return dict(id=i, role=role, label=label, value=value, web=True, enabled=True, selected=None, at=[0, 0, 9, 9])
def tab(i, label, on=False): return dict(id=i, label=label, selected=on, role="TabItem")
class Page:
    at, url, blind, app, title, snapshot = dict(window_id=1), "https://example.com/", False, "chrome.exe", "A page", ""
    tabs = [tab(20, "A page", True), tab(21, "Tool: talk"), tab(22, "Home / X")]
    body = [row(1, "Edit", "Search"), row(2, "Button", "Share"), row(3, "Hyperlink", "Row 2", "https://a.example/")]
    rows = {r["id"]: r for r in body}
    def read(self): return self
    def tap(self): pass
class Desktop:
    seen = {}
    def has(self, name): return name.casefold() in ("discord", "calculator", "spotify")
    def running(self, name): return None
    def elsewhere(self, pick, here=None): return None


def everything():
    """The real app with all of its add-ons, none of which begins to watch, listen or draw."""
    s = soak.session(); setup = parts.read("none"); setup["addons"]["use"] = list(host.ADDONS); real = threading.Thread.start
    import door
    threading.Thread.start = lambda t: real(t) if isinstance(t, door.Hand) else None       # a hand is what starts the parts. Without it nobody would, and this waits for ever
    try: s.host.fill(s.host.addons, host.ADDONS, setup)
    finally: threading.Thread.start = real
    assert not s.host.failed, s.host.failed
    s.host.obs.scenes = lambda way: (["Gaming", "Chat"], "Chat"); s.terppilot.window = Page(); return s


def leave(code):
    """The add-ons' threads never began, so there is nothing to wait for."""
    sys.stdout.flush(); os._exit(code)


def asked(s, said, going="", whole=False):
    """What these words would do, asked in the order of the app: one thing after the other, or nothing if the model has to think. whole: with the thread that it found already, where English looks by the name."""
    s.host.addons["obs"].there, s.host.addons["obs"].reach = (lambda: going == "obs"), lambda: Fake(ask=lambda *a, **k: dict(outputActive=True))
    s.terppilot.goal = s.terppilot.spoken = said
    a = s.host.addons["agents"]; row = dict(app="t3", id="a1", title="Login page", state="working", seen=2, updated=time.time(), pulls=[])          # T3 Code in front, with two threads
    a.known, a.meant, a.here = ([dict(app="t3", ok=True, rows=[row, dict(row, id="b2", title="Discord", seen=1), *(dict(row, id=f"c{n}", title=x, seen=0, state="done") for n, x in enumerate(TITLES))])] if going == "threads" else []), (row, time.time()) if going == "threads" else None, lambda *_, **__: "a1"
    s.host.addons["handover"].turn = Fake(say="Your turn", goal="log in") if going == "waiting" else None
    if words.is_stop(said) or words.stops_all(said): return ["stop"]
    if going == "ringing": return [x] if (x := when.answer(said)) is not None else [None]
    pieces, out = tongue.parts(said), []
    if len(pieces) > 1 and any(when.asked(x) or reflex.clock(x) for x in (reflex.plain(tongue.en(p)) for p in pieces[:-1])): return [None]
    for p in pieces:
        page = Page(); page.app = "T3 Code.exe" if going == "threads" else page.app; step = s.terppilot.past.meant(reflex.plain(p), p) or s.host.quick(p, page)
        if not step: hit = reflex.find(p, page, desktop=Desktop()); step = hit and [hit.kind, hit.value]
        out.append({k: v for k, v in step.items() if whole or k != "titled"} if isinstance(step, dict) else step)
    return out


def shape(step, said):
    """What two sentences have to have in common to be the same request. A name out of the sentence itself is only that: "Milch" is what "milk" is."""
    spoken = set(tongue.plain(said).split())
    def flat(x, key=""):
        if key == "ask": return "his words"
        if isinstance(x, dict): return tuple((k, flat(v, k)) for k, v in sorted(x.items(), key=str) if k not in ("at", "more") or key != "row") if "role" not in x else x["label"]
        if isinstance(x, (list, tuple)): return tuple(flat(v, key) for v in x)
        if key in ("items", "for") and isinstance(x, str): return "a name of his" if set(tongue.plain(x).split()) <= spoken | {"to"} else x
        return x
    if isinstance(step, dict): step = {k: v for k, v in step.items() if (k, v) not in (("day", "today"), ("of", "pc"))}        # "the weather today" is "the weather"
    if isinstance(step, dict) and step == dict(do="scrolls", way=step.get("way"), bit=True): step = ["scroll", step["way"]]          # "scroll down a bit" is a scroll down, only a shorter one
    if isinstance(step, list) and isinstance(step[1], dict) and step[1].get("of") == "pc": step = [step[0], step[1]["act"]]
    return flat(step)


def read():
    """[(number, what is going on, {language: [sentences]})]"""
    out = []
    for line in Path(__file__).with_name("sixty.txt").read_text("utf-8").splitlines():
        if not line.strip() or line[0] == "#": continue
        if m := re.match(r"(\d+)(?: \[(\w+)\])? ?(.*)", line): out.append((int(m[1]), m[2] or "", dict(en=m[3].split(" | ")) if m[3] else {}))
        else: out[-1][2][line[:2]] = line[3:].split(" | ")
    return out


HALTS = {"mach nicht weiter", "no sigas", "não continues", "não continua"}          # "don't go on" is a stop. "Don't delete it" is none


THREADS = dict(         # more ways to say it, polite and short, and what is none of it though the words are nearly the same
    es=("vaya al hilo de Discord|abra el hilo de Discord, por favor|¿puedes abrir el otro hilo?|volvé al hilo anterior|abrí el hilo de Discord|llévame al hilo que está en curso|vamos al otro hilo|abre YouTube y ve al hilo de Discord", "¡vamos allá!|abre el hilo invisible|abre el hilo|se me ha roto el hilo"),
    de=("wechseln Sie bitte zum Discord-Thread|öffnen Sie den Discord-Thread|wechsle zurück zum Discord-Thread|wechsle zum vorherigen Thread zurück|zeig mir den laufenden Thread|kannst du bitte den Discord Thread öffnen|öffne YouTube und geh zum Discord Thread", "öffne den Thread|öffne den Seidenfaden|zeig den Faden"),
    fr=("ouvrez le fil Discord, s'il vous plaît|ouvrez l'autre fil|revenez au fil précédent|va dans le fil de discussion Discord|va sur le fil qui est encore en cours|tu peux ouvrir l'autre fil|passe au fil de discussion de Discord", "ouvre le fil|ouvre le fil à coudre|au fil de l'eau"),
    pt=("me leva pra outra thread|leva-me à outra thread|vá para a outra thread|volta à thread anterior|pode abrir a outra thread|podes abrir a thread anterior|abre a thread que tá trabalhando|muda para a thread do Discord", "abre a thread|abre o fio|muda para a frente"),
    it=("puoi aprire l'altro thread|apri il thread in corso|torna al thread precedente|torni al thread precedente|vai al thread che aspetta la mia risposta|apri il thread che è terminato|mi porti al thread di Discord", "apri il thread|apri il filo|andiamo"))


TITLES = []             # of more threads in T3 Code, and what somebody says who means the first of each two
NAMED = dict(de=("Öffne den Thread „C++“", "?|C|C#", "Öffne den Thread „C++“", "?|C", "Öffne den C-Thread", "C|C++", "Öffne den Thread „login()“", "login()|login", "Öffne den Thread „Login.“", "Login|Login 2", "Öffne den „vorherigen“ Thread", "Vorherigen|Menu", "Öffne den C++-Thread", "C++|C", "Öffne den Thread „C++“", "?|C#|C+++", "Öffne den Thread „.env“", ".env|env", "öffne den Thread env", "env|.env", "öffne den Thread .env.", ".env|env", "öffne den Thread C++", "?|C|C#", "Öffne den Thread für ‚Login‘", "Login|Für Login", "Öffne den Thread für 'Login'", "Login|Für Login", "öffne den Thread Login-Seite", "Login Seite|Login", "öffne den Thread Mein Konto", "Mein Konto|Konto", "geh zum Die Zeit Thread zurück", "Die Zeit|Zeit", "öffne den Thread für Login", "Für Login|Login", "öffne den Thread Done", "Done|Menu", "öffne den Thread Waiting in T3 Code", "Waiting|Menu", "öffne den Thread Konto", "Konto|Mein Konto", "Öffne den Thread App", "App|Menu", "öffne den Thread Previous", "Previous|Menu", "öffne den Thread Über uns", "Über uns|Uns", "öffne den Thread über Preise", "Preise|Menu", "öffne den Thread Thread", "Thread|Menu", "öffne den Thread Mein Thread", "Mein Thread|Den Thread|Thread", "Öffne den Thread „T3 Code Update“", "T3 Code Update|Update", "öffne den Thread Login in T3 Code", "Login|Update", "Öffne den Thread für „Login“", "Login|Für Login", "öffne den Thread für „Für Login“", "Für Login|Login", "Öffne den Thread „Login in T3 Code“", "Login in T3 Code|Login", "Öffne den Thread „C++“", "C++|C#", "öffne den Thread C#", "C#|C++|C", "Öffne den Thread „Plan T3 Code Update“", "Plan T3 Code Update|Menu"),
             es=("Abre el hilo «Anterior»", "Anterior|Menu", "Abre el hilo de «Login»", "Login|Login 2", "Abre el hilo de ‘Mi Hilo’", "Mi Hilo|De Mi Hilo", "Abre el hilo de «C++»", "?|C#|Menu", "abre el hilo de C", "C|C#|C++", "abre el hilo de La Liga", "La Liga|Liga", "abre el hilo de Mi cuenta", "Mi cuenta|Cuenta", "ve al hilo Done", "Done|Menu", "abre el hilo de la tienda", "Tienda|Liga", "Abre el hilo de «Login»", "Login|Hilo de Login", "Abre el hilo de «Mi Hilo»", "Mi Hilo|De Mi Hilo|El Hilo|Hilo", "Abre el hilo de «C++»", "C++|C#|C", "Abre el hilo «Plan T3 Code Update»", "Plan T3 Code Update|Menu"), fr=("Ouvre le fil «L’Église»", "L’Église|L'Église", "Cherche «ouvre le fil de L’Église» puis ouvre le fil de L'Église", "L'Église|L’Église", "Ouvre le fil «LʼÉglise»", "L'Église|Église", "Ouvre le fil «McDonald’s»", "McDonald’s|McDonald", "Ouvre le fil «McDonald’s»", "McDonald's|McDonald", "Ouvre le fil «Précédent»", "Précédent|Menu", "Ouvre le fil «src/»", "src/|src", "Ouvre le fil «L'Église»", "L'Église|L’Église", "Ouvre le fil «L'Église»", "L’Église|Église", "ouvre le fil de L’Église", "L’Église|L'Église", "Ouvre le fil de ‘La Poste’", "La Poste|De La Poste", "Ouvre le fil de ‘L’Église’", "L’Église|De L’Église|L'Église", "ouvre le fil de La Poste", "La Poste|Poste", "va sur le fil Done", "Done|Menu", "ouvre le fil de la poste", "Poste|Menu", "Ouvre le fil de discussion «Budget»", "Budget|Discussion Budget", "ouvre le fil de l'Église", "L'Église|Église", "Ouvre le fil de discussion «La Discussion»", "La Discussion|De Discussion|Discussion", "Ouvre le fil de «La Poste»", "La Poste|De La Poste", "Ouvre le fil «C#»", "C#|C++", "Ouvre le fil «Plan T3 Code Update»", "Plan T3 Code Update|Menu"),
             pt=("Abre a thread «Anterior»", "Anterior|Menu", "Abre a thread de ‘Meu Perfil’", "Meu Perfil|De Meu Perfil", "Abre a thread «C++»", "?|C", "abre a thread Meu Perfil", "Meu Perfil|Perfil", "abre a thread Os Dados", "Os Dados|Dados", "vai para a thread Done", "Done|Menu", "Abre a thread «Minha Thread»", "Minha Thread|A Thread|Thread", "Abre a thread de «Meu Perfil»", "Meu Perfil|De Meu Perfil", "Abre a thread «C++»", "C++|C#", "Abre a thread «Plan T3 Code Update»", "Plan T3 Code Update|Menu"), it=("Apri il thread «Precedente»", "Precedente|Menu", "Apri il thread di ‘La Stampa’", "La Stampa|Di La Stampa", "Apri il thread «C++»", "?|C|C#", "apri il thread La Stampa", "La Stampa|Stampa", "apri il thread Done", "Done|Menu", "vai al thread della stampa", "Stampa|Menu", "Apri il thread «Mio Thread»", "Mio Thread|Il Thread|Thread", "Apri il thread di «La Stampa»", "La Stampa|Di La Stampa", "Apri il thread «C++»", "C++|C#", "Apri il thread «Plan T3 Code Update»", "Plan T3 Code Update|Menu"))


def named(s, c):
    """A name in his own words: "La Liga" is not "Liga", and a thread that is called Done is not the one that is done."""
    missed, shown, a = [], [], s.host.addons["agents"]; was = a.hub, a.host.desktop; w = Page(); w.app, w.read = "T3 Code.exe", lambda: w
    class Hub(dict): apps = {"t3": None}
    a.hub, a.host.desktop = Hub(t3=Fake(show=shown.append)), Fake(open=lambda name: w)
    for said, titles in zip(NAMED[c][::2], NAMED[c][1::2]):
        TITLES[:] = titles.split("|"); got = asked(s, said, "threads", True)[-1]; shown.clear(); there = a.known[0]["rows"]
        if isinstance(got, dict) and got.get("act") == "go":
            a.look = lambda **_: [dict(app="t3", ok=True, rows=there)]; a.here = lambda *_, **__: shown[-1]["id"] if shown else ""
            for how, now in (("it has another name", dict(rows=[dict(r, title="Archive") if r["title"] == TITLES[0] else r for r in there])), ("it is private or gone", dict(rows=[r for r in there if r["title"] != TITLES[0]])), ("a new one has its name", dict(rows=[dict(r, id="new") if r["title"] == TITLES[0] else r for r in there])), ("T3 Code does not say how it is called now", dict(ok=False, why="no answer"))):
                a.look = lambda **_: [dict(dict(app="t3", ok=True, rows=there), **now)]
                try: a.go(dict(got)); missed.append((said, how, "no word about it"))
                except pc.Trouble: pass
                if shown: missed.append((said, how, shown.pop()["title"]))
            a.look = lambda **_: [dict(app="t3", ok=True, rows=there)]
            try: a.go(got)
            except pc.Trouble as e: got = str(e)
        if [r["title"] for r in shown] != TITLES[:1] and not (TITLES[0] == "?" and not shown and got): missed.append((said, got, [r["title"] for r in shown]))
    TITLES[:] = ["C#", "Menu"]; got = c == "es" and asked(s, "Abre el hilo de «C++»", "threads", True)[-1]          # one is called just that by the time it is opened
    if got:
        rows, shown[:] = [dict(r, title={"Menu": "C++"}.get(r["title"], r["title"])) for r in a.known[0]["rows"]], []; a.look = lambda **_: [dict(app="t3", ok=True, rows=rows)]; a.here = lambda *_, **__: shown[-1]["id"] if shown else ""
        try: a.go(got)
        except pc.Trouble as e: missed.append((got, str(e)))
        if [r["title"] for r in shown] != ["C++"]: missed.append((got, [r["title"] for r in shown]))
    if c == "fr": missed += [(x, got) for x in ("ouvre le fil de discussion", "bascule sur le fil de discussion", "emmène-moi au fil de discussion") if (got := asked(s, x, "threads")) != [None]]          # no name at all
    asks = []; a.look = lambda **k: asks.append(k.get("fresh")) or [dict(app="t3", ok=True, rows=[])]          # also by a part of its name: as it is called now, and not when T3 Code was asked a moment ago
    try: a.go(dict(act="go", to="the login thread in T3 Code"))
    except pc.Trouble: pass
    if asks != [True]: missed.append(("the login thread", "not looked up afresh", asks))
    a.__dict__.pop("look", None); a.hub, a.host.desktop = was
    TITLES.clear(); check(f"{c}: the whole name of a thread counts, and it is only a name", not missed, missed)


def threads(s, c):
    """Every way in the file is understood while T3 Code is in front, to the same end as in English. And without it the words mean what they always did."""
    is_go = lambda got: isinstance(got, dict) and got.get("act") == "go"; missed, taken = [], []
    for english, patterns in tongue.ALL[c]["threads"].items():
        tongue.use("en"); want = asked(s, english.format(x="Discord"), "threads"); tongue.use(c)
        ways = sorted({x for p in patterns for x in tongue.spread(p.replace("{x}", "Discord"))}); missed += [(x, english) for x in ways if (tongue.about_threads(tongue.turned(c, x)[0][0], x) or [None])[0] != english.format(x="discord").lower()]
        for said in ways[::max(1, len(ways) // 12)]:            # all of them become the right English above, and some go all the way
            if asked(s, said, "threads") != want: missed.append((said, asked(s, said, "threads"), want))
            if any(map(is_go, asked(s, said))): taken.append(said)
    good, none = (x.split("|") for x in THREADS[c]); missed += [x for x in good if not is_go(asked(s, x, "threads")[-1])]
    taken += [x for x in none if any(is_go(y) for going in ("", "threads") for y in asked(s, x, going))]
    check(f"{c}: every way to go to a thread works", not missed, (len(missed), missed[:6])); check(f"{c}: and only while T3 Code is meant", not taken, (len(taken), taken[:8]))


def table(s, show=False):
    """For each language: understood at once, given to the model, understood wrong. And every sentence that was not understood at once."""
    count, lost, never = {c: collections.Counter() for c in CODES}, collections.defaultdict(list), next(x[2] for x in read() if not x[0])
    for n, going, said in read():
        if not n: continue
        tongue.use("en"); want = [shape(x, said["en"][0]) for x in asked(s, said["en"][0], going)]
        assert None not in want, (n, said["en"][0], "is not understood in English either")
        for c in CODES:
            tongue.use(c)
            for x in said[c]:
                got = asked(s, x, going)
                how = "model" if None in got else "quick" if [shape(g, x) for g in got] == want else "WRONG"
                count[c][how] += 1
                if how != "quick": lost[c].append((how, n, x, got))
    for c in CODES:                             # and the ones that say no, whatever is going on
        tongue.use(c)
        for x in never[c]:
            did = [(going, got) for going in ("", "ringing", "waiting", "obs", "threads") for got in [asked(s, x, going)] if any(g is not None and not (x in HALTS and g == "stop") for g in got)]
            count[c]["never: right" if not did else "never: WRONG"] += 1
            if did: lost[c].append(("WRONG", 0, x, did[0]))
    tongue.use("en")
    print("language   at once   to the model   WRONG   \"don't\" and \"not yet\": nothing done   something done")
    for c in CODES: k = count[c]; print(f"{c:<8}{k['quick']:>10}{k['model']:>15}{k['WRONG']:>8}{k['never: right']:>42}{k['never: WRONG']:>17}")
    if show:
        for c in CODES:
            for how, n, x, got in lost[c]: print(f"  {c} {n:>2} {how:<6} {x}" + (f"   {got}"[:220] if how == "WRONG" else ""))
    return count, lost


# ---- what waits for a yes ---------------------------------------------------
def forms(n):
    """The sentences that this piece of code can be, with a name in every gap."""
    if isinstance(n, ast.Constant): return [n.value] if isinstance(n.value, str) else []
    if isinstance(n, ast.IfExp): return forms(n.body) + forms(n.orelse)
    if isinstance(n, ast.FormattedValue): return forms(n.value) or [GAP]
    if isinstance(n, ast.JoinedStr): return ["".join(x) for x in itertools.product(*map(forms, n.values))]
    if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Add): return [a + b for a in forms(n.left) for b in forms(n.right) or [""]]
    return forms(n.left) + [""] if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Mult) else []


GAP = "Zebra"
ASKED = {("backup", "yes"), ("meetings", "yes"), ("mailweb", "ask"), ("workers", "allow")}          # these hand it on to approve()
OPEN = {f"{GAP} {GAP} to {GAP}", f"{GAP} {GAP} things to {GAP}", f"{GAP} {GAP} in OBS", f"{GAP}, do this", f"Turn {GAP} {GAP}", f"Do that with all {GAP} pictures {GAP}", f"Rename {GAP} file",      # the verb or the day comes from the code around it: written out below
        f"The add-on {GAP}",                    # whose words are its own
        f"{GAP}, and {GAP} more cells", f"{GAP}, {GAP} and so on", f"{GAP}{GAP}. {GAP}", f"{GAP}, in {GAP}", f"Delete {GAP}", f"Unsubscribe from these {GAP}", f"Turn your {GAP} on in {GAP}", f"Change your {GAP} {GAP}", f"Change the {GAP} {GAP} of {GAP}", f"Start the {GAP} card again"}       # only names
MORE = ["Move Zebra to Kiwi", "Copy 7 things to Kiwi", "Show Zebra in OBS", "Hide Zebra in OBS", "Every day at 9:00, do this", "Tomorrow at 9:00, do this", "Turn Wi-Fi off", "Turn Bluetooth on", "Do that with all 60 pictures in Kiwi", "Rename 1 file",
        'Press "Zebra" on each of these 12', 'Press "Zebra", then "Kiwi" on each of these 12', "Press each of these 12", 'Press "Zebra" on this one', 'Press each of these 5, then "Zebra"', 'Press enter in Zebra, after "...kiwi and lime"',
        'Type "Zebra\nKiwi" in Discord, where a new line may send it', 'Send "see you at 7" to Zebra', "Open zebra.example/logout, which can sign you out", "Clear your shopping list, 5 things", "Clear your notes, 1 thing", "Take this off the schedule, every Monday at 9:00",
        "Take this off the schedule, every 30 minutes", "Paste the copied text, 3 lines, into the terminal and press enter", "Paste the copied text, 4 lines, into the terminal and press enter, and press Enter 3 more times", "Paste the copied text, 3 lines, into the terminal, and press Enter 1 more time", "Install Zebra", "Remove Zebra", "Update 4 programs. A yes also accepts their licences. What may close if it is open", 'Set an alarm for "7:00 Zebra"',
        'Type "' + "a long letter to Zebra " * 25 + '" in Mail', "Delete", "Standing mat: Delete", "Turn your camera on in Zebra", "Turn your microphone on in Zebra", "Start the Wi-Fi card again", "Unsubscribe from these 3 senders", "Still do this", "Do these 3 now", "Delete 1 email", "Delete 12 emails", "Unsubscribe from Zebra", "Change your Twitch title", "Change your Twitch title and category", "Change the Twitch title of Zebra", "Put back 3 files that Zebra moved", "Back up Zebra to Kiwi, every Sunday at 8 PM",
        "It takes a minute or two. Your call ends, and I start again by myself. Your settings, history and add-ons stay. If 0.4.1 does not come up, 0.4.0 comes back"]


def questions():
    """Every question the add-ons and the planner's steps can ask, read out of the program itself: a new one without its other languages is seen here."""
    out = {}
    for f in sorted(Path(tongue.__file__).parent.glob("*.py")):
        for n in ast.walk(ast.parse(f.read_text("utf-8"))):
            called = isinstance(n, ast.Call) and getattr(n.func, "attr", getattr(n.func, "id", ""))
            if called in ("approve", "allowed", "his_order", "his") or (f.stem, called) in ASKED or (f.stem, called) == ("fixit", "Found"):
                for x in [x for a in (n.args[2:3] if called == "Found" else n.args[:3]) for x in forms(a) if x[:1].isupper() and " " in x]:
                    if x not in OPEN: out.setdefault(x, f"{f.name}:{n.lineno}")
    return out


def put(s, what, item, said, many=()):
    """One question through the app: what was asked, what the bar shows, and whether his answer counted."""
    told, box = [], []; s.voice, s.state, was = Fake(say=told.append, know=lambda t: None, hush=lambda: None, kind="chatgpt", sure=True), "live", s.push
    shown = []; s.push = lambda **m: shown.append(m)
    t = threading.Thread(target=lambda: box.append(s.approve(what, item, many=many)), daemon=True); t.start()
    while not told: time.sleep(.0005)
    time.sleep(.001); s.on_voice("said", dict(text=said or told[0], final=True)); p = s.pending
    counts = bool(p and p["put"]); s.answer(False, "test"); t.join(3); s.push = was
    return told[0], next(m for m in shown if m["t"] == "hold"), counts


ENGLISH = re.compile(r"(?i)\b(?:the|should|your|this|these|each|of|things|every|with|press|send|type|move|delete it|recycle|again|from|will|goes)\b")
def cards(s):
    """Each question in all six: whole in his language, with the name in it, and a yes to it counts. The same words about another one, or half of it, do not count."""
    found = questions(); check("the program's own questions are found", len(found) > 90, len(found))
    for c in CODES:
        tongue.use(c)
        for what, where in [*found.items(), *((x, "more") for x in MORE)]:
            if what.startswith("Run ") and c == "en": continue
            tongue.use("de"); below = tongue.about(what) != what; tongue.use(c)         # a sentence that stands below a question
            if below:
                q, card, counts = put(s, "Restart the PC", what, ""); check(f"{c}: {what[:90]!r} is said below the question, and shown ({where})", card["item"] == tongue.about(what) and counts and (c == "en" or card["item"] != what), (q, card))
            else: q, card, counts = put(s, what, "Kiwi" if what == "Delete" else "", "")
            check(f"{c}: a yes counts after {q[:90]!r} ({where})", counts)
            check(f"{c}: the name is in {q[:90]!r} ({where})", what.count(GAP) == 0 or GAP in q)
            if c != "en":
                seen = re.sub(r'"[^"]*"', "", q); check(f"{c}: {q[:120]!r} is all in his language ({where})", not ENGLISH.search(seen), seen[:120] + " | a new question gets a line in [xx.cards] of languages.toml, once per language")
                check(f"{c}: the bar says no English either: {card['what'][:60]!r}", card["what"] != what or what.startswith(("Press", "Type", "Send", "Open", "Run")) or below or what in ("Delete", "Standing mat: Delete"), card)
        for what, other in (("Delete the routine Morning run", "Delete the routine Evening run"), ('Press "Follow" on each of these 12', 'Press "Block" on each of these 12'), ("Restart the PC", "Shut the PC down"), ("Clear your shopping list, 5 things", "Empty the Recycle Bin: 5 things, 2 MB")):
            if c == "en": continue              # there it is as it was: its own "Should I?" about anything counts
            q = put(s, other, "", "")[0]; check(f"{c}: {q!r} is no question about {what!r}", not put(s, what, "", q)[2])
        for own in ("Remove the old pictures. Restart the PC", "Move notes to Kiwi", "Turn the light off"):
            card = put(s, "Remember this", own, "")[1]; check(f"{c}: his own words stay to the letter: {own!r}", card["item"] == own, card)
        if c != "en": check(f"{c}: a question that leaves out what is lost does not count", not put(s, "Force Zebra to close", "Anything unsaved in it is lost, and that is the letter to Kiwi with four pages", tongue.card("Force Zebra to close") + ". " + next(iter(tongue.ALL[c]["go"])))[2])
        q = put(s, "Restart the PC", "Open apps are asked to close first", "")[0]
        check(f"{c}: a yes before the question was over does not count", not put(s, "Restart the PC", "Open apps are asked to close first", q[:q.rindex(".") + 1])[2], q)
        q, card, counts = put(s, 'Press "Follow" on each of these 12', "", "", many=[f"Person {n}, painter" for n in range(12)])
        check(f"{c}: a list is said with its first names and how many more", counts and "Person 0" in q and "9" in q and "12" in q and (c == "en" or "more" not in q), q)


def lent(s):
    """A question in words of its own, as after a sleep of the PC: whole in his language, and a yes counts once it was asked, not after another one."""
    row = lambda ask, why: dict(ask=ask, at=time.time() - 3600, why=why)
    for c in CODES:
        tongue.use(c); go = next(iter(tongue.ALL[c]["go"])) if c != "en" else "Should I do it now?"
        for rows in ([row("Zebra", "asleep")], [row("Zebra", "closed")], [row("Zebra", "behind")], [dict(row("Zebra", "after"))], [row("Zebra", "asleep"), row("Kiwi", "asleep")], [row("Zebra", "asleep"), row("Kiwi", "closed")]):
            what, item, ask = late.told([], rows, time.time())
            for said in ("", f"Kiwi. {go}"):
                told, box = [], []; s.voice, s.state, was = Fake(say=told.append, know=lambda t: None, hush=lambda: None, kind="chatgpt", sure=True), "live", s.push; shown = []; s.push = lambda **m: shown.append(m)
                t = threading.Thread(target=lambda: box.append(s.wanted(what, item, ask=ask)), daemon=True); t.start()
                assert soak.until(lambda: told, 5); time.sleep(.001); s.on_voice("said", dict(text=said or told[0], final=True)); counts = bool(s.pending and s.pending["put"]); s.answer(False, "voice"); t.join(3); s.push = was
                if said: c == "en" or check(f"{c}: a yes after {said!r} does not count for {told[0]!r}", not counts)
                else: check(f"{c}: {told[0]!r} counts, with the name in it", counts and "Zebra" in told[0] and (c == "en" or not ENGLISH.search(told[0]) and next(m for m in shown if m["t"] == "hold")["what"] != what), shown[:1])


def done_his_part(s):
    """The request that waits is in the talk by then, so what he said lately is never this one sentence alone."""
    h = s.host.addons["handover"]
    for c in CODES[1:]:
        tongue.use(c); go = lambda: [(s.host.quick(p, Page()) or {}).get("do") for p in tongue.parts(x)]; lost = []
        for x in tongue.ALL[c]["through"]:
            h.turn, s.terppilot.goal, s.terppilot.spoken = Fake(say="Your turn", goal="log in"), x, f"{x} user: order that user: {x}"
            if go() != ["his turn"]: lost.append(x)
        check(f"{c}: he has done his part, said after an earlier request", not lost, lost)
    tongue.use("de"); h.turn = Fake(say="Your turn", goal="log in")
    for what, x, spoken in (("another program does not say it for him", "Ich bin eingeloggt", ""), ("he said it a while ago, and now he wants something else", "Schreib Ada einen Brief", "Schreib Ada einen Brief user: Weiter")):
        s.terppilot.goal, s.terppilot.spoken = x, spoken; check(what, go() != ["his turn"], go())
    h.turn = None


def words_():
    """What tells a list step that something went wrong, what a button says once it was pressed, his "go on", and the reasons."""
    wrong = "Error|Fehler: bitte erneut versuchen|Ha ocurrido un error|Inténtalo de nuevo|Une erreur est survenue|Réessayez plus tard|Ocorreu um erro|Tente novamente|Si è verificato un errore|Riprova più tardi|Limite atteint|Límite alcanzado"
    fine = "Gefolgt|Siguiendo|Abonné|Seguindo|Segui già|Gespeichert|Guardado|Enregistré|Salvo|Salvato|Anna|3 Beiträge|Fehmarn|Terror"
    for c in ("en", "fr"):                      # whichever is set
        tongue.use(c)
        for x in wrong.split("|"): check(f"{x!r} tells that it went wrong", bulk.BAD.search(x))
        for x in fine.split("|"): check(f"{x!r} is no trouble", not bulk.BAD.search(x), x)
    for a, b in (("Folgen", "Gefolgt"), ("Folgen", "Folge ich"), ("Seguir", "Siguiendo"), ("Seguir", "Seguindo"), ("Suivre", "Abonné"), ("Segui", "Segui già"), ("Follow", "Following")):
        check(f"{a} and then {b} is on", proof.turned_on(a, b) is True and proof.turned_on(b, a) is False, (proof.turned_on(a, b), proof.turned_on(b, a)))
    check("Folgen and then Folgende is nothing", proof.turned_on("Folgen", "Folgende") is None)
    for c in CODES[1:]:
        tongue.use(c)
        for e in ("there is no window 4", "the user said no, so nothing was changed", "Excel did not take the third sheet", "it is not there"):
            said = plain.why(ValueError(e)); check(f"{c}: the reason {e!r} is no half sentence", said != e and (said.split(": ")[0] != "the message is in English"), said)
        for what in ('Press "Zebra" on each of these 12', 'Press "Zebra"', 'Send "Zebra" in Discord', "Restart the PC", "Move 5 things to the Recycle Bin"):
            said = tongue.say(plain.declined(what)); check(f"{c}: {what!r} was not done, all in his language", not re.search(r"\b(?:Press|each|Send|in the|Restart|things|not do)\b", said), said)
        t = time.perf_counter(); huge = "mach das auf und dann das " * 400; same = tongue.en(huge) == huge; took = time.perf_counter() - t
        check(f"{c}: a whole letter pasted in is looked at in no time and stays as it is", same and took < 1, took)
        check(f"{c}: a reason that is in his language already stays", plain.why(ValueError("Datei fehlt")) == "Datei fehlt")


def way(s):
    """The real way of a request: said in his language, done by the app with a stand-in for the brain, and what he hears and answers."""
    told, was = [], s.voice; s.voice = Fake(say=lambda t: (told.append(t), threading.Thread(target=s.on_voice, args=("said", dict(text=t, final=True))).start()), know=lambda t: None, hush=lambda: None, kind="chatgpt", sure=True); s.state = "live"
    def said_and(want, text, answer, *ends):
        r = soak.later(s, text, 20); assert soak.until(lambda: s.pending and s.pending["put"], 10), (text, told); q = s.pending["question"]; s.settled(answer, time.perf_counter()); r = r(20)
        check(f"{tongue.code}: {q!r}", want in q and r and r[0] in ("done", "answer", *ends), (q, r)); return q
    asks = dict(de=("setz Milch und die Eier auf die Einkaufsliste", "leer die Einkaufsliste", "Deine Einkaufsliste leeren", "Nein.", "Ja, mach es."), es=("añade leche y pan a la lista de la compra", "vacía la lista de la compra", "Vaciar tu lista de la compra", "No.", "Sí, hazlo."),
                fr=("ajoute du lait et du pain à ma liste de courses", "vide ma liste de courses", "Vider ta liste de courses", "Non.", "Oui, vas-y."), pt=("adiciona leite e pão à lista de compras", "esvazia a lista de compras", "Esvaziar a sua lista de compras", "Não.", "Sim, pode."),
                it=("aggiungi latte e pane alla lista della spesa", "svuota la lista della spesa", "Svuotare la tua lista della spesa", "No.", "Sì, fallo."))
    for c, (put_, clear, want, no, yes) in asks.items():
        tongue.use(c); told.clear(); lists = s.host.lists
        r = soak.ask(s, put_, 20); check(f"{c}: {put_!r} without the brain, and told in his language", r[0] == "done" and len(lists.items("shopping")) == 2 and not any(re.search("Added|shopping", x) for x in told), (r, told))
        said_and(want, clear, no); check(f"{c}: {no!r} keeps the list", len(lists.items("shopping")) == 2)
        said_and(want, clear, yes); check(f"{c}: {yes!r} clears it", not lists.items("shopping"), told)
        soak.how(steps=[dict(do="timer", minutes=50, **{"for": "Zebra crossing"}), dict(do="answer", say="Gut.")])       # the brain wants a timer that he never spoke of
        timers = lambda: [x for x in s.timers.list if "Zebra" in x["what"]]
        said_and('"Zebra crossing"', "zzz " + c, no, "declined"); check(f"{c}: {no!r} sets none", not timers(), timers())
        q = said_and('"Zebra crossing"', "zzz again " + c, yes); check(f"{c}: {yes!r} sets it, once", len(timers()) == 1, timers())
        check(f"{c}: that question is in his language", not ENGLISH.search(re.sub('"[^"]*"', "", q)) and "timer for" not in q, q); s.timers.list.clear()
    tongue.use("en"); s.voice, s.state = was, "idle"


def later():
    """What is said about threads in T3 Code takes a while to get ready, and most people have none."""
    tongue.known.cache_clear(); tongue.use("any"); there = lambda: [c for c in tongue.ALL if "threads" in vars(tongue.known(c))]
    check("every language, and he has no threads: nobody waits for those sentences", not there(), there())
    tongue.with_threads(); check("he has some: they are ready before he speaks of one", there() == list(tongue.ALL) and all(tongue.known(c).threads.open for c in tongue.ALL), there())
    tongue.known.cache_clear(); tongue.use("de"); tongue.with_threads(); check("one language: only that one", vars(tongue.known("de")).get("threads") and "threads" not in vars(tongue.known("fr")))
    broken = tongue.known("it"); broken.later = {"go back": ["torna {nowhere}"]}, *broken.later[1:]; check("one of them is written wrongly: they are left out, and the rest of the language stays", not broken.threads.open and broken.open and "about threads" in tongue.WRONG.pop())
    tongue.known.cache_clear(); tongue.use("en"); tongue.with_threads(); check("in English there is nothing to do", not there())


def main():
    s = everything()
    # In the small hours "tomorrow at 7:30" needs a question. Compare the same
    # unambiguous morning request in all six languages, even on a nightly build.
    morning = time.mktime((*time.localtime()[:3], 10, 0, 0, 0, 0, -1))
    with patch.object(when, "time", Fake(time=lambda: morning)):
        if "table" in sys.argv: table(s, True); return
        count, lost = table(s)
    check("English understands all that it did", count["en"]["quick"] >= 158, lost["en"])
    for c in CODES:
        if c != "en": threads(s, c); named(s, c)
        check(f"{c}: nothing is understood wrong", not count[c]["WRONG"] and not count[c]["never: WRONG"], [x for x in lost[c] if x[0] == "WRONG"])
        check(f"{c}: nearly all of it at once", count[c]["quick"] >= 158, [x[2] for x in lost[c]])
    done_his_part(s); words_(); cards(s); lent(s); way(s); later()
    print(f"{good}/{good + bad}")


if __name__ == "__main__":
    main(); leave(bad > 0)
