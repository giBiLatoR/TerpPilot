"""\"Write Codex a proper prompt for ...": his few words become a whole message, he sees all of it, and it can be changed before it goes out. The model is made up here, and so are the apps. No window, nothing goes to the internet.
`prompt_test.py claude` or `... chatgpt` lets the real model write a few, to be read by a person."""
from here import LAB, ROOT
import json, os, subprocess, sys, threading, time
from http.server import ThreadingHTTPServer
from pathlib import Path
from types import SimpleNamespace
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path[:0] = [ROOT, LAB]
import agents, agents_test, deeds, privacy, pulls_test, t3_test as t3                  # noqa: E402
from t3_test import BAD, W, check, says                                         # noqa: E402

START, t3.HOME = time.time(), t3.HOME.with_name("t3prompt")       # of its own: other tests with a pretend T3 Code may run at the same time
deeds.home, deeds.changes = lambda name, extra, named="": extra, lambda folder, since: DID        # what git says is tested in deeds_test.py, and asking it each time takes a slow machine minutes
DID = dict(files={}, before=0, git=True, base="", branch="", commits=[])
agents.Agents.AGAIN = .05                                          # all of it is said at once here
until, SHOWN = agents_test.until, privacy.names.hides
KEY = "ghp_" + "abcdefghij0123456789" * 2
GOOD = "Make the three calls at the same time.\nKeep the session as it is.\nDone when the form shows sooner.\nTell me the times before and after."
MADE_UP = "Fix it in src/other.js, please, and tell me."
FIX, CODEX = dict(act="ask", proper=True, to=["the login page thread"], text="fix it"), dict(act="send", proper=True, to=["Codex"], text="fix the test")
NEW = dict(act="new", proper=True, app="T3 Code", text="show the wind too")
ASK, ASK_CODEX = "write the login page thread a proper prompt to fix it", "write codex a proper prompt to fix the test"


def command(line, input=b"", **_):
    """What the pretend command of T3 Code does, without a program of its own each time. That one is tested in t3_test.py."""
    got = W.command([x for x in line[1:] if x != "--json"], input.decode()); wrong = isinstance(got, str)
    return SimpleNamespace(returncode=int(wrong), stdout=b"" if wrong else json.dumps(got).encode(), stderr=got.encode() if wrong else b"")


t3.T.subprocess = SimpleNamespace(run=command, Popen=lambda *_, **__: None, DEVNULL=subprocess.DEVNULL, TimeoutExpired=subprocess.TimeoutExpired)
OPEN = []


class Mind:
    """Writes what the test wants, one after the other, and keeps what it was asked."""

    def __init__(self, *texts): self.texts, self.got, self.wait, self.first, self.meanwhile = list(texts), [], 0, None, None

    def ask(self, text, *_, before=None, **__):
        if self.first: self.first()
        if before: before()
        self.got.append(text); time.sleep(self.wait)
        if self.meanwhile: self.meanwhile()
        x = self.texts.pop(0) if len(self.texts) > 1 else self.texts[0]
        if isinstance(x, Exception): raise x
        return dict(final=x)


def made(said, *texts, yes=True, at="a1", plain=False):
    """plain: without T3 Code, only the pretend apps of agents_test.py."""
    while OPEN: OPEN.pop().close()              # the one before: hundreds of them, each looking at its apps now and then, are too much for a small machine
    W.calls.clear(); a, h, g, *_ = (*agents_test.made(said, yes)[:2], None) if plain else t3.made(said, yes, at)
    OPEN.append(a); h.cards, h.engaged, h.mind, h.owners, h.over = [], False, Mind(*texts or (GOOD,)), [], []; a.look()
    def brain(kind="fast", whose=None): h.owners.append(whose); return h.mind
    def approve(what, item="", many=()): h.cards.append((what, list(many) or [item])); return h.yes() if callable(h.yes) else h.yes
    h.brain, h.forget, h.approve = brain, h.over.append, approve; return a, h, g


def after(a, then):
    """Right after the next look at everything that a message comes from and where it goes."""
    real = a.afresh
    def once(m): a.afresh = real; got = real(m); then(); return got
    a.afresh = once


def done(a, h, n=1): return until(lambda: not a.writing and len(h.spoken) >= n)
def quiet(a): return until(lambda: not a.writing)
def sent(): return [(c[0][2], c[1]) for c in W.calls if c[0][:2] in (["thread", "send"], ["thread", "start"])]
def hide(*names): privacy.names.hides = lambda app, title="": next((n for n in names if n in f"{title} {app}"), "")
def shown(): privacy.names.hides = SHOWN; W.threads[0]["title"] = "Login page"


def words():
    """What a model made up is found, and what it only wrote differently is not."""
    given = "Look at src\\login.js and the `loadSettings()` in it. It takes forty seconds, 1,200 rows. The branch is fix-menu. See https://example.com/a?b=1 and version 0.4.2"
    for text in ("Look at src/login.js.", "login.js calls loadSettings three times.", "It takes 40 seconds.", "There are 1200 rows, 1,200 of them.", "Work on fix-menu.", "Read https://example.com/a?b=1.", "It is 0.4.2.",
                 "Check the front-end and/or the back-end.", "Read/write both, e.g. the first 3.", "`loadSettings()` waits.", "Nothing exact is here."):
        check(f"{text!r} is all known", agents.odd(text, given) == [], agents.odd(text, given))
    for text, what in (("Change src/session.js first.", "src/session.js"), ("Run `npm test`.", "npm test"), ("It should take 250 ms.", "250"), ("Call saveSettings after that.", "saveSettings"),
                       ("See https://example.com/other.", "https://example.com/other"), ("Use the user_id.", "user_id"), ("Look in lib/a/b.", "lib/a/b")):
        check(f"{text!r}: {what} is made up", agents.odd(text, given) == [what], agents.odd(text, given))
    for text, want in (("```\nFix it now, please.\n```", "Fix it now, please."), ("Here is the message:\n\nFix **all** of it.", "Fix all of it."), ('"Fix the menu."', "Fix the menu."), ("Use 2 ** 3 there.", "Use 2 ** 3 there."), (None, "")):
        check(f"only the message is left of {str(text)[:30]!r}", agents.Agents.tidy(text) == want, agents.Agents.tidy(text))
    check("and no key", KEY not in agents.Agents.tidy(f"Take {KEY} for it."))


