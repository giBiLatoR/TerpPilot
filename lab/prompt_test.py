"""\"Write Codex a proper prompt for ...": his few words become a whole message, he sees all of it, and it can be changed before it goes out. The model is made up here, and so are the apps. No window, nothing goes to the internet.
`prompt_test.py claude` or `... chatgpt` lets the real model write a few, to be read by a person."""
from here import LAB, ROOT
import json, os, sys, threading, time
from http.server import ThreadingHTTPServer
from pathlib import Path
from types import SimpleNamespace
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path[:0] = [ROOT, LAB]
import agents, agents_test, pc, privacy, t3_test as t3                         # noqa: E402
from t3_test import BAD, W, check, says                                      # noqa: E402

START, t3.HOME = time.time(), t3.HOME.with_name("t3prompt")       # of its own: other tests with a pretend T3 Code may run at the same time
until = agents_test.until
privacy.names.all = lambda: ["Diary"]         # he keeps something private, or nobody looks what is
KEY = "ghp_" + "abcdefghij0123456789" * 2
GOOD = "Make the three calls at the same time.\nKeep the session as it is.\nDone when the form shows sooner.\nTell me the times before and after."


class Mind:
    """Writes what the test wants, one after the other, and keeps what it was asked."""

    def __init__(self, *texts): self.texts, self.got, self.wait, self.while_ = list(texts), [], 0, None

    def ask(self, text, *_, still=None, **__):
        still and still()
        self.got.append(text); time.sleep(self.wait)
        if self.while_: self.while_()
        x = self.texts.pop(0) if len(self.texts) > 1 else self.texts[0]
        if isinstance(x, Exception): raise x
        return dict(final=x)


def made(said, *texts, yes=True, at="a1", plain=False):
    a, h, g, *_ = (*agents_test.made(said, yes)[:2], None) if plain else t3.made(said, yes, at)
    h.cards, h.engaged, h.mind = [], False, Mind(*texts or (GOOD,)); h.brain = lambda kind="fast": h.mind; a.look()

    def approve(what, item="", many=(), still=None):
        if still and not still(): return False
        h.cards.append((what, list(many) or [item])); return h.yes() if callable(h.yes) else h.yes
    h.approve = approve; return a, h, g


def done(a, h, n=1): return until(lambda: not a.writing and len(h.spoken) >= n)
def sent(): return [(c[0][2], c[1]) for c in W.calls if c[0][:2] in (["thread", "send"], ["thread", "start"])]


def words():
    """What a model made up is found, and what it only wrote differently is not."""
    given = "Look at src\\login.js and the `loadSettings()` in it. It takes forty seconds, 1,200 rows. The branch is fix-menu. See https://example.com/a?b=1 and version 0.4.2"
    for text in ("Look at src/login.js.", "login.js calls loadSettings three times.", "It takes 40 seconds.", "There are 1200 rows, 1,200 of them.", "Work on fix-menu.", "Read https://example.com/a?b=1.", "It is 0.4.2.", "Check the front-end and/or the back-end.", "Read/write both, e.g. the first 3.", "`loadSettings()` waits.", "Nothing exact is here."):
        check(f"{text!r} is all known", agents.odd(text, given) == [], agents.odd(text, given))
    for text, what in (("Change src/session.js first.", "src/session.js"), ("Run `npm test`.", "npm test"), ("It should take 250 ms.", "250"), ("Call saveSettings after that.", "saveSettings"), ("See https://example.com/other.", "https://example.com/other"), ("Use the user_id.", "user_id"), ("Look in lib/a/b.", "lib/a/b")):
        check(f"{text!r}: {what} is made up", agents.odd(text, given) == [what], agents.odd(text, given))
    for text, want in (("```\nFix it now, please.\n```", "Fix it now, please."), ("Here is the message:\n\nFix **all** of it.", "Fix all of it."), ('"Fix the menu."', "Fix the menu."), ("Use 2 ** 3 there.", "Use 2 ** 3 there."), (f"Take {KEY} for it.", None), (None, "")):
        got = agents.Agents.tidy(text); check(f"only the message is left of {str(text)[:30]!r}", KEY not in got if want is None else got == want, got)


def goes():
    """From his words to the chat."""
    W.talk["a1"] = [("user_message", "The login page takes four seconds."), ("assistant_message", f"loadSettings() in src/login.js calls the server three times. The key is {KEY}.")]
    a, h, g = made("write the login thread a proper prompt to make those calls at the same time"); W.calls.clear(); step = dict(act="ask", proper=True, to=["the login thread"], text="make those calls at the same time")
    t = time.time(); got = a.serve(step, g); check("he hears at once that it is being written", "You see it before it goes out" in got and time.time() - t < .5, got); done(a, h)
    check("he sees all of it, line by line, and which chat it is for", h.cards == [("Send this to Login page in T3 Code", GOOD.split("\n"))], h.cards); check("and that is what arrives, to the letter", len(sent()) == 1 and sent()[0][0] == "a1" and GOOD in sent()[0][1], sent())
    check("the model got his words, the chat and where it goes", all(x in h.mind.got[0] for x in ("make those calls at the same time", "src/login.js", "The user: The login page takes four seconds.", "'Login page'", "lamp-shop")) and len(h.mind.got) == 1, h.mind.got[0][-900:]); check("but no key", KEY not in h.mind.got[0])
    check("then he hears that it is there", h.spoken and "has it" in h.spoken[-1], h.spoken); check("it is out, so the brain is not told of it any more", "is not sent" not in a.around()); check("and it is not changed afterwards", "out already" in says(lambda: a.serve(dict(act="ask", proper=True, change="shorter"), g)))
    a, h, g = made("tell the login page thread to make those calls at the same time"); W.calls.clear(); says(lambda: a.serve(dict(act="ask", to=["the login page thread"], text="Make those calls at the same time."), g)); check("without the word it goes out as he said it, as ever", not h.mind.got and not h.cards and "Make those calls at the same time." in sent()[0][1], (h.cards, sent()))
    a, h, g = made("write the banana thread a proper prompt to fix it"); check("a chat that is not there: he hears it now, and nothing is written", "banana" in says(lambda: a.serve(dict(act="ask", proper=True, to=["the banana thread in T3 Code"], text="fix it"), g)) and not h.mind.got and not a.writing)
    a, h, g = made("write a proper prompt"); check("for whom", "for which agent" in says(lambda: a.serve(dict(act="ask", proper=True, text="fix it"), g))); check("and what", "what should the agent do" in says(lambda: a.serve(dict(act="ask", proper=True, to=["Codex"]), g)))


def changes():
    """No, and then?"""
    first, second = GOOD, "Make the three calls at the same time.\nDo not touch the tests.\nDone when the form shows sooner.\nTell me the times."
    a, h, g = made("write the login thread a proper prompt to make those calls at the same time", first, second, yes=False); W.calls.clear(); a.serve(dict(act="ask", proper=True, to=["the login thread"], text="make those calls at the same time"), g); done(a, h)
    check("he says no: nothing goes out, and he can say what is wrong", not sent() and "Say what should be different" in h.spoken[-1], (sent(), h.spoken)); until(lambda: '"change":' in a.around()); around = a.around(); check("the brain knows the message and how to change it", '"change":' in around and "Keep the session as it is." in around and "Login page in T3 Code" in around, around[-700:])
    h.said, h.yes, n = "leave out the session and say that it must not touch the tests", True, len(h.spoken); g.at = "b2"; g.url = ""; got = a.serve(dict(act="ask", proper=True, change="leave out the session and say that it must not touch the tests"), g); done(a, h, n + 1)
    check("changed: the model gets the message so far and what is wrong with it", "changing" in got and "=== The message so far ===\n" + first in h.mind.got[-1] and "must not touch the tests" in h.mind.got[-1] and "make those calls at the same time" in h.mind.got[-1], h.mind.got[-1][-700:])
    check("he sees the new one, and it goes to the same chat, though he is in another by now", h.cards[-1] == ("Send this to Login page in T3 Code", second.split("\n")) and [x[0] for x in sent()] == ["a1"] and second in sent()[0][1], (h.cards, sent()))
    a, h, g = made("write the login thread a proper prompt to make those calls at the same time", yes=False); W.calls.clear(); a.serve(dict(act="ask", proper=True, to=["the login thread"], text="make those calls at the same time"), g); done(a, h); h.yes, n = True, len(h.spoken); a.serve(dict(act="ask", proper=True), g); done(a, h, n + 1)
    check('"send it after all": the very same, and no model is asked', len(h.mind.got) == 1 and len(sent()) == 1 and GOOD in sent()[0][1] and len(h.cards) == 2, (sent(), h.cards))
    a, h, g = made("write the login thread a proper prompt to fix it", yes=False); W.calls.clear(); a.serve(dict(act="ask", proper=True, to=["the login thread"], text="fix it"), g); done(a, h); h.yes, n = True, len(h.spoken); a.serve(dict(act="ask", proper=True, to=["the firefox menu thread"]), g); done(a, h, n + 1); check('"no, to the Firefox one"', [x[0] for x in sent()] == ["b2"], sent())
    a, h, g = made("write the login thread a proper prompt to fix it"); h.yes = lambda: setattr(h, "engaged", True); W.calls.clear(); a.serve(dict(act="ask", proper=True, to=["the login thread"], text="fix it"), g); until(lambda: not a.writing); check('"no, shorter" is being done already: nobody talks into it', not h.spoken and not sent(), h.spoken)
    check("nothing to change", "no message here" in says(lambda: made("make it shorter")[0].serve(dict(act="ask", proper=True, change="shorter"), g))); a.forget(0); check("forgotten with the rest", a.draft is None and "is not sent" not in a.around())
    a, h, g = made("write the login thread a proper prompt to fix it", yes=False); a.serve(dict(act="ask", proper=True, to=["the login thread"], text="fix it"), g); done(a, h); hides = privacy.names.hides
    try: privacy.names.hides = lambda app, title="": "it" if "Login" in title else ""; check("of a chat that is private now the brain hears nothing", "Keep the session" not in a.around())
    finally: privacy.names.hides = hides