def goes():
    """From his words to the chat."""
    W.talk["a1"] = [("user_message", "The login page takes four seconds."), ("assistant_message", f"loadSettings() in src/login.js calls the server three times. The key is {KEY}.")]
    DID.update(files={"src/login.js": "changed"}, branch="quick-login"); a, h, g = made(ASK); a.serve(FIX, g); quiet(a); DID.update(files={}, branch=""); check("the model gets what changed in that project since the chat began", len(h.mind.got) == 1 and "Branch quick-login." in h.mind.got[0] and "src/login.js" in h.mind.got[0], h.mind.got)
    a, h, g = made("write the login page thread a proper prompt to make those calls at the same time"); step = dict(FIX, text="make those calls at the same time")
    t = time.time(); got = a.serve(step, g); check("he hears at once that it is being written", "You see it before it goes out" in got and time.time() - t < 1, got); done(a, h)
    check("he sees all of it, line by line, and which chat it is for", h.cards == [("Send this to Login page in T3 Code", GOOD.split("\n"))], h.cards)
    check("and that is what arrives, to the letter", len(sent()) == 1 and sent()[0][0] == "a1" and GOOD in sent()[0][1], sent())
    got = h.mind.got[0]; check("the model got his words, the chat and where it goes", len(h.mind.got) == 1 and all(x in got for x in ("make those calls at the same time", "src/login.js", "The user: The login page takes four seconds.", "'Login page'", "lamp-shop")), got[-900:]); check("but no key", KEY not in got)
    check("it wrote in a conversation of its own, which is over", len(h.owners) == 1 and h.owners[0] is not None and h.over == h.owners, (h.owners, h.over))
    check("then he hears that it is there, and nothing is left to change", "has it" in h.spoken[-1] and "is not sent" not in a.around() and "no message here" in says(lambda: a.serve(dict(act="ask", proper=True, change="shorter"), g)), h.spoken)
    a, h, g = made("tell the login page thread to make those calls at the same time"); says(lambda: a.serve(dict(act="ask", to=["the login page thread"], text="Make those calls at the same time."), g))
    check("without the word it goes out as he said it, as ever", not h.mind.got and not h.cards and "Make those calls at the same time." in sent()[0][1], (h.cards, sent()))
    a, h, g = made("write the banana thread a proper prompt to fix it"); check("a chat that is not there: he hears it now, and nothing is written", "banana" in says(lambda: a.serve(dict(FIX, to=["the banana thread in T3 Code"]), g)) and not h.mind.got and not a.writing)
    a, h, g = made("write a proper prompt"); check("for whom", "which agent" in says(lambda: a.serve(dict(act="ask", proper=True, text="fix it"), g))); check("and what", "what should the agent do" in says(lambda: a.serve(dict(act="ask", proper=True, to=["Codex"]), g)))
    a, h, g = made("write the login page and the firefox thread a proper prompt to fix it"); a.serve(dict(FIX, act="send", to=["the login page thread", "the firefox menu thread"]), g); done(a, h)
    check("two of them: one message, shown for each", sorted(x[0] for x in sent()) == ["a1", "b2"] and len(h.cards) == 2 and len(h.mind.got) == 1 and "2 agents" in h.mind.got[0], (sent(), h.cards))
    a, h, g = made(ASK); h.mind.wait = .3; a.serve(FIX, g); check("said twice: one message", "at that message already" in a.serve(FIX, g)); done(a, h); check("and one question", len(sent()) == 1 and len(h.cards) == 1, h.cards)
    a, h, g = made(ASK, "Fix the form.\n\n  Keep   these\u202e words.\nTell me.\nAnd then stop."); a.serve(FIX, g); done(a, h); check("what goes out is what the card shows, space by space", h.cards[0][1] == ["Fix the form.", "Keep these words.", "Tell me.", "And then stop."] and sent()[0][1].endswith("\n".join(h.cards[0][1])), (h.cards, sent()))
    W.talk["a1"] = [("user_message", "word " * 176 + KEY)]; a, h, g = made(ASK); a.serve(FIX, g); done(a, h); check("a key at the place where the chat is cut: no half of it", "ghp_" not in h.mind.got[0], h.mind.got[0][-200:])
    W.talk["a1"] = []; a, h, g = made(ASK); a.serve(FIX, g); done(a, h); check("a chat without a word in it yet", len(sent()) == 1, h.spoken)
    a, h, g = made(ASK_CODEX, plain=True); a.hub["codex"].down = agents.NotOpen("codex: Codex is not open"); a.look(); a.serve(CODEX); done(a, h)
    check("its app is closed: it is written, shown and kept until that is open", len(h.cards) == 1 and [k["text"] for k in a.kept] == [GOOD] and "not open" in h.spoken[-1], (h.cards, a.kept, h.spoken)); check("and his next word does not send it again", "no message here" in says(lambda: a.serve(dict(CODEX, text="", change="shorter")))); a.close()

    W.threads[0]["pullRequests"] = [pulls_test.pull(133)]
    for more in (None, dict(change="shorter")):
        a, h, g = made("write the thread for pr 133 a proper prompt to fix it", yes=not more); a.serve(dict(FIX, to=["the thread for PR 133"]), g); done(a, h)
        if more: h.yes, n = True, len(h.spoken); a.serve(dict(act="ask", proper=True, **more), g); done(a, h, n + 1)
        check(f"a thread by its pull request{', and changed' * bool(more)}", [x[0] for x in sent()] == ["a1"] and all(x[0] == "Send this to Login page in T3 Code" for x in h.cards), (sent(), h.cards, h.spoken))
    W.threads[0]["pullRequests"] = []


def changes():
    """No, and then?"""
    second, again = "Make the three calls at the same time.\nDo not touch the tests.\nDone when the form shows sooner.\nTell me the times.", dict(act="ask", proper=True)
    a, h, g = made(ASK, GOOD, second, yes=False); a.serve(FIX, g); done(a, h); around = a.around()
    check("he says no: nothing goes out, and he can say what is wrong", not sent() and "Say what should be different" in h.spoken[-1], (sent(), h.spoken)); check("the brain knows the message and how to change it", all(x in around for x in ('"change":', "Keep the session as it is.", "Login page in T3 Code")), around[-700:])
    h.said, h.yes, n, g.at, g.url = "leave out the session and say that it must not touch the tests", True, len(h.spoken), "b2", ""; got = a.serve(dict(again, change=h.said), g); done(a, h, n + 1); asked = h.mind.got[-1]
    check("changed: the model gets the message so far and what is wrong with it", "changing" in got and all(x in asked for x in ("=== The message so far ===\n" + GOOD, "must not touch the tests", "fix it")), asked[-700:])
    check("he sees the new one, and it goes to the same chat, though he is in another by now", h.cards[-1] == ("Send this to Login page in T3 Code", second.split("\n")) and [x[0] for x in sent()] == ["a1"] and second in sent()[0][1], (h.cards, sent()))
    for to in (None, ["the login page thread"]):
        a, h, g = made(ASK, yes=False); a.serve(FIX, g); done(a, h); h.yes, n = True, len(h.spoken); a.serve(dict(again, to=to), g); done(a, h, n + 1); check('"send it after all": the very same, and no model is asked', len(h.mind.got) == 1 and len(sent()) == 1 and GOOD in sent()[0][1] and len(h.cards) == 2, (sent(), h.cards))
    a, h, g = made(ASK, yes=False); a.serve(FIX, g); done(a, h); W.threads[0]["title"] = "Login form"; h.yes, n = True, len(h.spoken); a.serve(again, g); done(a, h, n + 1); W.threads[0]["title"] = "Login page"; check("that chat has another name by now: it is still that one", [x[0] for x in sent()] == ["a1"] and "Login form" in h.cards[-1][0], (sent(), h.cards))
    a, h, g = made(ASK, yes=False); a.serve(FIX, g); done(a, h); h.yes, n = True, len(h.spoken); a.serve(dict(again, to=["the firefox menu thread"]), g); done(a, h, n + 1); check('"no, to the Firefox one"', [x[0] for x in sent()] == ["b2"], sent())
    a, h, g = made(ASK); h.yes = lambda: setattr(h, "engaged", True); a.serve(FIX, g); quiet(a); check('"no, shorter" is being done already: nobody talks into it', not h.spoken and not sent(), h.spoken)
    a, h, g = made("write this thread a proper prompt to fix it"); g.url = ""; h.mind.meanwhile = lambda: setattr(g, "at", "b2"); a.serve(dict(FIX, to=["this thread"]), g); done(a, h); check('"this thread" is the one that he was in when he said it', [x[0] for x in sent()] == ["a1"], sent())
    a, h, g = made(ASK, GOOD, second); h.yes = lambda: len(h.cards) > 1 or bool(a.serve(dict(again, change="shorter"), g)); a.serve(FIX, g); quiet(a); check("a yes on the card that a newer one took the place of sends nothing", len(h.cards) == 2 and len(sent()) == 1 and second in sent()[0][1], (h.cards, sent()))
    a, h, g = made(ASK); h.yes = lambda: len(h.cards) > 1 or bool(says(lambda: a.serve(again, g))); a.serve(FIX, g); done(a, h); check("asked for once more while the card is up: one message", len(sent()) == 1 and len(h.cards) == 1, (sent(), h.cards))
    a, h, g = made(ASK); up, looked, yes = threading.Event(), threading.Event(), threading.Event(); h.yes = lambda: up.set() or yes.wait(9); a.serve(FIX, g); up.wait(9); after(a, lambda: (looked.set(), until(lambda: a.draft is None)))
    later = threading.Thread(target=lambda: h.known.append(says(lambda: a.serve(again, g)))); later.start(); looked.wait(9); yes.set(); later.join(20); quiet(a); check("asked for once more, and it goes out while that is looked up: one message", len(sent()) == 1 and len(h.cards) == 1 and "no message here any more" in str(h.known), (sent(), h.cards, h.known))
    for more in ({}, dict(change="friendlier")):
        a, h, g = made(ASK, GOOD, yes=False); a.serve(FIX, g); done(a, h); h.yes, real, at, there, on = True, a.afresh, iter(range(9)), threading.Event(), threading.Event()
        def slow(m): got = real(m); next(at) == 1 and (there.set(), on.wait(9)); return got           # the second time is right before the card
        a.afresh = slow; a.serve(dict(again, **more), g); there.wait(9); a.serve(dict(again, change="and leave the tests alone"), g); on.set(); quiet(a); asked = h.mind.got[-1]
        check(f"{'one change more' if more else 'a change'} while the one before is not shown yet: one message, and it has {'both' if more else 'it'}", len(sent()) == 1 and len(h.cards) == 2 and "leave the tests alone" in asked and ("friendlier" in asked) == bool(more), (len(sent()), h.cards, asked[-300:]))
    a, h, g = made(ASK_CODEX, plain=True); x = a.hub["codex"]; real = x.send; x.send = lambda *z, **y: (h.known.append(says(lambda: a.serve(dict(again, change="shorter")))), real(*z, **y))[1]; a.serve(CODEX); quiet(a); x.send = real; check('"shorter" after his yes, while it is on its way: too late, and he hears that', len(x.sent) == len(h.cards) == len(h.mind.got) == 1 and "no message here any more" in str(h.known), (x.sent, h.cards, h.known)); a.stop()
    a, h, g = made(ASK, yes=False); a.serve(FIX, g); done(a, h); h.yes = lambda: bool(h.known.append(says(lambda: a.serve(dict(again, to=["login page in T3 Code"]), g)))) or True; a.serve(again, g); quiet(a); check("asked for twice, by two names of the same chat: one message", len(sent()) == 1 and len(h.cards) == 2 and "already" in str(h.known), (sent(), h.cards, h.known))
    a, h, g = made(ASK, GOOD, "This one is for the Firefox thread and nobody has seen it.", second); more = lambda: (a.serve(dict(FIX, to=["the firefox menu thread"]), g), until(lambda: len(h.mind.got) == 2), time.sleep(.1), "Keep the session" in a.around() and "nobody has seen it" not in a.around() and h.known.append("first"))
    h.yes = lambda: len(h.cards) == 1 and more() and False; a.serve(FIX, g); quiet(a); check("a second one is ready while he still looks at the first: \"shorter\" is about the first", h.known == ["first"] and len(h.cards) == 2, (h.known, h.cards))
    a, h, g = made("make it shorter"); check("nothing to change", "no message here" in says(lambda: a.serve(dict(again, change="shorter"), g)))
    a, h, g = made("write codex and the video edit chat in claude a proper prompt to fix the test", plain=True); x, c = a.hub["codex"], a.hub["claude"]; real = c.send; c.send = lambda *_, **__: (_ for _ in ()).throw(agents.ConnectError("claude: no answer")); both = dict(CODEX, to=["Codex", "Video edit in Claude"])
    a.serve(both); done(a, h); c.send = real; got = says(lambda: a.serve(dict(again))); check("one of two has it: his next word does not send it there again", len(x.sent) == 1 and "what should the agent do" in got and "no answer" in h.spoken[-1], (x.sent, got, h.spoken))
    a, h, g = made(ASK_CODEX, plain=True); x = a.hub["codex"]; x.landed = lambda *_: (_ for _ in ()).throw(agents.ConnectError("codex: no answer")); a.serve(CODEX); done(a, h); check("it took the message and then does not answer: it is out, and is not sent again", len(x.sent) == 1 and "checking that it arrives" in h.spoken[-1] and "what should the agent do" in says(lambda: a.serve(dict(again))), (x.sent, h.spoken)); a.stop()
    for landed, why in ((PermissionError(13, "in use"), "it cannot read there whether it arrived"), (None, "something else goes wrong after that")):
        a, h, g = made(ASK_CODEX, plain=True); x = a.hub["codex"]; push = a.push
        if landed: x.landed = lambda *_: (_ for _ in ()).throw(landed)
        else: a.push = lambda what, *_, **k: (_ for _ in ()).throw(RuntimeError("x")) if what == "sent" else push(what, *_, **k)
        a.serve(CODEX); done(a, h); check(f"{why}: he hears that, and it is not sent again", len(x.sent) == 1 and ("checking that it arrives" if landed else "do not know whether the message arrived") in h.spoken[-1] and "what should the agent do" in says(lambda: a.serve(dict(again))), (x.sent, h.spoken)); a.push = push; a.stop()
    a, h, g = made(ASK, yes=False); a.serve(FIX, g); done(a, h); h.yes, n = lambda: (_ for _ in ()).throw(RuntimeError("no card")), len(h.spoken); a.serve(again, g); done(a, h, n + 1); there = bool(a.draft); h.yes, n = True, len(h.spoken); a.serve(again, g); done(a, h, n + 1)
    check("the card does not come up: nothing was sent, he hears just that, and can still send it", there and "nothing was sent" in h.spoken[n - 1] and len(sent()) == 1, (h.spoken, sent()))
    a, h, g = made(ASK_CODEX, plain=True); x = a.hub["codex"]; real = x.send; x.send = lambda *_, **__: (_ for _ in ()).throw(agents.ConnectError("codex: no answer")); a.serve(CODEX); done(a, h); x.send, n = real, len(h.spoken); a.serve(again); done(a, h, n + 1); check("nobody has it, because the app did not take it: he can send it after all", len(x.sent) == 1 and x.sent[0][1] == GOOD, (x.sent, h.spoken))