def fresh():
    """A new chat, in the project he named."""
    folder = Path(W.projects[1]["workspaceRoot"]); folder.mkdir(parents=True, exist_ok=True); (folder / "forecast.py").write_text("x", "utf-8"); (folder / ".secret").write_text("x", "utf-8")
    text = "Show the wind too.\nStart in forecast.py.\nLeave the rain as it is.\nTell me how you checked it."
    a, h, g = made("start a new thread in the weather notes project with a proper prompt to show the wind too", text, "Show the wind.\nOnly that.\nStart in forecast.py.\nTell me when it is done.", yes=False); W.calls.clear(); a.serve(dict(act="new", proper=True, app="T3 Code", text="show the wind too"), g); done(a, h)
    check("what lies in its folder is known", "forecast.py" in h.mind.got[0] and ".secret" not in h.mind.got[0] and "knows nothing but this message" in h.mind.got[0] and len(h.mind.got) == 1, h.mind.got[0][-400:]); check("he sees where it goes", h.cards[0][0] == "Send this to a new chat in weather notes in T3 Code" and h.cards[0][1] == text.split("\n"), h.cards)
    h.said, h.yes, n = "no, shorter", True, len(h.spoken); a.serve(dict(act="ask", proper=True, change="shorter"), g); done(a, h, n + 1); check('"shorter" names no project, and it still begins in the same one', len(sent()) == 1 and sent()[0][0] == "p2" and "Only that." in sent()[0][1], sent())
    a, h, g = made("start a new codex chat with a proper prompt to compare two lamps", plain=True); a.serve(dict(act="new", proper=True, app="Codex", text="compare two lamps for my desk and say which one is brighter")); done(a, h); check("in Codex the chat is called what he wanted, and not after the first line of the message", "compare two lamps for my desk and" in h.spoken[-1] and h.cards, h.spoken)
    a, h, g = made("start a new thread in the banana project with a proper prompt to fix it"); got = says(lambda: a.serve(dict(act="new", proper=True, app="T3 Code", folder="banana", text="fix it"), g)); check("a project that is not there: he hears it before anything is written", "no project 'banana'" in got and not h.mind.got, got)


def wrong():
    """What can go wrong while it is written."""
    a, h, g = made("write the login thread a proper prompt to fix it", "Fix it in src/other.js, please, and tell me.", "Fix it, find out where, and tell me."); W.calls.clear(); a.serve(dict(act="ask", proper=True, to=["the login thread"], text="fix it"), g); done(a, h)
    check("a file that nobody spoke of: it is written once more, without", len(h.mind.got) == 2 and "src/other.js. Write the message again" in h.mind.got[1] and len(sent()) == 1 and "other.js" not in sent()[0][1], (h.spoken, h.mind.got[-1][-300:], sent()))
    a, h, g = made("write the login thread a proper prompt to fix it", "Fix it in src/other.js, please, and tell me."); a.serve(dict(act="ask", proper=True, to=["the login thread"], text="fix it"), g); done(a, h, 2); check("still there: he hears where to look", "src/other.js" in h.spoken[0] and "do not know where" in h.spoken[0] and len(h.mind.got) == 2, h.spoken)
    for text, why in ((agents.ConnectError("claude: no answer"), "no answer"), (RuntimeError("x"), "nothing was sent"), ("Ok.", "nothing was sent")):
        a, h, g = made("write the login thread a proper prompt to fix it", text); W.calls.clear(); a.serve(dict(act="ask", proper=True, to=["the login thread"], text="fix it"), g); done(a, h); check(f"the model {'says ' + text if isinstance(text, str) else 'fails'}: he hears it, and nothing goes out", why in h.spoken[-1] and not sent() and not h.cards and not a.writing, h.spoken)
    a, h, g = made("write the login thread a proper prompt to fix it"); W.calls.clear(); h.mind.while_ = lambda: a.stop(); a.serve(dict(act="ask", proper=True, to=["the login thread"], text="fix it"), g); until(lambda: not a.writing); check('"stop" while it is written: no card and no message', not h.cards and not sent() and not h.spoken, (h.cards, h.spoken))
    for since, left in ((60, 0), (0, 1)):
        a, h, g = made("write the login thread a proper prompt to fix it"); W.calls.clear(); h.mind.while_ = lambda: a.forget(time.time() - since if since else time.time() + 1); a.serve(dict(act="ask", proper=True, to=["the login thread"], text="fix it"), g); until(lambda: not a.writing); check(f'"forget the last minute" while it is being written: {"it goes on, that was before" if left else "it is not shown any more"}', len(h.cards) == left and bool(a.draft) == bool(left), (h.cards, a.draft))
    hides = privacy.names.hides
    try:
        a, h, g = made("write the login thread a proper prompt to fix it"); W.calls.clear(); h.mind.while_ = lambda: setattr(privacy.names, "hides", lambda app, title="": "it" if "Login" in title else ""); a.serve(dict(act="ask", proper=True, to=["the login thread"], text="fix it"), g); done(a, h); check("the chat gets private while it is written: nothing goes there", not sent() and not h.cards and "do not see that one" in h.spoken[-1], (h.spoken, h.cards))
    finally: privacy.names.hides = hides
    real = privacy.names.hides; hide = lambda word: lambda *_, **__: setattr(privacy.names, "hides", lambda app, title="": "it" if word in f"{title} {app}" else "") or True
    fix = dict(act="ask", proper=True, to=["the login thread"], text="fix it"); ask = "write the login thread a proper prompt to fix it"
    for what, now in dict(stop=lambda a: a.stop(), letgo=lambda a: a.letgo(), forget=lambda a: a.forget(time.time() - 60), close=lambda a: a.close(), private=lambda a: hide("Login")()).items():
        for when_ in ("while it is written", "while he is asked", "when he hears what is odd"):
            a, h, g = made(ask, *([GOOD] if "odd" not in when_ else ["Fix it in src/other.js, please, and tell me."])); W.calls.clear()
            try:
                if "written" in when_: h.mind.while_ = lambda: now(a)
                elif "asked" in when_: h.yes = lambda: now(a) or True
                else: h.say = lambda text, **_: ("other.js" in text and now(a), h.spoken.append(text))
                a.serve(fix, g); until(lambda: not a.writing); privacy.names.hides = real if what != "private" else privacy.names.hides
                check(f"{what} {when_}: nothing goes out, and nothing of it is left", not sent() and len(h.cards) == ("asked" in when_) and "is not sent" not in (a.around() if what != "close" else "") and (what == "private" or a.draft is None) and not a.jobs, (sent(), h.cards, a.draft, h.spoken))
            finally: privacy.names.hides = real
    a, h, g = made(ask, yes=False); a.serve(fix, g); done(a, h); asked_ = len(h.mind.got)
    try: hide("Login")(); check("private since he said no: it is not read, not changed and not sent to another one", all("no message here" in says(lambda: a.serve(x, g)) or "what should the agent do" in says(lambda: a.serve(x, g)) for x in (dict(act="ask", proper=True, change="shorter"), dict(act="ask", proper=True, to=["the firefox menu thread"]), dict(act="ask", proper=True, to=["the firefox menu thread"], change="shorter"))) and len(h.mind.got) == asked_, h.mind.got[asked_:])
    finally: privacy.names.hides = real
    a, h, g = made(ask, "Fix it in src/other.js, please, and tell me."); h.mind.while_ = lambda: len(h.mind.got) == 1 and hide("Login")(); a.serve(fix, g); until(lambda: not a.writing); privacy.names.hides = real; check("private before it is written once more: the model gets nothing again", len(h.mind.got) == 1 and not h.cards, (len(h.mind.got), h.cards))
    a, h, g = made(ask); W.calls.clear(); h.mind.while_ = lambda: W.threads[0].update(title="Diary"); privacy.names.hides = lambda app, title="": "it" if title == "Diary" else ""
    try: a.serve(fix, g); until(lambda: not a.writing); check("it has a private name by now", not h.cards and not sent() and not any("Login" in x for x in h.spoken), (h.cards, h.spoken))
    finally: privacy.names.hides = real; W.threads[0]["title"] = "Login page"
    a, h, g = made("write the login and the firefox thread a proper prompt to fix it"); W.calls.clear(); h.yes = lambda: len(h.cards) > 1 or hide("Firefox")(); a.serve(dict(act="send", proper=True, to=["the login thread", "the firefox menu thread"], text="fix it"), g); until(lambda: not a.writing); privacy.names.hides = real; check("the second of two is private by the time the first is answered: its name is not shown, and neither gets it", len(h.cards) == 1 and not sent(), (h.cards, sent()))
    words_ = "Fix the login without changing the layout."
    for flag in ("TRUE", ["true"], 1, False, None, "no"):
        a, h, g = made("tell codex to fix the login without changing the layout", words_, yes=False, plain=True); a.serve(dict(act="send", proper=True, to=["Codex"], text="fix the login")); done(a, h); n = len(h.cards); says(lambda: a.serve(dict(act="send", to=["Codex"], text=words_, **({} if flag is None else dict(proper=flag))))); until(lambda: not a.writing); check(f"he said no to it. With proper={flag!r} he sees it again, though they are his words", len(h.cards) == n + 1 and not a.hub["codex"].sent, (h.cards, a.hub["codex"].sent))
    a, h, g = made("write codex and claude a proper prompt to fix the test", plain=True); a.hub["claude"].down = agents.NotOpen("claude: Claude is not open"); a.look(); a.serve(dict(act="ask", proper=True, to=["Codex", "Claude"], text="fix the test")); done(a, h); n = len(a.hub["codex"].sent); a.partly = None; check("one of two has it, the other gets it when it opens: said again nobody gets it twice", n == 1 and len(a.kept) == 1 and "out already" in says(lambda: a.serve(dict(act="ask", proper=True))) and len(a.hub["codex"].sent) == 1, (n, a.kept, h.spoken))
    a, h, g = made(ask); W.calls.clear(); h.yes = lambda: len(h.cards) > 1 or (says(lambda: a.serve(dict(act="ask", proper=True, to=["the login page thread"]), g)), True)[1]; a.serve(fix, g); done(a, h); check("asked for once more while he is asked, by another name: one message", len(sent()) == 1 and len(h.cards) == 1, (sent(), h.cards))
    a, h, g = made(ask, "Fix the form.\n\n  Keep   these\u202e words.\nTell me."); W.calls.clear(); a.serve(fix, g); done(a, h); check("what goes out is what the card shows, space by space", sent()[0][1].endswith("\n".join(h.cards[0][1])) and h.cards[0][1] == ["Fix the form.", "Keep these words.", "Tell me."], (h.cards, sent()))
    W.talk["a1"] = [("user_message", "word " * 176 + KEY)]; a, h, g = made(ask); a.serve(fix, g); done(a, h); check("a key at the place where the chat is cut: no half of it", "ghp_" not in h.mind.got[0], h.mind.got[0][-200:])
    a, h, g = made("start a new codex chat with a proper prompt", plain=True); at, a.hub["codex"].new = [], a.hub["codex"].new; a.serve(dict(act="new", proper=True, app="Codex", to="T3 Code", folder=str(t3.HOME), text=f"check {KEY} please")); done(a, h)
    check("a new chat in Codex: he sees the folder, and the key is in no title", str(t3.HOME)[:20] in h.cards[0][0] and KEY not in f"{at} {h.spoken} {h.cards} {h.mind.got}", (h.cards, at, h.spoken))
    a, h, g = made("write the login thread a proper prompt to fix it"); W.calls.clear(); h.mind.wait = .3; step = dict(act="ask", proper=True, to=["the login thread"], text="fix it"); a.serve(step, g); check("said twice: one message", "at that message already" in a.serve(step, g)); done(a, h); check("and one question", len(sent()) == 1 and len(h.cards) == 1, h.cards)
    a, h, g = made("write the login and the firefox thread a proper prompt to fix it"); W.calls.clear(); a.serve(dict(act="send", proper=True, to=["the login thread", "the firefox menu thread"], text="fix it"), g); done(a, h); check("two of them: the same message, shown for each", sorted(x[0] for x in sent()) == ["a1", "b2"] and len(h.cards) == 2 and len(h.mind.got) == 1 and "2 agents" in h.mind.got[0], (sent(), h.cards))
    a, h, g = made("write codex a proper prompt to fix the test", plain=True); a.hub["codex"].down = agents.NotOpen("codex: Codex is not open"); a.look(); a.serve(dict(act="ask", proper=True, to=["Codex"], text="fix the test")); done(a, h); check("its app is closed: the message is written, shown and kept until it is open", len(h.cards) == 1 and [k["text"] for k in a.kept] == [GOOD] and "not open" in h.spoken[-1], (h.spoken, h.cards, a.kept)); a.stop()
    W.talk["a1"] = []; a, h, g = made("write the login thread a proper prompt to fix it"); W.calls.clear(); a.serve(dict(act="ask", proper=True, to=["the login thread"], text="fix it"), g); done(a, h); check("a chat without a word in it yet", len(sent()) == 1, h.spoken)
    codex, stops = dict(act="send", proper=True, to=["Codex"], text="fix the test"), dict(stop=lambda a: a.stop(), forget=lambda a: a.forget(0), letgo=lambda a: a.letgo())
    for what, now in stops.items():             # at the last moment: he has said yes, and it is still here
        a, h, g = made("write codex a proper prompt to fix the test", plain=True); free, busy = threading.Event(), threading.Barrier(9, timeout=5)
        for _ in range(8): a.pool.submit(lambda: (busy.wait(), free.wait(5)))
        busy.wait(); a.serve(codex); until(lambda: h.cards and a.pool._work_queue.qsize()); now(a); free.set(); until(lambda: not a.writing); check(f"{what} while it waits in line: it does not go out", len(h.cards) == 1 and not a.hub["codex"].sent and not a.jobs and a.draft is None, (h.cards, a.hub["codex"].sent))
        a, h, g = made("write codex a proper prompt to fix the test", plain=True); app, send = a.hub["codex"], a.hub["codex"].send

        def shut_(*_, **__): now(a); raise agents.NotOpen("codex: Codex is not open")
        app.send = shut_; a.serve(codex); until(lambda: not a.writing); app.send = send; check(f"{what} just when its app closes: it is not kept for later", len(h.cards) == 1 and not a.kept and not app.sent, (h.cards, a.kept))
        a, h, g = made("write codex a proper prompt to fix the test", "Fix it in src/other.js, please, and tell me.", GOOD, plain=True); h.mind.while_ = lambda: len(h.mind.got) == 1 and now(a); a.serve(codex); until(lambda: not a.writing); check(f"{what} before it is written once more: the model is not asked again", len(h.mind.got) == 1 and not h.cards, (len(h.mind.got), h.cards))
    privacy.names.hides = lambda app, title="": "it" if title == "Diary" else ""
    try:
        name = lambda: W.threads[0].update(title="Diary")
        W.calls.clear(); a, h, g = made(ask); h.yes = lambda: (name(), True)[1]; a.serve(fix, g); until(lambda: not a.writing); check("it gets a private name while he is asked: nothing goes there", len(h.cards) == 1 and not sent(), (h.cards, sent())); W.threads[0]["title"] = "Login page"
        for look in (True, False):
            a, h, g = made(ask, yes=False); a.serve(fix, g); done(a, h); name(); look and a.look(); there = "is not sent" in a.around(); n = len(h.mind.got); h.yes = True; says(lambda: a.serve(dict(act="ask", proper=True, to=["the firefox menu thread"], change="shorter"), g)); until(lambda: not a.writing)
            check(f"a private name since he said no{', and T3 Code was looked at since' * look}: that message is not told, not changed and goes to no other one", not there and len(h.mind.got) == n and not sent(), (there, len(h.mind.got) - n, sent())); W.threads[0]["title"] = "Login page"
    finally: privacy.names.hides = real; W.threads[0]["title"] = "Login page"
    fake = agents_test.made()[0]; check("what a model at home carries stays short", len(fake.SHORT) < 900 and "proper prompt" in fake.SHORT, len(fake.SHORT)); check("and it gets the rest when he asks for one", all(fake.WHEN.search(x) for x in ("write codex a proper prompt to fix the menu", "turn that into a good prompt for claude", "give the login thread detailed instructions")) and not fake.WHEN.search("open the command prompt"))