def fresh():
    """A new chat, in the project he named."""
    folder = Path(W.projects[1]["workspaceRoot"]); folder.mkdir(parents=True, exist_ok=True); (folder / "forecast.py").write_text("x", "utf-8"); (folder / ".secret").write_text("x", "utf-8")
    text = "Show the wind too.\nStart in forecast.py.\nLeave the rain as it is.\nTell me how you checked it."
    a, h, g = made("start a new thread in the weather notes project with a proper prompt to show the wind too", text, "Show the wind.\nOnly that.\nStart in forecast.py.\nTell me when it is done.", yes=False); a.serve(NEW, g); done(a, h); got = h.mind.got[0]
    check("what lies in its folder is known", len(h.mind.got) == 1 and "forecast.py" in got and ".secret" not in got and "knows nothing but this message" in got, got[-400:]); check("he sees where it goes", h.cards == [("Send this to a new chat in weather notes in T3 Code", text.split("\n"))], h.cards)
    h.said, h.yes, n = "no, shorter", True, len(h.spoken); a.serve(dict(act="ask", proper=True, change="shorter"), g); done(a, h, n + 1); check('"shorter" names no project, and it still begins in the same one', len(sent()) == 1 and sent()[0][0] == "p2" and "Only that." in sent()[0][1], sent())
    a, h, g = made("start a new codex chat with a proper prompt to compare two lamps", plain=True); a.serve(dict(act="new", proper=True, app="Codex", text=f"compare two lamps for my desk and say which one is brighter {KEY}")); done(a, h)
    check("in Codex the chat is called what he wanted, and not after the first line of the message", "compare two lamps for my desk and" in h.spoken[-1] and len(h.cards) == 1, h.spoken); check("and the key is nowhere", KEY not in f"{h.spoken} {h.cards} {h.mind.got}")
    a, h, g = made("start a new thread in the banana project with a proper prompt to fix it"); got = says(lambda: a.serve(dict(NEW, folder="banana"), g)); check("a project that is not there: he hears it before anything is written", "no project 'banana'" in got and not h.mind.got, got)
    a, h, g = made("start a new claude chat with a proper prompt to fix it", plain=True); check("an app that cannot start one: the same", "only" in says(lambda: a.serve(dict(NEW, app="Claude"))) and not h.mind.got)
    a, h, g = made("start a new thread in the weather notes project with a proper prompt to show the wind too"); h.yes = lambda: hide("weather notes") or True; a.serve(NEW, g); quiet(a); shown(); check("the project is private by the time he says yes: nothing goes there", len(h.cards) == 1 and not sent(), (h.cards, sent()))
    a, h, g = made("start a new thread in the weather notes project with a proper prompt to show the wind too"); t = a.hub["t3"]; get, late = t._get, []; h.yes = lambda: hide("T3 Code") or setattr(t, "_get", lambda path: late.append(path) or get(path)) or True; a.serve(NEW, g); quiet(a); shown(); check("T3 Code itself is private by then: it is not even asked", len(h.cards) == 1 and not sent() and not late, (sent(), late))
    called, named = W.projects[1]["title"], lambda: W.projects[1].update(title="Diary") or True
    for when in ("before the model gets it", "while it is written", "while he is asked", "while another chat gets it instead"):
        a, h, g = made("start a new thread in the weather notes project with a proper prompt to show the wind too", text, yes=False); hide("Diary")
        if "gets it" in when and "model" in when: h.mind.first = named
        elif "written" in when: h.mind.meanwhile = named
        elif "asked" in when: h.yes = named
        else: a.serve(NEW, g); done(a, h); h.yes = named
        a.serve(dict(act="ask", proper=True, to=["the firefox menu thread"]) if "instead" in when else NEW, g); quiet(a); check(f"the project gets a private name {when}: it goes no further", not sent() and len(h.cards) == ("asked" in when) + 2 * ("instead" in when) and len(h.mind.got) == ("model" not in when) and "is not sent" not in a.around(), (sent(), h.cards, h.spoken)); W.projects[1]["title"] = called; shown()
    keep, standing, codex, claude = [x["id"] for x in W.threads], W.projects[1].get("defaultModelSelection"), dict(instanceId="codex", model="gpt-6.3"), dict(instanceId="claudeAgent", model="opus[1m]")
    for what, more, default, now in (("Codex", {"with": "Codex"}, None, None), ("one of its models", {"with": "GPT 6.3"}, None, None), ("the usual one of that project, which is Codex,", {}, codex, None), ("the usual one of that project", {}, claude, codex)):
        W.projects[1]["defaultModelSelection"] = default; a, h, g = made(f"start a new thread in the weather notes project with {what} and a proper prompt to show the wind too", text); h.yes = lambda: hide("Codex") or now and W.projects[1].update(defaultModelSelection=now) or True
        a.serve(dict(NEW, **more), g); quiet(a); there, h.yes, n = a.around(), True, len(h.mind.got); shut = says(lambda: a.serve(dict(NEW, **more, text="show the snow too"), g))
        for x in ({}, dict(change="shorter")): says(lambda: a.serve(dict(act="ask", proper=True, to=["the firefox menu thread"], **x), g)); quiet(a)
        shown()
        check(f"{what} is to work in it, and Codex works there and is private by the time he says yes: the same", len(h.cards) == 1 and not sent() and "is not sent" not in there, (h.cards, sent(), h.spoken, there)); check("  and the next one is not even written", len(h.mind.got) == n and "left alone" in shut, shut)
    W.projects[1]["defaultModelSelection"] = claude; a, h, g = made("start a new thread in the weather notes project with a proper prompt to show the wind too", text, yes=False); a.serve(NEW, g); done(a, h); there, n = "is not sent" in a.around(), len(h.mind.got); W.projects[1]["defaultModelSelection"] = codex; hide("Codex"); h.yes = True
    got = [says(lambda: a.serve(dict(act="ask", proper=True, to=["the firefox menu thread"], **x), g)) for x in ({}, dict(change="shorter"))]; quiet(a); told = a.around(); shown(); check("Codex works there since he said no, and is private: the brain is not told, and it goes to no other one", there and "is not sent" not in told and len(h.mind.got) == n and not sent(), (there, told, got, sent()))
    W.projects[1]["defaultModelSelection"], was, W.threads[0]["modelSelection"], login = claude, W.threads[0]["modelSelection"], claude, dict(act="ask", proper=True, to=["the login page thread"])
    changed = {"a new project gets a private name": (NEW, named), "Codex takes over in it": (NEW, lambda: W.projects[1].update(defaultModelSelection=codex)), "the project that it was first for gets a private name": (login, named),
               "Codex takes over in that one": (login, lambda: W.projects[1].update(defaultModelSelection=codex)), "the chat that gets it instead gets a private name": (login, lambda: W.threads[0].update(title="Diary")), "a chat gets a private name": (FIX, lambda: W.threads[0].update(title="Diary"))}
    for what, (step, now) in changed.items():
        for nth in (1, 2, 3, 4):                # T3 Code answers more than once after his yes. Whatever stands in an answer that came before it goes out is looked at
            a, h, g = made(ASK if step is FIX else "start a new thread in the weather notes project with a proper prompt to show the wind too", text); h.yes = step is not login
            if step is login: a.serve(NEW, g); done(a, h)
            hide("Diary", "Codex"); t, late = a.hub["t3"], []; get = t._get
            def answer(path, count=iter(range(1, 99))):
                if next(count) == nth: now(); late.append(bool(sent()))
                return get(path)
            h.yes = lambda: setattr(t, "_get", answer) or True; n = len(h.spoken); a.serve(step, g); done(a, h, n + 1); quiet(a); shown(); t._get = get; W.projects[1].update(title=called, defaultModelSelection=claude); W.threads[:] = [x for x in W.threads if x["id"] in keep]
            check(f"{what} just before T3 Code answers for time {nth} after his yes: it goes nowhere, if that was before it went out", not sent() or late != [False], (sent(), late, h.spoken))
    W.threads[0]["modelSelection"] = was
    for what, step, now in (("the chat has another name", FIX, lambda: W.threads[0].update(title="Login form")), ("the project has another name", NEW, lambda: W.projects[1].update(title="Rain notes")), ("the project is gone", NEW, lambda: W.projects[1].update(deletedAt="2026-12-27T00:00:00Z")), ("there are two of that chat", FIX, lambda: W.threads.append(dict(W.threads[0]))), ("he has made Codex private, which works in that chat all along,", FIX, lambda: hide("Codex"))):
        a, h, g = made(ASK if step is FIX else "start a new thread in the weather notes project with a proper prompt to show the wind too", text); h.yes = lambda: now() or True; a.serve(step, g); done(a, h); shown(); W.projects[1].update(title=called, deletedAt=None); W.threads[:] = W.threads[:len(keep)]
        check(f"{what} by the time he says yes: it is not what he saw, and does not go out", len(h.cards) == 1 and not sent() and "could not verify" in h.spoken[-1], (sent(), h.spoken))
    for then in (claude, codex): W.projects[1]["defaultModelSelection"] = codex; a, h, g = made("start a new thread in the weather notes project with a proper prompt to show the wind too", text); h.yes = lambda: W.projects[1].update(defaultModelSelection=then) or True; a.serve(NEW, g); done(a, h); check("none of them is private: it begins there, also if another one works there by now", len(sent()) == 1, (sent(), h.spoken)); W.threads.pop()
    W.projects[1]["defaultModelSelection"] = standing
    for name in ("weather notes", "T3 Code", "Codex"):
        W.projects[1]["defaultModelSelection"] = codex; a, h, g = made("start a new thread in the weather notes project with a proper prompt to show the wind too", text, yes=False); a.serve(NEW, g); done(a, h); there = "is not sent" in a.around()
        after(a, lambda: hide(name)); told = a.around(); shown(); check(f"{name} gets private while the brain is being told: it is not told", there and "is not sent" not in told and a.draft is None, told)
    W.projects[1]["defaultModelSelection"] = standing
    a, h, g = made("start a new thread in the weather notes project with a proper prompt to show the wind too", text, yes=False); a.serve(NEW, g); done(a, h); hide("Diary"); named(); one = a.around(); W.projects[1]["title"] = called; two = a.around(); h.yes = True; got = says(lambda: a.serve(dict(act="ask", proper=True), g)); quiet(a); shown()
    check("the project had a private name when the brain was to be told: that message is gone for good", "is not sent" not in one + two and "what should the agent do" in got and not sent(), (one, two, got, sent()))
    a, h, g = made("start a new codex chat with a proper prompt to fix it", plain=True); h.yes = lambda: hide("Codex") or True; a.serve(dict(NEW, app="Codex")); quiet(a); shown(); check("Codex is private by the time he says yes: no new chat in it", len(h.cards) == 1 and not a.hub["codex"].talk, h.cards)