def closed():
    """The app closes between his yes and the message, or does not say how its chats are called now."""
    ask, step, hides = "write codex a proper prompt to fix the test", dict(act="send", proper=True, to=["Codex"], text="fix the test"), privacy.names.hides
    def cut(said=ask, how=step):
        a, h, g = made(said, plain=True); ad, a.LOOKS = a.hub["codex"], .05; real = ad.send
        def send(*_, **__): ad.down = agents.NotOpen("codex: Codex is not open"); raise ad.down
        ad.send = send; says(lambda: a.serve(dict(how), g)); until(lambda: not a.writing); return a, h, ad, lambda: (setattr(ad, "send", real), setattr(ad, "down", None))
    a, h, ad, opens = cut(); check("it closed: the message is kept", len(a.kept) == 1 and not ad.sent, a.kept); opens(); check("and handed over, to the letter", until(lambda: len(ad.sent) == 1) and ad.sent[0][1] == GOOD and len(h.cards) == 1, (ad.sent, h.cards)); a.close()
    a, h, ad, opens = cut(); a.letgo(); check("he says stop right then: it is not kept, and he sees that", not a.kept and "does not go out" in str(h.pushed[-1]), (a.kept, h.pushed[-1])); opens(); time.sleep(.3); check("and does not go out later", not ad.sent and len(h.cards) == 1, ad.sent); a.close()
    a, h, ad, opens = cut(); a.kept[0]["at"] -= 90; a.letgo(); check("a stop minutes later is about something else", len(a.kept) == 1); a.close()
    a, h, ad, opens = cut("tell codex to fix the test", dict(act="send", to=["Codex"], text="Fix the test.")); a.letgo(); check("his own words are kept as ever", len(a.kept) == 1, a.kept); a.close()
    try:
        privacy.names.hides = lambda app, title="": "it" if title == "Diary" else ""
        a, h, ad, opens = cut(); a.kept[0]["at"] -= 700; row = ad.rows[0]; h.yes = lambda: ad.rows.__setitem__(0, (row[0], "Diary", *row[2:])) or True; opens(); until(lambda: not a.kept); check("it opens later and gets a private name while he is asked: nothing goes there", len(h.cards) == 2 and not ad.sent and "did not go out" in str(h.spoken + h.pushed), (h.cards, ad.sent, h.spoken)); a.close()
        a, h, g = made(ask, plain=True); ad = a.hub["codex"]; h.yes = lambda: setattr(ad, "down", agents.ConnectError("no list")) or True; says(lambda: a.serve(dict(step), g)); until(lambda: not a.writing); ad.down = None
        check("the app does not say how it is called now: nothing goes out, and he can still send it", not ad.sent and not a.kept and a.draft and not a.draft["sent"], (ad.sent, a.kept, h.spoken)); a.close()
        a, h, g = made(ask, plain=True, yes=False); ad = a.hub["codex"]; a.serve(dict(step), g); done(a, h); check("not sent: the brain knows it", "is not sent" in a.around()); ad.down = agents.ConnectError("no list"); check("but not while nobody can tell whether it is private", "is not sent" not in a.around() and a.draft); a.close()
        for what, how in (("the chat is gone from the list", lambda ad: setattr(ad, "list", lambda *_, **__: [])), ("the app closed", lambda ad: setattr(ad, "down", agents.NotOpen("codex: Codex is not open")))):
            a, h, g = made(ask, "Check the private totals.", plain=True, yes=False); ad = a.hub["codex"]; a.serve(dict(step), g); done(a, h); row = ad.rows[0]; ad.rows[0] = (row[0], "Diary", *row[2:]); how(ad)
            seen, h.said = a.around(), "make it shorter for the Video edit chat in Claude"; says(lambda: a.serve(dict(act="ask", proper=True, to=["Video edit in Claude"], change="shorter"), g)); until(lambda: not a.writing)
            check(f"it is private now and {what}: neither the brain nor the model gets the old message", "private totals" not in seen and not any("private totals" in x for x in h.mind.got[1:]) and len(h.cards) == 1, (seen[-300:], h.cards)); a.close()
        for shuts in ("claude", "codex"):       # one of two is closed when he asks for it, or the only one is and opens while it is written: its name is on the card all the same
            a, h, g = made("write Codex and the Video edit chat in Claude a proper prompt to fix the test" if shuts == "claude" else ask, "Check the private totals.", plain=True, yes=False); ad = a.hub["codex"]; a.hub[shuts].down = agents.NotOpen(f"{shuts}: it is not open"); h.mind.while_ = lambda: setattr(ad, "down", None)
            says(lambda: a.serve(dict(step, to=["Codex", "Video edit in Claude"][:1 + (shuts == "claude")]), g)); until(lambda: not a.writing); shown = "Fix flaky test" in h.cards[0][0]; row, h.mind.while_ = ad.rows[0], None; ad.rows[0] = (row[0], "Diary", *row[2:]); ad.down, a.hub["claude"].down = agents.NotOpen("codex: Codex is not open"), None
            seen, h.said = a.around(), "make it shorter for the Video edit chat in Claude"; says(lambda: a.serve(dict(act="ask", proper=True, to=["Video edit in Claude"], change="shorter"), g)); until(lambda: not a.writing)
            check(f"{shuts} was closed at first, and the one on the card is private now: neither the brain nor the model gets the old message", shown and "private totals" not in seen and not any("private totals" in x for x in h.mind.got[1:]) and len(h.cards) == 1, (shown, seen[-300:], h.cards)); a.close()
        a, h, g = made(ask, plain=True); ad = a.hub["codex"]; real, row, busy = ad.list, ad.rows[0], threading.Event()
        def slow(*x, **y): was = real(*x, **y); busy.set(); time.sleep(.4); return was
        def yes(): ad.list = slow; threading.Thread(target=a.look, daemon=True).start(); busy.wait(2); ad.list = real; ad.rows[0] = (row[0], "Diary", *row[2:]); return True
        h.yes = yes; says(lambda: a.serve(dict(step), g)); until(lambda: not a.writing); check("a look that began before he said yes does not count", busy.is_set() and not ad.sent and len(h.cards) == 1, ad.sent); a.close()
    finally: privacy.names.hides = hides
    a, h, g = made(ask, plain=True); ad, a.LOOKS, down = a.hub["codex"], .05, agents.NotOpen("codex: Codex is not open"); real, send, busy, go = ad.list, ad.send, threading.Event(), threading.Event(); ad.down = down; says(lambda: a.serve(dict(step), g)); until(lambda: not a.writing)
    def held(*x, **y): busy.set(); go.wait(2); return real(*x, **y)
    h.yes = lambda: setattr(ad, "list", held) or True; ad.down = None; busy.wait(2); a.letgo(); go.set(); check("it opens, he says yes, and then stop, while the chat is looked up once more: nothing goes out", until(lambda: a.keeper is None) and len(h.cards) == 2 and not ad.sent, (h.cards, ad.sent)); a.close()
    a, h, g = made(ask, plain=True); ad, a.LOOKS = a.hub["codex"], .05; send = ad.send; ad.down = down; says(lambda: a.serve(dict(step), g)); until(lambda: not a.writing); tried = threading.Event()
    def shuts(*_, **__): ad.down = down; tried.set(); raise down
    ad.send = shuts; ad.down = None; tried.wait(2); time.sleep(.2); check("it opens and closes again before the message is in: it is still one message", len(a.kept) == 1 and a.kept[0]["proper"], a.kept); ad.send = send; ad.down = None; check("which goes out once", until(lambda: a.keeper is None) and len(ad.sent) == 1, ad.sent); a.close()
    two = dict(step, to=["Codex", "Video edit in Claude"])
    for how in ("while it is handed over", "after it closed once more"):
        a, h, g = made("write Codex and the Video edit chat in Claude a proper prompt to fix the test", plain=True); x, c, a.LOOKS = a.hub["codex"], a.hub["claude"], .05; send, busy, go = x.send, threading.Event(), threading.Event()
        def keeps(*z, **y): busy.set(); go.wait(3); return send(*z, **y)
        h.yes = lambda: len(h.cards) != 2 or setattr(x, "down", down) or True; says(lambda: a.serve(dict(two), g)); until(lambda: not a.writing); x.send = keeps if how.startswith("while") else send; x.down = None; busy.wait(2) if how.startswith("while") else until(lambda: a.keeper is None)
        if how.startswith("after"): x.down = down
        says(lambda: a.serve(dict(two), g)); until(lambda: not a.writing); go.set(); x.down = None; until(lambda: a.keeper is None); check(f"said once more {how}: nobody gets it twice", len(x.sent) == len(c.sent) == 1, (x.sent, c.sent)); a.close()
    hub, n, first, go = agents.Hub(dict(codex=SimpleNamespace(list=lambda limit: slowly(), close=lambda: None))), [], threading.Event(), threading.Event()
    def slowly(): n.append(time.time()); len(n) == 1 and (first.set(), go.wait(2)); return [n[-1]]
    threading.Thread(target=hub.list, daemon=True).start(); first.wait(2); threading.Timer(.1, go.set).start(); t = time.time(); got = hub.list(fresh=True)[0]; check("asked afresh: what an app was asked before that does not count", got["ok"] and got["rows"][0] > t and len(n) == 2, (got, t)); n.clear(); go.clear(); first.clear(); threading.Thread(target=hub.list, daemon=True).start(); first.wait(2)
    check("and if it does not answer in time, nobody knows", not hub.list(fresh=True, wait=.1)[0]["ok"]); go.set(); hub.close()
    for shuts in (False, True):
        a, h, g = made("write Codex and the Video edit chat in Claude a proper prompt to fix the test", plain=True); x, c, a.LOOKS = a.hub["codex"], a.hub["claude"], .05 if not shuts else 30
        h.yes = lambda: len(h.cards) != 2 or setattr(c, "down", agents.NotOpen("claude: Claude is not open")) or True
        says(lambda: a.serve(dict(two), g)); until(lambda: not a.writing); check("one of two has it, the other waits", len(x.sent) == 1 and not c.sent and len(a.kept) == 1, (x.sent, c.sent, a.kept))
        if shuts: x.down = down
        else: c.down = None; until(lambda: a.keeper is None)
        says(lambda: a.serve(dict(two), g)); until(lambda: not a.writing); check(f"said once more{', and by now the first one is closed' if shuts else ' after the other got it too'}: nobody gets it twice", len(x.sent) == 1 and len(c.sent) == (not shuts) and not any(k["app"] == "codex" for k in a.kept), (x.sent, c.sent, a.kept)); a.close()
    once()


def once():
    """What waited and what he says once more come at the same moment, or the app says nothing after it took the message."""
    down, step, fix = agents.NotOpen("codex: Codex is not open"), dict(act="send", proper=True, to=["Codex"], text="fix the test"), "Fix the test."
    def waits(to=("Codex",), yes=True):
        """His own words, for a chat that opens later."""
        a, h, g = made("tell codex to fix the test", plain=True, yes=yes); x, a.LOOKS = a.hub["codex"], .05; x.down = down; says(lambda: a.serve(dict(act="send", to=list(to), text=fix), g)); return a, h, g, x
    def slowly(x, first, go):
        send, by = x.send, []
        def sends(*z, **y): by.append(threading.current_thread() is x.keeper()); len(by) == 1 and (first.set(), go.wait(3)); return send(*z, **y)
        x.send = sends; return by
    for how in ("what waited goes out", "what he says goes out"):
        a, h, g, x = waits(); keeper = a.keeper; x.keeper = lambda: keeper; a.LOOKS = .05 if how.startswith("what waited") else .4; first, go = threading.Event(), threading.Event(); by = slowly(x, first, go)
        x.down = None; got = []; again = threading.Thread(target=lambda: got.append(says(lambda: a.serve(dict(act="send", to=["Codex"], text=fix), g))), daemon=True)
        if how.startswith("what waited"): first.wait(3)
        again.start(); first.wait(3); time.sleep(.6); go.set(); again.join(5); until(lambda: a.keeper is None)
        check(f"{how} at the moment when the other one comes: it is there once, and he hears that it is", len(x.sent) == 1 and by == [how.startswith("what waited")] and "has it" in str(got) and not a.kept, (x.sent, by, got, a.kept)); a.close()
    a, h, g, x = waits(); keeper = a.keeper; x.keeper = lambda: keeper; first, go = threading.Event(), threading.Event(); send = x.send
    def fails(*_, **__): first.set(); go.wait(3); x.send = send; raise agents.ConnectError("codex: it did not take it")
    x.send = fails; x.down = None; first.wait(3); again = threading.Thread(target=lambda: says(lambda: a.serve(dict(act="send", to=["Codex"], text=fix), g)), daemon=True); again.start(); time.sleep(.2); go.set(); again.join(5); check("what waited does not get in, and what he says after it does", len(x.sent) == 1, x.sent); a.close()
    a, h, g, x = waits(); a.LOOKS = 30; x.rows.append(("x2", "Menu colours", *x.rows[0][2:])); x.down = None; many = a.look(only=["codex"])[0]["rows"]; says(lambda: a.serve(dict(act="send", to=[c["title"] for c in many], text=fix), g, many)); check("two chats of one app are two, whichever of them it waited for", len(x.sent) == len(many) == 2, (x.sent, many)); a.close()
    for kind in (agents.ConnectError("codex: no answer"), agents.NotOpen("codex: Codex is not open")):
        a, h, g, x = waits(); keeper = a.keeper; tried = threading.Event()
        def lost(*_, **__): tried.set(); raise kind
        x.landed, x.down = lost, None; tried.wait(3); until(lambda: a.keeper is None); check(f"it took the message and then {'closed' if isinstance(kind, agents.NotOpen) else 'does not answer'}: he does not hear that it failed", len(x.sent) == 1 and "did not go out" not in str(h.spoken) and "has your message" in str(h.spoken), (x.sent, h.spoken)); a.close()
    a, h, g = made("write codex a proper prompt to fix the test", plain=True); x, a.LOOKS = a.hub["codex"], .05; x.down = down; says(lambda: a.serve(dict(step), g)); until(lambda: not a.writing); first, go, send, n = threading.Event(), threading.Event(), x.send, len(h.pushed)
    def sends(*z, **y): first.set(); go.wait(3); return send(*z, **y)
    x.send = sends; h.yes = True; x.down = None; first.wait(3); a.letgo(); go.set(); until(lambda: a.keeper is None); check("he says stop while it is on its way: he does not hear that it stays here", len(x.sent) == 1 and not a.kept and "does not go out" not in str(h.pushed[n:]), (x.sent, h.pushed[n:])); a.close()
    hides = privacy.names.hides
    try:
        privacy.names.hides = lambda app, title="": "it" if title == "Diary" else ""
        a, h, g = made("write codex a proper prompt to fix the test", "Check the private totals.", "Check the private totals in src/other.js.", GOOD, plain=True, yes=False); x = a.hub["codex"]; a.serve(dict(step), g); done(a, h); row = x.rows[0]; h.mind.while_ = lambda: x.rows.__setitem__(0, (row[0], "Diary", *row[2:])); h.said, h.yes = "make it shorter for the Video edit chat in Claude", True
        says(lambda: a.serve(dict(act="send", proper=True, to=["Video edit in Claude"], change="shorter"), g)); until(lambda: not a.writing); check("the chat that it comes from is made private while the first try is written: there is no second one, and nothing goes out", len(h.mind.got) == 2 and not a.hub["claude"].sent and len(h.cards) == 1, (len(h.mind.got), a.hub["claude"].sent, h.cards)); a.close()
        for when in ("while it is written, and Codex closes", "while he says yes", "while it waits for Claude"):
            a, h, g = made("write codex a proper prompt to fix the test", "Check the private totals.", "Check the totals in the file.", plain=True, yes=False); x, c, a.LOOKS = a.hub["codex"], a.hub["claude"], .05; a.serve(dict(step), g); done(a, h); row = x.rows[0]; h.said, h.yes, wait = "make it shorter for the Video edit chat in Claude", True, when.startswith("while it waits")
            def hide(): x.rows[0] = (row[0], "Diary", *row[2:]); x.down = down if "closes" in when else None; return True
            if "closes" in when: h.mind.while_ = hide
            elif wait: h.yes = lambda: setattr(c, "down", agents.NotOpen("claude: Claude is not open")) or True
            else: h.yes = hide
            says(lambda: a.serve(dict(act="send", proper=True, to=["Video edit in Claude"], change="shorter"), g)); until(lambda: not a.writing); had = len(a.kept)
            if wait: hide(); x.down = down; c.down = None; time.sleep(.3); still = len(a.kept); x.down = None; until(lambda: a.keeper is None); check("nobody can tell now whether the chat that it comes from is private: it waits", had == still == 1, (had, still)); check("and then it does not go out, and he hears why", not a.kept and "private now" in str(h.spoken + h.pushed), (a.kept, h.spoken))
            check(f"the chat that it comes from is made private {when}: nothing goes out, and the brain does not get it", not c.sent and "totals" not in str(h.known) + a.around(), (c.sent, h.known)); a.close()
    finally: privacy.names.hides = hides
    for how in ("closed again when he says yes", "closed again when he says it", "said once more while it goes out"):
        a, h, g = made("write codex a proper prompt to fix the test", plain=True); x, a.LOOKS, first, go = a.hub["codex"], .05, threading.Event(), threading.Event(); send = x.send
        if how.endswith("says it"): h.yes = lambda: setattr(x, "down", down) or True          # the one that waits has its chat, and the next one only the name of the app
        else: x.down = down
        says(lambda: a.serve(dict(step), g)); until(lambda: not a.writing); h.yes = True; had = len(a.kept)
        def sends(*z, **y): r = send(*z, **y); first.set(); go.wait(3); return r
        x.send = sends; x.down = None; first.wait(3)
        if how.endswith("says yes"): h.yes = lambda: setattr(x, "down", down) or True
        elif how.endswith("says it"): x.down = down
        else: h.mind.while_ = lambda: (go.set(), until(lambda: a.out), time.sleep(.05))
        says(lambda: a.serve(dict(step), g)); until(lambda: not a.writing); go.set(); until(lambda: a.out); x.down, x.send, h.yes = None, send, True; until(lambda: a.keeper is None); check(f"what waited goes out, and he has said it once more ({how}): it is there once", had == 1 and len(x.sent) == 1 and not a.kept, (had, x.sent, a.kept)); a.close()
    hides = privacy.names.hides
    try:
        privacy.names.hides = lambda app, title="": "it" if title == "Diary" else ""
        for when in ("before the model gets it again", "before the second card", "while he says yes to a new chat", "when Codex gets it and Claude later", "when the card for Claude is about to come"):
            a, h, g = made("write codex a proper prompt to fix the test", "Check the cobalt totals.", "Check the cobalt totals again.", plain=True, yes=False); x, c, y = (a.hub[n] for n in ("codex", "claude", "agy")); a.LOOKS, row = .05, x.rows[0]
            x.talk["x1"] = [dict(role="user", text="The cobalt totals are wrong.")], time.time(); says(lambda: a.serve(dict(step), g)); until(lambda: not a.writing); cards, asked, later, read, to = len(h.cards), len(h.mind.got), pc.later, c.read, ["Video edit in Claude"]
            def hide(): x.rows[0] = (row[0], "Diary", *row[2:]); return True
            if "model" in when: c.read = lambda *z, **y: hide() and read(*z, **y)
            if "second" in when: to, h.yes = [*to, "Portfolio in Antigravity"], hide
            elif "new" in when: h.yes = hide
            else: h.yes = True
            if "later" in when or "about to" in when: c.down = agents.NotOpen("claude: Claude is not open")
            if "Codex gets" in when: to = ["Codex", *to]
            h.said = "make it shorter for a new chat in Antigravity" if "new" in when else f"make it shorter for {' and '.join(to)}"
            says(lambda: a.serve(dict(act="new", proper=True, app="Antigravity", change="shorter") if "new" in when else dict(act="send", proper=True, to=to, change="shorter"), g)); until(lambda: not a.writing)
            if c.down:
                check(f"the chat that it comes from, {when}: Claude's waits and knows where it comes from", len(a.kept) == 1 and [o["id"] for o in a.kept[0]["of"]] == ["x1"], a.kept); shown = len(h.cards)
                if "about to" in when: pc.later = lambda *_: hide()
                else: hide()
                c.down = None; until(lambda: a.keeper is None); pc.later = later; check(f"it is made private {when}: no card and nothing sent", len(h.cards) == shown and not c.sent and "private now" in h.spoken[-1], (h.cards[shown:], c.sent, h.spoken))
            else: check(f"it is made private {when}: it stops right there", len(h.cards) - cards == ("model" not in when) and len(h.mind.got) - asked == ("model" not in when) and not c.sent and not y.sent and not y.talk, (h.cards[cards:], len(h.mind.got) - asked, c.sent, y.sent, y.talk))
            a.close()
    finally: privacy.names.hides = hides
    for waited in (True, False):
        a, h, g = made("write the Fix flaky test chat in Codex a proper prompt to fix the test", plain=True); x, a.LOOKS = a.hub["codex"], 30; named = dict(step, to=["Fix flaky test in Codex"])
        if waited: x.down = down; says(lambda: a.serve(dict(named), g)); until(lambda: not a.writing); x.down = None
        first, go = threading.Event(), threading.Event(); x.keeper = lambda: None; slowly(x, first, go); a.serve(dict(named), g); first.wait(3); h.said = "write codex a proper prompt to fix the test"; a.serve(dict(step), g); until(lambda: len(h.cards) == 2 + waited); time.sleep(.1); go.set(); until(lambda: not a.writing)
        check(f"the same message to the same chat by another name, while the first is on its way{' and one had waited' * waited}: it is there once", len(x.sent) == 1 and not a.kept, (x.sent, a.kept)); had = len(h.pushed); a.letgo(); check("and stop says nothing about one that is there", not any("does not go out" in str(p) for p in h.pushed[had:]), h.pushed[had:]); a.close()
    a, h, g = made("write codex a proper prompt to fix the test", plain=True); x, a.LOOKS, first, go = a.hub["codex"], .05, threading.Event(), threading.Event(); send = x.send; x.down = down; says(lambda: a.serve(dict(step), g)); until(lambda: not a.writing)
    x.send = lambda *z, **y: (send(*z, **y), first.set(), go.wait(3))[0]; x.down = None; first.wait(3); x.down = down; h.mind.while_ = lambda: (go.set(), until(lambda: a.keeper is None)); had = len(h.spoken); says(lambda: a.serve(dict(step), g)); until(lambda: not a.writing)
    check("Codex closes again, and what waited is there while the same is written once more: he hears that it is there", not any("I keep the message" in s for s in h.spoken[had:]) and not a.kept, h.spoken[had:]); x.down, h.mind.while_ = None, None; h.said = "send it after all"
    got = says(lambda: a.serve(dict(act="send", proper=True), g)); until(lambda: not a.writing); check("and it is not sent once more", "out already" in str(got) and len(x.sent) == 1, (got, x.sent)); a.close()
    a, h, g = made("write the Fix flaky test and Menu colours chats in Codex a proper prompt to fix the test", plain=True); x, a.LOOKS = a.hub["codex"], .05; x.rows.append(("x2", "Menu colours", *x.rows[0][2:])); x.down = down
    says(lambda: a.serve(dict(step, to=["Fix flaky test in Codex", "Menu colours in Codex"]), g)); until(lambda: not a.writing); x.down = None; until(lambda: a.keeper is None); check("two chats of an app that was closed: each gets it when it opens", sorted(s[0] for s in x.sent) == ["x1", "x2"], x.sent); a.close()
    a, h, g, x = waits(); first, go, send = threading.Event(), threading.Event(), x.send; x.send = lambda *z, **y: (first.set(), go.wait(3), send(*z, **y))[-1]; x.down = None; first.wait(3); h.said = "ask Codex and the Video edit chat in Claude and compare"; again = threading.Thread(target=lambda: says(lambda: a.serve(dict(act="compare", to=["Codex", "Video edit in Claude"], text=fix), g)), daemon=True)
    again.start(); until(lambda: a.hub["claude"].sent); go.set(); again.join(5); check("asked to compare while one of them gets that very question: it does not wait for ever", until(lambda: "had that question already" in str(h.pushed + h.spoken), 12) and not a.open and len(x.sent) == 1, (a.open, h.spoken)); a.close()