def moment(a, what="chat"):
    """It is private, T3 Code is asked just then by whomever, and it is as before again."""
    codex, home = dict(modelSelection=dict(instanceId="codex", model="gpt-6.3")), next(p for p in W.projects if p["id"] == W.threads[0]["projectId"])
    now = dict(chat=[(W.threads[0], dict(title="Diary"))], home=[(home, dict(title="Diary")), (W.threads[0], dict(archivedAt="2026-12-27T00:00:00Z"))], project=[(W.projects[1], dict(title="Diary"))], agent=[(W.projects[1], dict(defaultModelSelection=codex["modelSelection"]))], by=[(W.threads[0], codex)], away=[(W.threads[0], dict(title="Diary", archivedAt="2026-12-27T00:00:00Z"))], gone=[(home, dict(title="Diary")), (W.threads[0], dict(id=None))], last=[(t, codex) for t in W.threads])[what]
    was = [(x, {k: x.get(k) for k in new}) for x, new in now]
    for x, new in now: x.update(new)
    a.hub["t3"]._shell()
    for x, old in was: x.update(old)


def wrong():
    """What can go wrong while it is written, or while he looks at it."""
    a, h, g = made(ASK, MADE_UP, "Fix it, find out where, and tell me."); a.serve(FIX, g); done(a, h); check("a file that nobody spoke of: it is written once more, without", len(h.mind.got) == 2 and "src/other.js. Write the message again" in h.mind.got[1] and len(sent()) == 1 and "other.js" not in sent()[0][1], (h.spoken, sent()))
    a, h, g = made(ASK, MADE_UP); a.serve(FIX, g); done(a, h, 2); check("still there: he hears where to look", "src/other.js" in h.spoken[0] and "do not know where" in h.spoken[0] and len(h.mind.got) == 2, h.spoken)
    for text, why in ((agents.ConnectError("claude: no answer"), "no answer"), (RuntimeError("x"), "nothing was sent"), ("Ok.", "nothing was sent")):
        a, h, g = made(ASK, text); a.serve(FIX, g); done(a, h); check(f"the model {'says ' + text if isinstance(text, str) else 'fails'}: he hears it, and nothing goes out", why in h.spoken[-1] and not sent() and not h.cards and h.over == h.owners, h.spoken)
    lets = dict(stop=lambda a: a.stop(), letgo=lambda a: a.letgo(), forget=lambda a: a.forget(time.time() - 60), private=lambda a: hide("Login"), renamed=lambda a: W.threads[0].update(title="Diary"))
    for what, now in lets.items():
        for when in ("before the model gets it", "while it is written", "before it is written once more", "while he is asked"):
            a, h, g = made(ASK, *([MADE_UP] if "once" in when else [GOOD])); hide("Diary")
            if "gets" in when: h.mind.first = lambda: now(a)
            elif "asked" in when: h.yes = lambda: now(a) or True
            else: h.mind.meanwhile = lambda: now(a)
            a.serve(FIX, g); quiet(a); left = "is not sent" in a.around() or bool(a.drafted(600))
            check(f"{what} {when}: it goes no further", not sent() and len(h.cards) == ("asked" in when) and len(h.mind.got) == ("gets" not in when), (sent(), h.cards, len(h.mind.got), h.spoken))
            what in ("stop", "forget", "private", "renamed") and check("  and nothing of it is left", not left, a.draft); shown()
    a, h, g = made(ASK, yes=False); a.serve(FIX, g); done(a, h); n = len(h.mind.got); hide("Login"); there = "is not sent" in a.around(); a.look()
    tries = [says(lambda: a.serve(dict(act="ask", proper=True, **x), g)) for x in (dict(change="shorter"), dict(to=["the firefox menu thread"]), dict(to=["the firefox menu thread"], change="shorter"))]; quiet(a); shown(); check("private since he said no: it is not told, not changed and goes to no other one", not there and len(h.mind.got) == n and not sent() and all("Trouble" in str(x) for x in tries), (there, tries, sent()))
    a, h, g = made(ASK, yes=False); a.serve(FIX, g); done(a, h); n = len(h.mind.got); hide("Diary"); W.threads[0]["title"] = "Diary"; got = says(lambda: a.serve(dict(act="ask", proper=True, to=["the firefox menu thread"], change="shorter"), g)); quiet(a); shown(); check("it has a private name since: the same", len(h.mind.got) == n and not sent(), (got, sent()))
    for step in ({}, dict(change="shorter")):
        a, h, g = made(ASK, yes=False); a.serve(FIX, g); done(a, h); hide("Diary"); h.yes, n = True, len(h.mind.got); after(a, lambda: moment(a))
        got = says(lambda: a.serve(dict(act="ask", proper=True, to=["the firefox menu thread"], **step), g)); quiet(a); shown(); check(f"it had a private name for a moment while {'a change' if step else 'another chat for it'} was looked up: it was dropped, and stays so", len(h.mind.got) == n and not sent() and len(h.cards) == 1 and "no message here any more" in got, (got, sent()))
    said, opus, standing, models = "start a new thread in the weather notes project with a proper prompt to show the wind too", dict(instanceId="claudeAgent", model="opus[1m]"), W.projects[1].get("defaultModelSelection"), [t["modelSelection"] for t in W.threads]
    for when in ("while it is looked up", "before the model gets it", "while it is written", "while he is asked"):
        for who, what, step in (("a chat that it goes to", "chat", FIX), ("the first of two that it goes to", "chat", dict(FIX, to=["the login page thread", "the firefox menu thread"])), ("the chat that it was first for", "chat", dict(act="ask", proper=True, to=["the firefox menu thread"], change="shorter")),
                                ("the chat that gets it instead", "chat", dict(act="ask", proper=True, to=["the login page thread"], change="shorter")), ("the project", "project", NEW), ("the project that it was first for", "project", dict(act="ask", proper=True, to=["the firefox menu thread"], change="shorter")),
                                ("the usual agent of the project", "agent", NEW), ("the agent that he used last there", "last", NEW), ("the project of a chat that is in the archive just then", "home", FIX), ("the project of a chat that is not in the list just then", "gone", FIX), ("a chat that is in the archive just then", "away", FIX), ("whoever works in that chat", "by", FIX)):
            W.projects[1]["defaultModelSelection"] = None if what == "last" else opus; [t.update(modelSelection=opus) for t in W.threads if what in ("last", "by")]; a, h, g = made(ASK if step is FIX or what == "chat" else said, yes=False); find, project, now = a.find, a.project, lambda: moment(a, what)
            if "change" in step: a.serve(NEW if what == "project" else dict(FIX, to=["the firefox menu thread"]) if "instead" in who else FIX, g); done(a, h)
            hide("Codex" if what in ("agent", "last", "by") else "Diary"); h.yes, n, m, first = True, len(h.mind.got), len(h.cards), [now]; once = lambda got: (first and first.pop()(), got)[1]
            if "looked" in when: a.find, a.project = (lambda *z, **y: once(find(*z, **y))), (lambda *z, **y: once(project(*z, **y)))
            elif "gets" in when: h.mind.first = now
            elif "written" in when: h.mind.meanwhile = now
            else: h.yes = lambda: now() or True
            got = says(lambda: a.serve(step, g)); quiet(a); left = "is not sent" in a.around(); shown(); [t.update(modelSelection=x) for t, x in zip(W.threads, models)]
            check(f"{who} is private for a moment {when}: it goes no further", not sent() and len(h.cards) - m == ("asked" in when) * (1 + ("two" in who)) and len(h.mind.got) - n == ("written" in when or "asked" in when) and left == ("instead" in who and "asked" not in when) and any(x in f"{got} {h.spoken[-1:]}" for x in ("could not verify", "no message here any more", "that is private")), (got, sent(), h.cards, h.spoken))
    for what, now in (("the project is private for a moment", lambda a: moment(a, "project")), ("its usual agent is", lambda a: moment(a, "agent")), ("he says stop", lambda a: a.letgo())):
        W.projects[1]["defaultModelSelection"] = opus; a, h, g = made(said); ad = a.hub["t3"]; start = ad.new; ad.new = lambda *z, **y: (now(a), start(*z, **y))[1]; hide("Codex" if "agent" in what else "Diary"); a.serve(NEW, g); quiet(a); shown()
        check(f"{what} at the very last, when T3 Code is about to begin the thread: it does not begin", len(h.cards) == 1 and not sent() and ("that is private" in h.spoken[-1] if "private" in what or "agent" in what else not h.spoken), (sent(), h.spoken))
    for when in ("before the model gets it", "while he is asked"):
        W.projects[1]["defaultModelSelection"] = opus; a, h, g = made(said); hide("Codex"); now = lambda: W.projects[1].update(defaultModelSelection=dict(instanceId="codex", model="gpt-6.3")) or True
        if "gets" in when: h.mind.first = now
        else: h.yes = now
        a.serve(NEW, g); quiet(a); shown(); check(f"Codex is private, and is the usual agent of that project since {when}: it does not begin", len(h.mind.got) == len(h.cards) == ("asked" in when) and not sent() and "could not verify" in h.spoken[-1], (sent(), h.cards, h.spoken))
    for what, now, back in (("is called something else", lambda: W.threads[0].update(title="Shop colours"), lambda name: W.threads[0].update(title=name)), ("is there twice", lambda: W.threads.append(dict(W.threads[0])), lambda name: W.threads.pop())):
        for when in ("before the model gets it", "while it is written", "while he is asked"):
            a, h, g = made(ASK); name = W.threads[0]["title"]
            if "gets" in when: h.mind.first = now
            elif "written" in when: h.mind.meanwhile = now
            else: h.yes = lambda: now() or True
            a.serve(FIX, g); quiet(a); back(name); check(f"that chat {what} {when}: he hears that, and it goes no further", not sent() and len(h.cards) == ("asked" in when) and len(h.mind.got) == ("gets" not in when) and "could not verify" in h.spoken[-1], (sent(), h.cards, h.spoken))
    for what in ("a chat in Codex", "Codex itself"):
        for when in ("before the model gets it", "while it is written", "while he is asked"):
            a, h, g = made(ASK_CODEX, plain=True); x = a.hub["codex"]; row = x.rows[0]; "itself" in what or hide("Diary")
            def now():
                if "itself" in what: hide("Codex")
                else: x.rows[0] = (row[0], "Diary", *row[2:])
                a.look(); x.rows[0] = row; "itself" in what and shown()
                return True
            if "gets" in when: h.mind.first = now
            elif "written" in when: h.mind.meanwhile = now
            else: h.yes = now
            a.serve(CODEX); quiet(a); shown(); check(f"{what} is private for a moment {when}: it goes no further", not x.sent and len(h.cards) == ("asked" in when) and len(h.mind.got) == ("gets" not in when), (x.sent, h.cards, h.spoken))
    W.projects[1]["defaultModelSelection"] = standing
    a, h, g = made("no, to the login page thread", yes=False); a.serve(dict(FIX, to=["the firefox menu thread"]), g); done(a, h); hide("Diary"); moment(a); h.yes = True; a.serve(dict(act="ask", proper=True, to=["the login page thread"]), g); quiet(a); shown(); check("the other chat was private before he spoke of it, and is not any more: that one gets it", [x[0] for x in sent()] == ["a1"], (sent(), h.spoken))
    a, h, g = made(said, yes=False); a.serve(NEW, g); done(a, h); W.projects[1]["deletedAt"], h.yes, n = "2026-12-27T00:00:00Z", True, len(h.mind.got); told = a.around(); got = says(lambda: a.serve(dict(act="ask", proper=True, to=["the login page thread"], change="shorter"), g)); quiet(a); W.projects[1]["deletedAt"] = None; check("the project is gone since he said no: the brain is not told, and it is not used for another chat", "is not sent" not in told and "not there any more" in got and len(h.mind.got) == n and not sent(), (told, got, sent()))
    a, h, g = made(said, yes=False); a.serve(NEW, g); done(a, h); h.yes = lambda: hide("weather notes") or True; a.serve(dict(act="ask", proper=True, folder="lamp-shop"), g); quiet(a); shown(); check("begun in another project instead, and the first one is private by the time he says yes: nothing goes there", len(h.cards) == 2 and "lamp" in h.cards[-1][0] and not sent(), (h.cards, sent()))
    a, h, g = made(ASK_CODEX, plain=True, yes=False); a.hub["codex"].down = agents.NotOpen("codex: Codex is not open"); a.look(); a.serve(CODEX); done(a, h); h.yes = lambda: hide("Codex") or True; a.serve(dict(act="ask", proper=True, to=["Video edit in Claude"])); quiet(a); shown(); check("it was for Codex, which is closed, and private by the time he says yes to another one: that one does not get it", len(h.cards) == 2 and not a.hub["claude"].sent, (h.cards, a.hub["claude"].sent))
    a, h, g = made(ASK, yes=False); a.serve(FIX, g); done(a, h); W.threads.append(None); h.yes, n = True, len(h.mind.got); got = [says(lambda: a.serve(dict(act="ask", proper=True, **x), g)) for x in ({}, dict(change="shorter"))]; quiet(a); told = a.around(); W.threads.pop(); check("T3 Code answers in a way that nobody knows: he hears that, and nothing goes out", all("a way I do not know" in x for x in got) and len(h.mind.got) == n and not sent() and "is not sent" not in told, (got, sent()))
    a, h, g = made(ASK, yes=False); a.serve(FIX, g); done(a, h); hide("Diary"); h.yes = lambda: W.threads[0].update(title="Diary") or True; a.serve(dict(act="ask", proper=True, to=["the firefox menu thread"]), g); quiet(a); shown(); check("it gets one while he is asked whether another chat gets it instead: that one does not", len(h.cards) == 2 and not sent(), (h.cards, sent()))
    a, h, g = made(ASK, yes=False); a.serve(FIX, g); done(a, h); a.forget(0); check("forgotten with the rest", a.draft is None and "is not sent" not in a.around()); a, h, g = made(ASK, yes=False); a.serve(FIX, g); done(a, h); a.forget(time.time() + 1); check("but not what was before that", bool(a.draft))
    a, h, g = made(ASK_CODEX, plain=True); x = a.hub["codex"]; h.yes = lambda: setattr(x, "down", agents.ConnectError("codex: no list")) or True; a.serve(CODEX); done(a, h); x.down = None; check("the app does not say what it is called now: nothing goes out, and he can still send it", not x.sent and not a.kept and "could not verify" in h.spoken[-1] and a.draft, (x.sent, h.spoken))
    a, h, g = made(ASK_CODEX, plain=True); x = a.hub["codex"]; row, x.down = x.rows[0], agents.NotOpen("codex: Codex is not open"); a.look(); hide("Diary"); h.mind.meanwhile = lambda: setattr(x, "down", None); h.yes = lambda: x.rows.__setitem__(0, (row[0], "Diary", *row[2:])) or True; a.serve(CODEX); quiet(a); shown()
    check("its app opens while it is written, and the chat gets a private name while he is asked: nothing goes there", len(h.cards) == 1 and not x.sent and not a.kept, (h.cards, x.sent, h.spoken))
    for named in ("while the card is up", "after he said no"):
        a, h, g = made("write codex and the video edit chat in claude a proper prompt to fix the test", plain=True, yes=False); x = a.hub["codex"]; row, x.down = x.rows[0], agents.NotOpen("codex: Codex is not open"); a.look(); hide("Diary"); h.mind.meanwhile = lambda: setattr(x, "down", None); name = lambda: x.rows.__setitem__(0, (row[0], "Diary", *row[2:]))
        if "card" in named: h.yes = name
        a.serve(CODEX); done(a, h); "card" in named or name(); there, n = a.around(), len(h.mind.got); got = [says(lambda: a.serve(dict(act="ask", proper=True, to=["Video edit in Claude"], **more))) for more in (dict(change="shorter"), {})]; quiet(a); shown()
        check(f"its app opened while it was written, and that chat gets a private name {named}: the brain is not told, and it goes to no other one", len(h.cards) == 1 and "is not sent" not in there and len(h.mind.got) == n and not a.hub["claude"].sent and not x.sent, (h.cards, there, got))
    model = W.threads[0]["modelSelection"]; W.threads[0]["modelSelection"] = dict(instanceId="claudeAgent", model="opus[1m]"); a, h, g = made(ASK, yes=False); hide("Codex"); h.yes = lambda: W.threads[0].update(modelSelection=model) or True; a.serve(FIX, g); quiet(a); there = a.around(); got = says(lambda: a.serve(dict(act="ask", proper=True, to=["the firefox menu thread"], change="shorter"), g)); quiet(a); shown()
    check("Codex is private, and works in that thread by the time he says yes: it goes nowhere, and the brain is not told", len(h.cards) == 1 and a.draft is None and not sent() and "is not sent" not in there and len(h.mind.got) == 1, (sent(), there, got))
    for what, now in dict(forget=lambda a: a.forget(0), stop=lambda a: a.stop(), private=lambda a: hide("Login"), closed=lambda a: hide("T3 Code")).items():
        a, h, g = made(ASK, yes=False); a.serve(FIX, g); done(a, h); after(a, lambda: now(a)); check(f"{what} while the brain is being told: it is not told", "is not sent" not in a.around() and a.draft is None); shown()
    a, h, g = made(ASK_CODEX, plain=True, yes=False); a.hub["codex"].down = agents.NotOpen("codex: Codex is not open"); a.look(); a.serve(CODEX); done(a, h); there = "is not sent" in a.around(); hide("Codex"); check("Codex is closed, and private since he said no: the brain is not told", there and "is not sent" not in a.around(), a.around()); shown()
    a, h, g = made(ASK); hide("Diary"); h.yes = lambda: (W.threads[0].update(title="Diary"), h.known.append(a.around()))[0]; a.serve(FIX, g); quiet(a); shown(); check("it gets a private name while the card is up: the brain is not told, also before the next look", len(h.known) == 1 and "Keep the session" not in h.known[0], h.known)
    for what in ("stop", "letgo", "forget"):
        a, h, g = made(ASK); find = a.find; a.find = lambda *z, **y: (find(*z, **y), lets[what](a))[0]; got = says(lambda: a.serve(FIX, g)); quiet(a); check(f"{what} while the chat is looked up: nothing is written", got == "Stopped" and not h.mind.got and not h.cards and not a.composing, (got, h.mind.got, h.cards))
    for flag in ("TRUE", ["true"], 1, "false", False, None, "no"):
        his = "Fix the login without changing the layout."; a, h, g = made(f"tell codex to {his}", his, plain=True); a.serve(dict(CODEX, text=his, proper=flag)); quiet(a); proper = flag in ("TRUE", 1) or flag == ["true"]; check(f"proper={flag!r}: it is {'written and shown, also if the model only repeats his words' if proper else 'sent as he said it'}", len(h.mind.got) == len(h.cards) == proper and len(a.hub["codex"].sent) == 1, (h.mind.got, h.cards))
    a = agents_test.made()[0]; check("what a model at home carries stays short", len(a.SHORT) < 900 and "proper prompt" in a.SHORT, len(a.SHORT)); check("and it gets the rest when he asks for one", all(a.WHEN.search(x) for x in ("write codex a proper prompt to fix the menu", "turn that into a good prompt for claude", "give the login page thread detailed instructions")) and not a.WHEN.search("open the command prompt"))
    check("while it is written there is something to stop", not a.summing() and (a.composing.add(agents.Written(0)), a.summing())[1] and (a.letgo(), not a.summing())[1])