def turns():
    """It waits behind another question, behind another message or for its app, and something changes in the meantime."""
    down, step, hides = agents.NotOpen("codex: Codex is not open"), dict(act="send", proper=True, to=["Codex"], text="fix the test"), privacy.names.hides
    def behind(h, first):
        """Another question is on the screen, and that is when it happens."""
        ask = h.approve; h.approve = lambda *z, **y: first() or ask(*z, **y)
    def slowly(x, fails=None):
        first, go, send = threading.Event(), threading.Event(), x.send
        def sends(*z, **y):
            if first.is_set(): return send(*z, **y)
            first.set(); go.wait(3)
            if fails: raise fails
            return send(*z, **y)
        x.send = sends; return first, go
    try:
        privacy.names.hides = lambda app, title="": "it" if "Diary" in title else ""
        for how in ("goes back to the chat that it comes from", "his own words", "it was closed before", "and to another one first"):
            a, h, g = made("write codex a proper prompt to fix the test", "Check the cobalt totals.", plain=True); x, a.LOOKS, row = a.hub["codex"], .05, a.hub["codex"].rows[0]; x.talk["x1"] = [dict(role="user", text="The cobalt totals are wrong.")], time.time()
            def hide(): x.rows[0] = (row[0], "Diary", *row[2:])
            if "own" in how: h.said = "tell the agent that the totals are wrong"; behind(h, hide); says(lambda: a.serve(dict(act="send", to=["Codex"], text="Check the cobalt totals."), g))
            elif "closed" in how: h.yes = lambda: setattr(x, "down", down) or True; says(lambda: a.serve(dict(step), g)); until(lambda: a.kept); a.kept[0]["at"] -= 700; h.cards.clear(); behind(h, hide); x.down = None; until(lambda: a.keeper is None)
            elif "another" in how: h.yes = lambda: hide() or True; h.said = "write claude and codex a proper prompt to fix the test"; says(lambda: a.serve(dict(step, to=["Video edit in Claude", "Codex"]), g))
            else: behind(h, hide); says(lambda: a.serve(dict(step), g))
            until(lambda: not a.writing); check(f"the chat gets a private name while the card waits its turn ({how}): no card for it, and nothing goes there", not any("Codex" in c[0] for c in h.cards) and not x.sent and not a.hub["claude"].sent, (h.cards, x.sent, h.spoken)); a.close()
        for own in (False, True):
            a, h, g = made("write codex a proper prompt to fix the test", "Check the cobalt totals.", plain=True); x = a.hub["codex"]; row = x.rows[0]; first, go = slowly(x, agents.ConnectError("codex: it did not take it")); claim, second = a.claim, threading.Event()
            a.claim = lambda *z: (first.is_set() and second.set(), claim(*z))[1]
            if own: h.said = "tell codex to check the cobalt totals"; send = lambda: threading.Thread(target=lambda: says(lambda: a.serve(dict(act="send", to=["Codex"], text="Check the cobalt totals."), g)), daemon=True).start()
            else: send = lambda: a.serve(dict(step, to=["Codex" if first.is_set() else "Fix flaky test in Codex"]), g)
            send(); first.wait(3); send(); second.wait(3); time.sleep(.1); x.rows[0] = (row[0], "Diary", *row[2:]); go.set(); until(lambda: not a.writing and not a.going); time.sleep(.1)
            check(f"the first one fails, and the chat is private when the second one gets its turn{' (his own words)' * own}: nothing goes there", second.is_set() and not x.sent, x.sent); a.close()
    finally: privacy.names.hides = hides
    a, h, g = made("write codex a proper prompt to fix the test", "Fix the flaky test.", plain=True); x = a.hub["codex"]; first, go = slowly(x); a.was = dict(open=[], kept=[dict(app="codex", name="Fix flaky test in Codex", id="x1", title="Fix flaky test", place="", text="Fix the flaky test.", answer=False, at=time.time() - 60)])
    a.LOOKS = .05; says(lambda: a.serve(dict(step), g)); first.wait(3); back = threading.Thread(target=a.resume, daemon=True); back.start(); back.join(2); stuck = back.is_alive(); go.set(); check("it is taken up from the last run while the same goes out: neither waits for the other", not stuck and until(lambda: a.keeper is None and not a.writing) and not a.going, (stuck, a.going))
    check("and it is there once", len(x.sent) == 1 and not a.kept and len(h.cards) == 1, (x.sent, a.kept, h.cards)); a.close()
    a, h, g = made("write the fix flaky test chat in Codex a proper prompt to fix the test", "Fix the flaky test.", plain=True); x, c, a.LOOKS = a.hub["codex"], a.hub["claude"], .05; first, go = slowly(x); said, asked = threading.Event(), threading.Event(); says(lambda: a.serve(dict(step, to=["Fix flaky test in Codex"]), g)); first.wait(3)
    h.said, h.yes = "write claude a proper prompt to fix the test", lambda: (asked.set(), said.wait(3), False)[-1]; a.serve(dict(step, to=["Video edit in Claude"]), g); asked.wait(3); go.set(); until(lambda: a.out); said.set(); until(lambda: not a.writing)
    check("Codex gets the same words while he says no to Claude: Claude's did not go out, and he hears that", len(x.sent) == 1 and not c.sent and "Say what should be different" in h.spoken[-1] and "Video edit in Claude" in a.about_draft(), (h.spoken, a.about_draft()))
    h.said, h.yes = "send it after all", True; says(lambda: a.serve(dict(act="send", proper=True), g)); until(lambda: not a.writing); check("and it goes there after all", len(c.sent) == len(x.sent) == 1, (c.sent, x.sent)); a.close()
    a, h, g = made("write codex a proper prompt to fix the test", "Fix the flaky test.", "Fix the flaky test, please.", plain=True); x, a.LOOKS, x.down = a.hub["codex"], .05, down; says(lambda: a.serve(dict(step), g)); until(lambda: a.kept and not a.writing); out = a.is_out(a.draft); a.kept[0]["at"] -= 700; h.yes = False; x.down = None; until(lambda: a.keeper is None)
    h.said, h.yes = "make it more polite", True; got = says(lambda: a.serve(dict(act="send", proper=True, change="more polite"), g)); until(lambda: not a.writing); check("it waited, and he said no when Codex opened: then he can have it changed", out and [s[1] for s in x.sent] == ["Fix the flaky test, please."], (out, got, x.sent)); a.close()
    named = "Fix flaky test in Codex"; a, h, g = made("write the fix flaky test chat in Codex a proper prompt to fix the test", "Fix the flaky test.", plain=True); x, a.LOOKS, x.down = a.hub["codex"], .05, down; says(lambda: a.serve(dict(step, to=[named]), g)); until(lambda: a.kept and not a.writing); first, go = slowly(x); x.down = None; first.wait(3); a.off.set()
    kept = threading.Thread(target=lambda: a.keep("codex", named, None, "Fix the flaky test.", False), daemon=True); kept.start(); time.sleep(.1); go.set(); kept.join(3); a.letgo(); check("the chat gets it by its name while he says it once more by that name: nothing is left that waits, and stop says nothing about it", len(x.sent) == 1 and not a.kept and "does not go out" not in str(h.pushed), (x.sent, a.kept, h.pushed)); a.close()
    a, h, g = made("write the fix flaky test and fix flaky tests chats in Codex a proper prompt to fix the test", "Fix the flaky test.", plain=True); x, a.LOOKS, x.down = a.hub["codex"], .05, down; x.rows.append(("x2", "Fix flaky tests", *x.rows[0][2:]))
    says(lambda: a.serve(dict(step, to=[named, "Fix flaky tests in Codex"]), g)); until(lambda: not a.writing); x.down = None; until(lambda: a.keeper is None); check("two chats that are nearly called the same: each gets it", sorted(s[0] for s in x.sent) == ["x1", "x2"], (x.sent, h.spoken)); a.close()