def real(use):
    """The real model. A person reads what it writes."""
    import host, parts
    parts.NOW = parts.read("none"); parts.NOW["brain"]["use"] = use
    W.talk["a1"] = [("user_message", "The login page takes four seconds to show the form. Find out why."), ("assistant_message", "The form waits for `loadSettings()` in src/login.js, which calls the server three times one after the other. `session.js` needs the result of the first one. I have not changed anything.")]
    for act, said, text in (("ask", "write the login page thread a proper prompt to make those calls run at the same time but don't break the session thing", "make those calls run at the same time but don't break the session thing"),
                            ("ask", "give the login page thread a detailed prompt, is it worth caching the settings", "is it worth caching the settings"), ("new", "start a new thread in lamp shop with a proper prompt to clean up the prices", "clean up the prices")):
        a, h, g = made(said, yes=False); h.brain = lambda kind="fast", whose=None: host.Mind("brain"); t = time.time(); a.serve(dict(act=act, proper=True, text=text, **(dict(app="T3 Code", folder="lamp-shop") if act == "new" else dict(to=["the login page thread"]))), g); until(lambda: h.cards, 90)
        print(f"--- {said}\n" + "\n".join([h.cards[0][0], *h.cards[0][1]] if h.cards else h.spoken) + f"\n    ({time.time() - t:.1f} s; {h.spoken[:1]})\n", flush=True); quiet(a)


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 0), t3.Server); threading.Thread(target=server.serve_forever, daemon=True).start()
    for p in W.projects: p["workspaceRoot"] = str(t3.HOME / "code" / Path(p["workspaceRoot"]).name)
    t3.home(server.server_address[1])
    if sys.argv[1:]: real(sys.argv[1]); sys.stdout.flush(); os._exit(0)
    words(); goes(); changes(); fresh(); wrong()
    print("prompt: " + (f"{len(BAD)} bad: {BAD}" if BAD else "all good") + f", after {time.time() - START:.0f} s"); sys.stdout.flush(); os._exit(bool(BAD))