def known():
    """Which chat a message is for is settled by the chat and never by what it sounds like. If nobody can tell whether that is private by now, it does not go there."""
    down, step, hides, words_ = agents.NotOpen("codex: Codex is not open"), dict(act="send", proper=True, to=["Codex"], text="fix the test"), privacy.names.hides, "Check the cobalt totals."
    def queued(name="Codex", said="write codex a proper prompt to fix the test"):
        a, h, g = made(said, words_, plain=True); x, a.LOOKS = a.hub["codex"], .05; x.down = down; says(lambda: a.serve(dict(step, to=[name]), g)); until(lambda: a.kept and not a.writing); return a, h, g, x, x.rows[0]
    try:
        privacy.names.hides = lambda app, title="": "it" if "Diary" in title else ""
        for how in ("does not answer", "leaves it out"):
            for own in (False, True):
                a, h, g = made("write codex a proper prompt to fix the test", words_, plain=True); x = a.hub["codex"]; row, ask = x.rows[0], h.approve
                def late(*z, **y):
                    x.rows[0] = (row[0], "Diary", *row[2:])
                    if "answer" in how: x.down = agents.ConnectError("codex: no answer")
                    else: x.list = lambda *_, **__: []
                    return ask(*z, **y)
                h.approve = late
                if own: h.said = "tell the agent that the totals are wrong"
                says(lambda: a.serve(dict(act="send", to=["Codex"], text=words_) if own else dict(step), g)); until(lambda: not a.writing); check(f"the chat gets a private name before the card is up, and Codex {how}{' (his own words)' * own}: no card, and nothing goes there", not h.cards and not x.sent, (h.cards, x.sent)); a.close()
        for how in ("fails", "does not answer"):            # nobody is ahead of it any more when he says yes
            a, h, g = made("write codex a proper prompt to fix the test", words_, plain=True); x = a.hub["codex"]; row, send, first, go = x.rows[0], x.send, threading.Event(), threading.Event()
            def fails(*_, **__): first.set(); go.wait(3); x.send = send; raise agents.ConnectError("codex: it did not take it")
            x.send = fails; a.serve(dict(step), g); first.wait(3); h.said = "tell the agent that the totals are wrong"
            def yes(): x.rows[0] = (row[0], "Diary", *row[2:]); go.set(); until(lambda: not a.going); x.down = agents.ConnectError("codex: no answer") if "answer" in how else None; return True
            h.yes = yes; says(lambda: a.serve(dict(act="send", to=["Codex"], text=words_), g)); until(lambda: not a.writing); check(f"the first one fails while he looks at the second, and the chat is private by then{' and Codex does not answer' * ('answer' in how)}: nothing goes there", len(h.cards) == 2 and not x.sent, (h.cards, x.sent)); a.close()
        a, h, g, x, row = queued(); a.kept[0]["at"] -= 700; h.yes = lambda: x.rows.__setitem__(0, (row[0], "Diary", *row[2:])) or True; x.down = None; until(lambda: a.keeper is None); seen, h.said, h.yes = a.around(), "send it after all to the Video edit chat in Claude", True
        says(lambda: a.serve(dict(act="send", proper=True, to=["Video edit in Claude"]), g)); until(lambda: not a.writing); check("Codex opens, and the chat is private when he says yes: neither the brain nor another agent gets the message", not x.sent and "cobalt" not in seen + str(h.known) and not a.hub["claude"].sent, (seen[-300:], h.known, a.hub["claude"].sent)); a.close()
        a, h, g, x, row = queued(); a.kept[0]["at"] -= 700; ask = h.approve
        def out(*z, **y):
            x.rows[0], x.down = (row[0], "Diary", *row[2:]), agents.ConnectError("codex: no answer")
            try: return ask(*z, **y)
            finally: x.down = None
        h.approve = out; n = len(h.cards); x.down = None; check("it gets a private name while Codex does not answer: no card, and he hears that it does not go out", until(lambda: a.keeper is None) and len(h.cards) == n and not x.sent and "private now" in h.spoken[-1], (h.cards[n:], x.sent, h.spoken)); a.close()
        for why in ("Codex cannot open database", "Codex is not open"):          # after his yes, and Codex would still take it
            a, h, g = made("write codex a proper prompt to fix the test", words_, plain=True); x = a.hub["codex"]; row, list_, a.LOOKS = x.rows[0], x.list, 30
            def unseen(*_, **__): raise (agents.NotOpen if "is not" in why else agents.ConnectError)(f"codex: {why}")
            def yes(): x.rows[0], x.list = (row[0], "Diary", *row[2:]), unseen; return True
            h.yes = yes; says(lambda: a.serve(dict(step), g)); until(lambda: not a.writing); check(f"it is private when he says yes, and Codex takes messages but does not list its chats ({why}): it does not go there", len(h.cards) == 1 and not x.sent, (h.cards, x.sent)); a.close()
        for late in ("no answer", "left out"):
            a, h, g, x, row = queued(); list_, first = x.list, threading.Event()
            def once(limit=20, *_, **__):
                if limit == 100_000 and not first.is_set():
                    first.set()
                    if late == "left out": return []
                    raise agents.ConnectError("codex: no answer")
                return list_(limit)
            x.list, x.down = once, None; first.wait(3); time.sleep(.02); x.rows[0] = (row[0], "Diary", *row[2:]); until(lambda: a.keeper is None)
            check(f"it opens, and is private before anybody could look twice ({late}): the brain does not get the message", first.is_set() and not x.sent and "cobalt" not in a.around() + str(h.known), (x.sent, h.known)); a.close()
        a, h, g, x, row = queued(); claim, first, go = a.claim, threading.Event(), threading.Event()
        def held(*z, **y): first.set(); go.wait(3); return claim(*z, **y)
        a.claim, x.down = held, None; first.wait(3); x.rows[0] = (row[0], "Diary", *row[2:]); go.set(); until(lambda: a.keeper is None); check("it is private by the time the others are through: it does not go there", first.is_set() and not x.sent and "private now" in h.spoken[-1], (x.sent, h.spoken)); a.close()
        for name, alias in (("Fix flaky test in Codex", "Codex"), ("Codex", "Fix flaky test in Codex")):
            a, h, g, x, row = queued(name); a.LOOKS = 30; a.off.set(); a.off = threading.Event(); x.down, h.said = None, f"tell {alias}: check the cobalt totals"; says(lambda: a.serve(dict(act="send", to=[alias], text=words_), g)); n = len(x.sent)
            x.rows[0] = (row[0], "Diary", *row[2:]); a.letgo(); seen, h.said = a.around(), "send it after all to the Video edit chat in Claude"; says(lambda: a.serve(dict(act="send", proper=True, to=["Video edit in Claude"]), g)); until(lambda: not a.writing)
            check(f"it waits for {name}, he sends it to {alias} himself, and then that is private: nobody else gets it", n == 1 and "cobalt" not in seen and not a.hub["claude"].sent and not a.kept, (n, seen[-200:], a.hub["claude"].sent, a.kept)); a.close()
    finally: privacy.names.hides = hides
    a, h, g = made("tell codex to check the cobalt totals", plain=True); x, a.LOOKS, a.file = a.hub["codex"], 30, t3.HOME.with_name("t3prompt-open.json"); a.was = dict(open=[], kept=[dict(app="codex", name="Fix flaky test in Codex", id=None, title="Fix flaky test in Codex", place="", text=words_, answer=False, at=time.time() - 60)])
    a.save(); had = "cobalt" in a.file.read_text("utf-8"); says(lambda: a.serve(dict(act="send", to=["Codex"], text=words_), g)); check("only its name is left from the last run, and he sends it himself before that is taken up: it is off the disk at once", had and len(x.sent) == 1 and not (a.file.exists() and "cobalt" in a.file.read_text("utf-8")), (had, x.sent)); a.close(); a.file.unlink(missing_ok=True)
    keeps = privacy.names.all
    try:
        for some in (["Diary"], []):           # the window of a Claude session has another one in it by the time he says yes
            privacy.names.all = lambda: some; a, h, g = made("write the Video edit chat in Claude a proper prompt to fix the test", words_, plain=True); x, a.LOOKS = a.hub["claude"], 30; list_, holds, went = x.list, {41: "c3"}, []
            def rows(*z, **y):
                got = list_(*z, **y)
                for r in got: r["_pid"] = next((p for p, i in holds.items() if i == r["id"]), 0); r["status"] = r["status"] if r["_pid"] else "closed"
                return got
            def takes(conv, *_, **__):
                if not conv["_pid"]: raise agents.NotOpen("claude: that session is closed")
                went.append(holds[conv["_pid"]]); return {}
            def yes(): holds[41] = "c4"; return True
            x.list, x.send, h.yes = rows, takes, yes; says(lambda: a.serve(dict(step, to=["Video edit in Claude"]), g)); until(lambda: not a.writing)
            check(f"another chat is open in that window by then ({'he keeps something private' if some else 'he keeps nothing private'}): that one does not get it, and it waits for its own", len(h.cards) == 1 and not went and [k["id"] for k in a.kept] == ["c3"], (h.cards, went, a.kept)); a.close()
    finally: privacy.names.all = keeps
    a, h, g = made("write the Project Mercury chat in Codex a proper prompt to fix the test", words_, plain=True); x, a.LOOKS, send = a.hub["codex"], .05, a.hub["codex"].send; x.rows[:] = [("x7", "Project Mercury", *x.rows[0][2:])]
    def shuts(*_, **__): x.down = down; raise down
    x.send = shuts; says(lambda: a.serve(dict(step, to=["Project Mercury in Codex"]), g)); until(lambda: a.kept and not a.writing); h.said = "write the latest Mercury chat in Codex a proper prompt to fix the test"; says(lambda: a.serve(dict(step, to=["latest Mercury in Codex"]), g)); until(lambda: not a.writing); had = len(a.kept)
    x.rows.append(("x8", "Mercury", x.rows[0][2], 1, "")); x.send, x.down = send, None; until(lambda: a.keeper is None); check("Project Mercury and Mercury wait for the same words: each gets them", had == 2 and sorted(s[0] for s in x.sent) == ["x7", "x8"], (had, x.sent, h.spoken)); a.close()
    a, h, g, x, _ = queued("flaky test in Codex", "write the flaky test chat in Codex a proper prompt to fix the test"); a.LOOKS, h.said, x.down = .4, "tell codex: check the cobalt totals", None; says(lambda: a.serve(dict(act="send", to=["Codex"], text=words_), g)); until(lambda: a.keeper is None); out, h.said = a.is_out(a.draft), "send it after all"
    got = says(lambda: a.serve(dict(act="send", proper=True), g)); until(lambda: not a.writing); check("it waits under one name, and he sends it himself under another: it is there once, and that is known", out and "out already" in str(got) and len(x.sent) == 1 and not a.kept, (out, got, x.sent)); a.close()
    a, h, g = made("tell codex to check the cobalt totals", plain=True); x, a.LOOKS, a.file = a.hub["codex"], 30, t3.HOME.with_name("t3prompt-open.json"); a.was = dict(open=[], kept=[dict(app="codex", name="Fix flaky test in Codex", id="x1", title="Fix flaky test", place="", text=words_, answer=False, at=time.time() - 60)])
    a.save(); had = "cobalt" in a.file.read_text("utf-8"); says(lambda: a.serve(dict(act="send", to=["Codex"], text=words_), g)); a.resume(); check("it is left from the last run, and he sends it himself before that is taken up: it does not wait any more, on the disk neither", had and len(x.sent) == 1 and not a.kept and not (a.file.exists() and "cobalt" in a.file.read_text("utf-8")), (had, x.sent, a.kept)); a.close(); a.file.unlink(missing_ok=True)
    a, h, g, x, _ = queued("Fix flaky test in Codex"); a.off.set(); a.file = t3.HOME.with_name("t3prompt-open.json"); a.off = threading.Event(); a.save(); had, x.down, h.said = "cobalt" in a.file.read_text("utf-8"), None, "tell the fix flaky test chat in Codex to check the cobalt totals"; says(lambda: a.serve(dict(act="send", to=["Fix flaky test in Codex"], text=words_), g))
    check("he sends it himself while it waits: it is not on the disk any more at that moment, or it would come up again after a restart", had and len(x.sent) == 1 and not a.kept and not a.file.exists(), (had, x.sent, a.kept)); a.close(); a.file.unlink(missing_ok=True)
    keeps, n = privacy.names.all, []
    try:
        for some in (["Diary"], []):
            privacy.names.all = lambda: some; a, h, g = made("tell codex to check the cobalt totals", plain=True); x = a.hub["codex"]; list_ = x.list; n.append(0)
            def asked(*z, **y): n[-1] += 1; return list_(*z, **y)
            x.list = asked; says(lambda: a.serve(dict(act="send", to=["Codex"], text=words_), g)); check(f"it goes out ({'he keeps something private' if some else 'he keeps nothing private'})", len(x.sent) == 1 and not h.cards, (x.sent, h.cards)); a.close()
        check("who keeps nothing private does not wait for one more look", n[0] > n[1], n)
    finally: privacy.names.all = keeps


def between():
    """In the moment between his yes and the sending: he stops it, the app does not answer, or the chat is another one by then."""
    down, step, hides, keeps, words_ = agents.NotOpen("codex: Codex is not open"), dict(act="send", proper=True, to=["Codex"], text="fix the test"), privacy.names.hides, privacy.names.all, "Check the cobalt totals."
    def queued(name="Codex"):
        a, h, g = made("write codex a proper prompt to fix the test", words_, plain=True); x, a.LOOKS = a.hub["codex"], .05; x.down = down; says(lambda: a.serve(dict(step, to=[name]), g)); until(lambda: a.kept and not a.writing); return a, h, g, x, x.rows[0]
    try:
        privacy.names.hides, privacy.names.all = lambda app, title="": "it" if "Diary" in title else "", lambda: ["Diary"]
        for how, stop in (("he says stop", lambda a: a.stop()), ("he deletes everything", lambda a: a.forget(0)), ("he presses Stop", lambda a: a.letgo())):
            for waits in ("", "it waited for Codex", "it waited an hour for Codex", "it was left from the last run"):
                if waits: a, h, g, x, _ = queued(); a.kept[0]["at"] -= 3600 * ("hour" in waits)
                else: a, h, g = made("write codex a proper prompt to fix the test", words_, plain=True); x = a.hub["codex"]
                if "last run" in waits: left = json.loads(json.dumps(a.kept, default=str)); a.close(); a, h, g = made("", plain=True); x, a.LOOKS = a.hub["codex"], .05; x.down = down; a.was = dict(open=[], kept=left); a.resume()
                claim, list_, on = a.claim, x.list, []
                def claims(*z, **y): got = claim(*z, **y); on.append(1); return got
                def slow(*z, **y):
                    got = list_(*z, **y)
                    if on == [1]: on.append(2); stop(a)
                    return got
                a.claim, x.list = claims, slow
                if waits: x.down = None; until(lambda: a.keeper is None)
                else: says(lambda: a.serve(dict(step), g)); until(lambda: not a.writing)
                check(f"{how} while it is looked up once more, right before it goes out{waits and f' ({waits})'}: it does not go out", on == [1, 2] and not x.sent and not a.kept, (on, x.sent, a.kept, h.spoken)); a.close()
        for opens in (False, True):             # Codex was closed when he asked, and opened while it was being written
            a, h, g = made("write the flaky test chat in codex a proper prompt to fix the test", words_, plain=True); x, h.yes = a.hub["codex"], False
            if opens: x.down = down; h.mind.while_ = lambda: setattr(x, "down", None)
            says(lambda: a.serve(dict(step, to=["Fix flaky test in Codex"]), g)); until(lambda: not a.writing); row = x.rows[0]; first = [t["id"] for t in a.draft["job"].to]; x.rows[:] = [(row[0], "Old project", *row[2:]), ("x2", row[1], *row[2:])]
            h.yes, h.said = True, "send it after all"; says(lambda: a.serve(dict(act="send", proper=True), g)); until(lambda: not a.writing)
            check(f"he says no, another chat gets that name, and he wants it sent after all{', and Codex was closed at first' if opens else ''}: it is for the one that he saw", first == ["x1"] and len(h.cards) == 2 and "Old project" in str(h.cards[1]) and [s[0] for s in x.sent] == ["x1"], (first, h.cards, x.sent)); a.close()
        for opens in (False, True):             # one of the two is closed, and opens while it is being written or after his no
            a, h, g = made("write the flaky test chat in codex and the video edit chat in claude a proper prompt to fix the test", words_, plain=True); x, c, h.yes = a.hub["codex"], a.hub["claude"], False; c.down = agents.NotOpen("claude: Claude is not open")
            if opens: h.mind.while_ = lambda: setattr(c, "down", None)
            says(lambda: a.serve(dict(step, to=["Fix flaky test in Codex", "Video edit in Claude"]), g)); until(lambda: not a.writing); row, c.down = x.rows[0], None; x.rows[:] = [(row[0], "Old project", *row[2:]), ("x2", row[1], *row[2:])]
            h.yes, h.said = True, "send it after all"; says(lambda: a.serve(dict(act="send", proper=True), g)); until(lambda: not a.writing)
            check(f"the same with two of them, and Claude was closed {'at first' if opens else 'until his no'}", [s[0] for s in x.sent] == ["x1"] and [s[0] for s in c.sent] == ["c3"], (h.cards, x.sent, c.sent)); a.close()
        for some in (["Diary"], []):           # the window of a Claude session has another one in it, and Claude Code does not say so
            privacy.names.all = lambda: some; a, h, g = made("write the Video edit chat in Claude a proper prompt to fix the test", words_, plain=True); x, a.LOOKS = a.hub["claude"], 30; list_, went, blind = x.list, [], []
            def rows(*z, **y):
                if blind: raise agents.ConnectError("claude: no answer")
                got = list_(*z, **y)
                for r in got: r["_pid"] = 41
                return got
            def yes(): blind.append(1); return True
            x.list, x.send, h.yes = rows, lambda conv, *_, **__: went.append(conv["_pid"]) or {}, yes; says(lambda: a.serve(dict(step, to=["Video edit in Claude"]), g)); until(lambda: not a.writing)
            check(f"nobody can tell which chat is in that window by now ({'he keeps something private' if some else 'he keeps nothing private'}): it does not go out", len(h.cards) == 1 and not went, (h.cards, went)); a.close()
        privacy.names.all = lambda: ["Diary"]
        a, h, g, x, row = queued(); a.file, list_ = t3.HOME.with_name("t3prompt-open.json"), x.list
        def few(limit=20, *_, **__):
            if limit == 100_000: raise agents.ConnectError("codex: no answer")
            return list_(limit)
        written, save = [], a.save; a.save = lambda: save() and written.append([k["id"] for k in a.kept])         # a busy disk takes its time
        x.list, x.down = few, None; until(lambda: ["x1"] in written); left = json.loads(a.file.read_text("utf-8"))["kept"] if a.file.exists() else []; a.close()
        check("Codex opens, and nobody can tell yet whether it may go there: which chat it is for is on the disk already", [k["id"] for k in left] == ["x1"], left)
        b, h, g = made("", plain=True); x, b.LOOKS = b.hub["codex"], .05; x.rows[:] = [(row[0], "Diary", *row[2:]), ("x2", "Codex", *row[2:])]; b.was = dict(open=[], kept=left); b.file = a.file; b.look(); b.resume(); until(lambda: not b.kept)
        check("... and after a restart it does not go to the one that has this name by then", left and not x.sent and "cobalt" not in b.around() + str(h.known), (x.sent, b.kept, h.known)); b.close(); a.file.unlink(missing_ok=True)
        a, h, g, x, row = queued(); a.kept[0]["at"] -= 700; h.live, n = False, len(h.cards); x.down = None; until(lambda: a.kept and a.kept[0]["id"]); time.sleep(.15); x.rows[:] = [(row[0], "Diary", *row[2:]), ("x2", "Codex", *row[2:])]; h.live = True; until(lambda: a.keeper is None)
        check("it opens while he is away, and is private when he is back: another one of that name does not get it, and he is not asked", len(h.cards) == n and not x.sent and "cobalt" not in a.around() + str(h.known), (h.cards[n:], x.sent, h.known)); a.close()
        a, h, g = made("tell codex to check the cobalt totals", plain=True); x, a.LOOKS, stands = a.hub["codex"], 30, a.stands_for; a.was = dict(open=[], kept=[dict(app="codex", name="Fix flaky test in Codex", id=None, title="Fix flaky test in Codex", place="", text=words_, answer=False, at=time.time() - 60)])
        def slowly(k): a.resume(); return stands(k)
        a.stands_for = slowly; says(lambda: a.serve(dict(act="send", to=["Codex"], text=words_), g)); check("what the last run left is taken up just while he sends it himself: it is there once, and does not wait any more", len(x.sent) == 1 and not a.kept, (x.sent, a.kept)); a.close()
    finally: privacy.names.hides, privacy.names.all = hides, keeps


def real(use):
    """The real model. A person reads what it writes."""
    import host, parts
    parts.NOW = parts.read("none"); parts.NOW["brain"]["use"] = use; mind = host.Mind("brain"); mind.warm()
    W.talk["a1"] = [("user_message", "The login page takes four seconds to show the form. Find out why."), ("assistant_message", "The form waits for `loadSettings()` in src/login.js, which calls the server three times one after the other. `session.js` needs the result of the first one. I have not changed anything.")]
    for act, said, text in (("ask", "write the login thread a proper prompt to make those calls run at the same time but don't break the session thing", "make those calls run at the same time but don't break the session thing"), ("ask", "give the login thread a detailed prompt, is it worth caching the settings", "is it worth caching the settings"),
                            ("new", "start a new thread in lamp shop with a proper prompt to clean up the prices", "clean up the prices")):
        a, h, g = made(said); h.mind = SimpleNamespace(ask=mind.ask); t = time.time(); got = a.worded(text, "", None, [a.find("the login thread")] if act == "ask" else None, a.project("lamp-shop", False, g, text)[0] if act == "new" else None, said); print(f"--- {said}\n{got[0]}\n    ({time.time() - t:.1f} s, made up: {got[1] or 'nothing'})\n", flush=True)


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 0), t3.Server); threading.Thread(target=server.serve_forever, daemon=True).start()
    for p in W.projects: p["workspaceRoot"] = str(t3.HOME / "code" / Path(p["workspaceRoot"]).name)
    t3.home(server.server_address[1])
    if sys.argv[1:]: real(sys.argv[1]); sys.stdout.flush(); os._exit(0)
    words(); goes(); changes(); fresh(); wrong(); closed(); turns(); known(); between()
    print("prompt: " + (f"{len(BAD)} bad: {BAD}" if BAD else "all good") + f", after {time.time() - START:.0f} s"); sys.stdout.flush(); os._exit(bool(BAD))
