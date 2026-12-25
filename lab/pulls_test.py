"""The pull requests of his threads in T3 Code: how he asks, what he hears, waiting for one, and "the thread for PR 133". Everything is made up, with the pretend T3 Code of t3_test.py. No model, no window, nothing goes to the internet."""
from here import LAB, ROOT
import json, os, sys, threading, time
from http.server import ThreadingHTTPServer
from types import SimpleNamespace
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path[:0] = [ROOT, LAB]
import agents, privacy, pulls, reflex, t3_test as t3                            # noqa: E402
from t3_test import BAD, T, W, check, iso, made, quick, says                       # noqa: E402

START, t3.HOME = time.time(), t3.HOME.with_name("t3pulls")        # of its own: t3_test.py may run at the same time
said = lambda text: reflex.plain(reflex.gist(text))
ASKED = {
    "how all": "How are my PRs doing?|How are my PR's going?|Any news on my pull requests?|Can you check in on my PRs?|Give me a status update on my PRs.|Status of my PRs.|What's the state of my open pull requests?|What about my PRs?",
    "how 133": "How's PR133 doing?|How's PR #133 doing?|How is pull request one thirty three going?|How is P.R. 133?|Any updates on PR 133?|What about PR 133?|What's the status of pull request number 133 please?|Check on PR 133.",
    "how it": "How's the PR doing?|What's the status of that PR?|How is my pull request going?|Any news on the PR?",
    "how this": "How is this thread's PR doing?|How is the PR for this thread going?|What's the status of the PR of the current thread?",
    "how the login thread": "What's the status of the PR for the login thread, please?|How is the login thread's PR doing?",
    "merged 133": "Is 133 merged yet?|Has 133 been merged?|Did they merge 133?|Did they merge PR 133 yet?|Is pull request one thirty three merged yet?|Has PR 133 landed?|Did PR 133 get merged?",
    "merged the login thread": "Is the login thread's PR merged?", "merged all": "Were any of my PRs merged today?|Are my PRs merged yet?",
    "checks 133": "Hey, are the checks green on PR 133?|How are the checks on PR 133 doing?|Did the checks pass on PR 133?|Is PR 133 green?", "checks all": "Are my PRs green?", "red 133": "Is PR 133 failing?|Did the checks fail on PR 133?",
    "checks this": "Did the checks pass?|Are the checks green?", "over this": "Are the checks done?|Have the checks finished?", "red this": "Are the checks failing?|Did the checks fail?", "over 133": "Are the checks done on PR 133?|Did the checks on PR 133 finish?", "clash it": "Does the PR have conflicts?|Are there conflicts on the PR?", "clash 12": "Are there any merge conflicts on PR 12?", "clash all": "Do any of my pull requests have conflicts?",
    "review it": "Has anyone reviewed the PR?|Is the PR reviewed yet?", "approved it": "Is the PR approved?|Has the PR been approved yet?|Did anyone approve the PR?", "ready 133": "Can we merge PR 133?|Is PR 133 ready to merge?", "ready it": "Is that PR ready to merge?|Can the PR be merged now?",
    "thread 133": "Which thread is PR 133 from?|Which chat does PR 133 belong to?|Which thread made PR 133?", "open 133": "Open PR 133.|Show me pull request 133 on GitHub.", "open it": "Show me the PR.|Open the PR in the browser.",
    "wait 133 merged": "Tell me when P.R. 133 is merged.|Let me know when they merge PR 133.|Let me know once PR 133 has been merged.|Tell me when 133 is merged.", "wait all merged": "Tell me when my PRs are merged.",
    "wait 133 checks": "Tell me when the checks on PR 133 are green.|Let me know when the checks are done on PR 133.|Tell me when PR 133 is green.", "wait this checks": "Let me know when the checks are done.", "wait it review": "Tell me when someone approves the PR.",
    "wait 133 red": "Ping me if the checks fail on PR 133.",
    "which all red": "Which of my PRs are failing?|Which PRs are broken?", "which all ready": "Which PRs are ready to merge?", "which all open": "How many PRs do I have open?|What PRs are open?|Do I have any open PRs?|Which pull requests do I have?", "which all clash": "Which PRs have conflicts?",
    "which all approved": "Which of my PRs are approved?", "which all merged": "Which PRs got merged?", "which all draft": "Which of my PRs are drafts?", "which all running": "Which PRs are still running?"}
NOT = ("Merge PR 133.|Can you merge PR 133?|Read the comments on PR 133.|Any new comments on the PR?|Review PR 133.|Approve PR 133.|Close PR 133.|Create a pull request from this branch.|Make a PR.|Are there any pull requests waiting for me?|Why did the checks fail on PR 133?|"
       "What did they say on the PR?|Tell the login thread to fix the PR.|Tell me when 133 arrives.|Is 133 a prime number?|How are my parents doing?|Is the pressure ok?|How are my orders doing?|What's new in PR 133?|Tell me when the video is done.|Click pull requests.|"
       "Go to pull requests.|How do I open a pull request?|Did the tests pass?|Is it merged?|Search for PR agencies.|Write a comment on PR 133.|Are you ready?|Is the project ready?|How is the press release going?|Check the PR.|Rerun the checks on PR 133.|Did 133 people come?|Is my PR agency open?|"
       "Did Alice approve PR 133?|Did Alice merge PR 133?|Open PR 1 and 2.|Is PR one hundred hundred merged?|Tell me when PR 133 is merged and then merge 134.|How are my PRs doing and what's the weather?|If PR 133 is merged close the tab.|Don't open the PR.|Tell Codex when PR 133 is merged.|Ask Claude how my PRs are doing.")


def sentences():
    for want, texts in ASKED.items():
        for text in texts.split("|"):
            got = pulls.asked(said(text)) or {}
            check(f'"{text}"', " ".join(str(got[k]) for k in ("ask", "of", "until", "which") if k in got) == want, (said(text), got))
    for text in NOT.split("|"):
        check(f'"{text}" is not for here', pulls.asked(said(text)) is None, pulls.asked(said(text)))
    for text, n in (("133", 133), ("one thirty three", 133), ("one three three", 133), ("one hundred and thirty three", 133), ("a hundred and five", None), ("thirteen forty two", 1342), ("1,342", 1342), ("forty two", 42), ("seven", 7), ("", None), ("fifty banana", None), ("one hundred hundred", None), ("hundred hundred", None), ("1 and 2", None), ("and 2", None), ("one hundred and and two", None), ("1, 2", None), ("1,2", None), ("1,342", 1342), ("two hundred", 200)):
        check(f"{text!r} is {n}", pulls.number(text) == n, pulls.number(text))
    for text, n in (("the thread for PR 133", 133), ("the PR 133 thread", 133), ("that PR thread", "it"), ("the thread for that PR", "it"), ("the thread that made pull request one thirty three", 133), ("the login thread", None), ("the thread about PR", None), ("the PR133 thread", 133), ("the thread for PR#133", 133), ("the price thread", None)):
        check(f'"{text}" is {n}', pulls.thread_of(said(text)) == n, pulls.thread_of(said(text)))
    long = "is the " + "thread for the pr of the my chat " * 40; t = time.perf_counter(); pulls.asked(long[:160]), pulls.thread_of(long); check("a long ramble costs no time", time.perf_counter() - t < .1, time.perf_counter() - t)


def pull(n, title="Fix the login", state="open", repo="someone/lamp-shop", seen=60, watch=None, source="created", **more):
    shot = dict(dict(state=state, title=title, headBranch="b", baseBranch="main", isDraft=False, updatedAt=iso(500), syncedAt=iso(seen), checksState="passing", reviewDecision=None, mergeability="mergeable"), **more)
    return dict(dict(host="github.com", repository=repo, number=n, url=f"https://github.com/{repo}/pull/{n}", source=source, linkedAt=iso(900), snapshot=shot, stack=None), **(dict(watch=watch) if watch else {}))


def have(**by):
    """Which thread has which."""
    for t in W.threads:
        t["pullRequests"] = by.get(t["id"].removeprefix("mcp:"), [])


def words():
    """How one stands, for every way it can."""
    at = dict(host="github.com", repo="someone/lamp-shop", n=7, title="Fix the login", url="", state="open", draft=False, checks="passing", failed=[], review="", clash=False, free=True, behind=False, merged=0, closed=0, at=time.time(), of=[], **{"in": []})
    now = time.time()
    for want, more in (("is green, and nothing stands in its way", {}), ("is green", dict(free=False)), ("has a failed check, build", dict(checks="failing", failed=["build"])), ("has a failed check", dict(checks="failing", failed=["a", "b"])), ("has conflicts", dict(clash=True, free=False)),
                       ("has conflicts and a failed check, and a review asks for changes".replace(", and", " and"), dict(clash=True, checks="failing", review="changes-requested")), ("has a review that asks for changes", dict(review="changes-requested")), ("has checks that are still running", dict(checks="pending")),
                       ("has checks that are still running, and is approved", dict(checks="pending", review="approved")), ("is a draft with green checks", dict(draft=True)), ("is a draft", dict(draft=True, checks="")), ("is green, but behind its base branch", dict(behind=True)), ("is behind its base branch", dict(behind=True, checks="")),
                       ("is green and waits for a review", dict(review="review-required")), ("waits for a review", dict(review="review-required", checks="")), ("is green and approved, and nothing stands in its way", dict(review="approved")), ("is open", dict(checks="", free=False)), ("was merged 2 hours ago", dict(state="merged", merged=now - 7300)),
                       ("was merged", dict(state="merged")), ("was closed 1 day ago and not merged", dict(state="closed", closed=now - 90000))):
        check(f"it {want}", pulls.stands({**at, **more}, now) == want, pulls.stands({**at, **more}, now))
    name = lambda p: str(p["n"])
    for ask, want, more in (("merged", "Not yet. Pull request 7 is green, and nothing stands in its way.", {}), ("merged", "Yes. Pull request 7 was merged 2 hours ago.", dict(state="merged", merged=now - 7300)), ("merged", "No. Pull request 7 was closed and not merged.", dict(state="closed")), ("checks", "Yes. The checks are green on 7.", {}),
                            ("checks", "No. A check failed: build on 7.", dict(checks="failing", failed=["build"])), ("checks", "Not yet. The checks are still running on 7.", dict(checks="pending")), ("checks", "T3 Code knows of no checks there on 7.", dict(checks="")), ("red", "No. The checks are green on 7.", {}),
                            ("red", "Yes. A check failed on 7.", dict(checks="failing")), ("clash", "No. Pull request 7 has no conflicts.", {}), ("clash", "Yes. Pull request 7 has conflicts with its base branch.", dict(clash=True, free=False)), ("clash", "Pull request 7 may have some: that is not worked out yet.", dict(free=False)),
                            ("review", "Yes. Pull request 7 is approved.", dict(review="approved")), ("review", "Not yet. Pull request 7 waits for a review.", dict(review="review-required")), ("approved", "Yes. Pull request 7 is approved.", dict(review="approved")), ("review", "Yes. A review of 7 asks for changes.", dict(review="changes-requested")), ("approved", "No. A review of 7 asks for changes.", dict(review="changes-requested")),
                            ("approved", "I see no approval on 7, and none is needed there.", {}), ("over", "Yes. A check failed: build on 7.", dict(checks="failing", failed=["build"])), ("over", "Yes. The checks are green on 7.", {}), ("over", "Not yet. The checks are still running on 7.", dict(checks="pending")), ("red", "Not yet. The checks are still running on 7.", dict(checks="pending")),
                            ("ready", "I cannot say yet. Pull request 7 is green, and whether it has conflicts is not worked out.", dict(free=False)), ("ready", "Nothing that T3 Code knows of stands in its way, but 7 has no checks and no review.", dict(checks="")), ("ready", "Not yet. Pull request 7 is green, but behind its base branch.", dict(behind=True)),
                            ("ready", "Yes, as of 40 minutes ago. Pull request 7 is green, and nothing stands in its way.", dict(at=now - 2400)), ("merged", "Not yet, as of 2 hours ago. Pull request 7 is green, and nothing stands in its way.", dict(at=now - 7300)), ("merged", "Yes. Pull request 7 was merged 2 hours ago.", dict(state="merged", merged=now - 7300, at=now - 7300)),
                            ("nonsense", "Pull request 7 is green, and nothing stands in its way.", {}), ("ready", "Yes. Pull request 7 is green, and nothing stands in its way.", {}), ("ready", "No. Pull request 7 has conflicts.", dict(clash=True, free=False)),
                            ("ready", "Not yet. Pull request 7 has checks that are still running.", dict(checks="pending")), ("ready", "Yes. Pull request 7 was merged." if False else "Pull request 7 was merged.", dict(state="merged")), ("how", "Pull request 7 is green, and nothing stands in its way. T3 Code last looked at it 40 minutes ago.", dict(at=now - 2400))):
        got = pulls.single({**at, **more}, ask, now, name); check(f"{ask}: {want}", got == want, got)


def addresses():
    """Only the page of that very pull request is opened, wherever it is kept."""
    for good, url, repo, host in ((1, "https://github.com/someone/lamp-shop/pull/7", "someone/lamp-shop", "github.com"), (1, "https://GitHub.com/Someone/Lamp-Shop/pull/7/", "someone/lamp-shop", "github.com"), (1, "https://git.test/group/sub/shop/-/merge_requests/7", "group/sub/shop", "git.test"),
                                  (1, "https://bitbucket.org/team/shop/pull-requests/7", "team/shop", "bitbucket.org"), (1, "https://dev.azure.com/org/project/_git/shop/pullrequest/7", "org/project/shop", "dev.azure.com"), (1, "https://git.test:8443/a/b/pulls/7", "a/b", "git.test:8443"), (1, "https://github.com/someone/lamp-shop/pull/7/files", "someone/lamp-shop", "github.com"), (1, "https://bitbucket.org/team/shop/pull-requests/7/overview", "team/shop", "bitbucket.org"), (1, "https://dev.azure.com/org/My%20Project/_git/My%20Shop/pullrequest/7", "org/My Project/My Shop", "dev.azure.com"), (1, "https://dev.azure.com/org/My%20Project/_git/shop/pullrequest/7", "org/My%20Project/_git/shop", "dev.azure.com"),
                                  (1, "https://git.test/projects/KEY/repos/shop/pull-requests/7/overview", "KEY/shop", "git.test"), (1, "https://git.test/gitlab/group/shop/-/merge_requests/7", "group/shop", "git.test"), (0, "https://github.com/someone/lamp-shop/issues/7", "someone/lamp-shop", "github.com"), (0, "https://github.com/someone/lamp-shop/discussions/7", "someone/lamp-shop", "github.com"),
                                  (0, "https://github.com/someone/else/lamp-shop/pull/7", "someone/lamp-shop", "github.com"), (0, "https://github.com/someone/lamp-shop/pull/7/a/b/c", "someone/lamp-shop", "github.com"), (0, "https://github.com/someone%2Flamp-shop/pull/7", "someone/lamp-shop", "github.com"), (0, "https://unrelated.invalid/news", "someone/lamp-shop", "github.com"),
                                  (0, "https://unrelated.invalid/someone/lamp-shop/pull/7", "someone/lamp-shop", "github.com"), (0, "https://github.com/someone/lamp-shop/pull/8", "someone/lamp-shop", "github.com"), (0, "https://github.com/other/thing/pull/7", "someone/lamp-shop", "github.com"), (0, "http://github.com/someone/lamp-shop/pull/7", "someone/lamp-shop", "github.com"),
                                  (0, "https://github.com@bad.test/someone/lamp-shop/pull/7", "someone/lamp-shop", "github.com"), (0, "https://github.com/someone/lamp-shop/pull/7?next=x", "someone/lamp-shop", "github.com"), (0, "https://github.com/someone/lamp-shop/../../x/7", "someone/lamp-shop", "github.com"), (0, "file:///c:/x.exe", "someone/lamp-shop", "github.com"), (0, "", "a/b", "github.com")):
        check(f"{url or 'no address'} is {'' if good else 'not '}opened", pulls.leads_to(dict(url=url, repo=repo, host=host, n=7)) == bool(good))


def asks():
    """Through the pretend T3 Code: his words, the step, and what he hears."""
    a, h, g, *_ = made(at="a1"); other, web = SimpleNamespace(app="Code.exe", url="", text=""), SimpleNamespace(app="chrome.exe", url="https://github.com/x/y/pull/3", text="")

    def hears(text, window=None):
        a.look(); s = quick(a, text, window or g); return s and says(lambda: a.serve(s, window or g))
    have(); a.look()
    for text in ("How are my PRs doing?", "Is 133 merged yet?", "Did the checks pass?", "How's the PR doing?"): check(f'"{text}" when no thread has one is not for here', quick(a, text, g) is None, quick(a, text, g))
    have(a1=[pull(133), pull(9, "An old one", "merged", mergedAt=iso(9 * 86400))], b2=[pull(140, "Menus", checksState="failing", watch=dict(failedChecks=["tests (3.11)"]))], c3=[pull(12, "Prices", mergeability="conflicting", checksState="passing")], s1=[pull(77, "From a helper", checksState="pending")])
    got = hears("How are my PRs doing?")
    check("all of them, what needs him first", got == "Your threads have 4 open pull requests. 140 (Menus) has a failed check, tests (3.11). 12 (Prices) has conflicts. 133 is green, and nothing stands in its way. 77 has checks that are still running.", got)
    check("one by its number, also from another app", hears("Is 133 merged yet?", other) == "Not yet. Pull request 133 (Fix login) is green, and nothing stands in its way.", hears("Is 133 merged yet?", other))
    check("what its helper opened is of that thread", a.find("the thread for PR 77")["id"] == "c3")
    check("the one of the open thread", (got := hears("How is this thread's PR doing?")) == "Pull request 133 (Fix login) is green, and nothing stands in its way.", got)
    check("the checks, in T3 Code", (got := hears("Did the checks pass?")) == "Yes. The checks are green on 133 (Fix login).", got)
    check("and with something else in front they are not for here", quick(a, "Did the checks pass?", other) is None)
    check("a number that no thread has", quick(a, "Is 555 merged yet?", g) is None and "no thread in T3 Code has pull request 555" in says(lambda: a.serve(dict(act="pulls", of=555), g)))
    hears("Is 140 merged yet?", other); check('"that PR" is the one that was spoken of', "140 (Menus)" in (got := hears("Does that PR have conflicts?", other)), got)
    check('and "go there" leads to its thread', (s := quick(a, "go there", g)) and a.find(s["to"], window=g)["id"] == "b2", s)
    a.pull = None; check("several are open and none was named: not a guess", quick(a, "How's the PR doing?", other) is None and "Which pull request: " in says(lambda: a.serve(dict(act="pulls", of="it"), other)), says(lambda: a.serve(dict(act="pulls", of="it"), other)))
    check("the PR on a page in the browser is not one of these", quick(a, "Is the PR approved?", web) is None and quick(a, "How are my PRs doing?", web) is not None)
    check("by the name of the thread", (got := hears("How is the price list thread's PR doing?", other)) == "Price list has 2 open pull requests. 12 (Prices) has conflicts. 77 (From helper) has checks that are still running.", got)
    check("which ones", (got := hears("Which of my PRs are failing?")) == "1 is failing: 140 (Menus).", got); check("none of them", (got := hears("Which of my PRs are approved?")) == "None of your pull requests in T3 Code is approved.", got)
    check("whose it is", (got := hears("Which thread is PR 140 from?")) == "140 (Menus) belongs to Fix Firefox menu.", got)
    opened = []; a.start = opened.append; got = hears("Open PR 140."); check("in the browser", opened == ["https://github.com/someone/lamp-shop/pull/140"] and got == "Opened 140 (Menus) in your browser.", (opened, got))
    W.threads[1]["pullRequests"][0]["url"] = "file:///c:/x.exe"; got = hears("Open PR 140."); check("only a web address is opened", len(opened) == 1 and "does not know the address" in got, (opened, got))
    have(a1=[pull(5, "One"), pull(6, "Two", repo="someone/notes")], b2=[pull(5, "Other five", repo="someone/notes")]); got = hears("How are my PRs doing?"); check("two repositories: he hears which", "6 in notes (Two)" in got and "5 in lamp-shop (One)" in got, got)
    check("a title that is cut off does not end in a small word", a.called(pulls.gather([dict(updated=1, pulls=T.T3Adapter._pulls(dict(pullRequests=[pull(125, '"Go back" and "go forward" at once in apps that are no browser')])))])[0]) == "125 (Go back and go forward)")
    g.at = "c3"; g.url = ""; check("the same number in both: he is asked", "Which one: 5 in " in (got := hears("Is PR 5 merged?")), got); g.at = "a1"; g.url = ""; check("unless one is of the open thread", "(One)" in (got := hears("Is PR 5 merged?")), got)
    check("he can say which", (got := says(lambda: a.serve(dict(act="pulls", of="5 in lamp-shop", ask="merged"), other))).startswith("Not yet. Pull request 5 in lamp-shop (One)"), got); check("and one that is not there", "no thread in T3 Code has pull request 5 in moon" in says(lambda: a.serve(dict(act="pulls", of="5 in moon"), other)))
    g.at = "c3"; g.url = ""; hears("Is PR 5 merged?"); h.asked = "the notes one"; check("the brain knows what he is answering", '"5 in' not in a.about_pulls() and '"act":"pulls"' in a.about_pulls()); a.wondered = 0.0; check("and only then", not a.about_pulls()); h.asked = ""; g.at = "a1"; g.url = ""
    have(a1=[pull(5, "One", "merged", mergedAt=iso(3600))], b2=[pull(5, "Other five", repo="someone/notes")]); check("one of them was merged just now: that can be the one", "Which one: 5 in " in (got := hears("Is PR 5 merged?", other)), got); have(a1=[pull(5, "One", "merged", mergedAt=iso(90 * 86400))], b2=[pull(5, "Other five", repo="someone/notes")])
    check("one from long ago is not, and he hears which it is", (got := hears("Is PR 5 merged?", other)).startswith("Not yet. Pull request 5 in notes (Other five)"), got); twin = dict(pull(5, "Twin"), host="git.test", url="https://git.test/someone/lamp-shop/pull/5"); have(a1=[twin], b2=[pull(5, "One")])
    check("the same name on two servers is two as well", "Which one: 5 in someone/lamp-shop on " in (got := hears("Is PR 5 merged?", other)), got); check("and a thread for it is not a guess", "Which one in T3 Code" in says(lambda: a.find("the thread for PR 5 in T3 Code", first=True)), says(lambda: a.find("the thread for PR 5 in T3 Code", first=True)))
    have(a1=[pull(133, "Docs", repo="someone/lamp-shop-docs")], b2=[pull(133, "Shop")], c3=[pull(134, "More", "merged", mergedAt=iso(90)), pull(12, "Twelve")]); one = says(lambda: a.serve(dict(act="pulls", of="133 in lamp-shop"), g)); check("the very name of a repository goes before one that begins like it, also in the thread of the other", "(Shop)" in one, one)
    one = says(lambda: a.serve(dict(act="pulls", of=[134, 12], ask="merged"), g)); check("several at once, each with its answer", one == "Yes. Pull request 134 (More) was merged 1 minute ago. Not yet. Pull request 12 (Twelve) is green, and nothing stands in its way.", one); opened.clear(); one = says(lambda: a.serve(dict(act="pulls", of="PR 1 and 2", ask="open"), g)); check('"PR 1 and 2" is not 12', not opened and "has pull request 1" in one, (one, opened))
    one = says(lambda: a.serve(dict(act="pulls", of="PR 1,2", ask="open"), g)); check('nor is "PR 1,2"', (h.__setattr__("asked", "Open PR 1,2."), a.quick("open pr 12", g))[1] is None and (h.__setattr__("asked", "Open PR 1,342."), True)[1] and not opened and "has pull request 1" in one, (one, opened)); one = says(lambda: a.serve(dict(act="pulls", of="one hundred and thirty four", ask="merged"), g)); check("a number in words is one number", one.startswith("Yes. Pull request 134 (More)"), one)
    one = says(lambda: a.serve(dict(act="pulls", of="one hundred and thirty four and twelve", ask="merged"), g)); check("and two are two", "134 (More)" in one and "12 (Twelve)" in one, one)
    have(a1=[pull(8, "Mine", "merged", mergedAt=iso(7300)), pull(3, "Older", "merged", mergedAt=iso(9e5))]); got = hears("How are my PRs doing?"); check("none is open any more", got == "None of your pull requests in T3 Code is open. 8 (Mine) was merged since yesterday.", got)
    have(a1=[pull(n, f"Part {n}") for n in range(20, 27)] + [pull(n, f"Bit {n}", checksState="pending") for n in (30, 31)] + [pull(n, f"Bad {n}", checksState="failing") for n in range(40, 45)]); got = hears("How are my PRs doing?")
    check("many: only what needs him one by one", got == "Your threads have 14 open pull requests. 44 has a failed check. 43 has a failed check. 42 has a failed check. 41 and 40 need a look as well. 26, 25, 24, 23 and 3 more are green, and nothing stands in their way. 31 and 30 have checks that are still running.", got)
    have(a1=[pull(8), dict(pull(9), snapshot=None), dict(pull(10), source="stack-dismissed"), dict(pull(11), number="x")]); got = hears("How are my PRs doing?"); check("one that T3 Code has not looked at yet is left out", got == "Pull request 8 (Fix login) is green, and nothing stands in its way.", got)
    have(a1=[pull(8, seen=5000)]); got = hears("How are my PRs doing?"); check("he hears when that was a while ago", got.endswith("T3 Code last looked at it 1 hour ago."), got)
    have(a1=[pull(8, "ghp_" + "abcdefghij0123456789" * 2 + " leaked\nline")]); got = hears("How are my PRs doing?"); check("no key of a title is said", "ghp_abc" not in got and "\n" not in got, got)
    old = [t3.thread(f"o{i}", f"Old {i}", 5000 + i) for i in range(100)]; W.threads += old; old[-1]["pullRequests"] = [pull(300, "Far down")]; a.look(); got = hears("Is 300 merged yet?"); check("an open one of an old thread is not lost", got and "300 (Far down)" in got, got); del W.threads[-100:]
    hides = privacy.names.hides; have(a1=[pull(8)], b2=[pull(9)])
    try: privacy.names.hides = lambda app, title="": "it" if "Login" in title else ""; got = hears("How are my PRs doing?"); check("those of a private thread are left out", "9 (" in got and "8 (" not in got and quick(a, "Is 8 merged yet?", g) is None and "8 " not in a.about_pulls(), got)
    finally: privacy.names.hides = hides
    have(s1=[pull(77, "Hidden work", repo="org/hidden-repo")], a1=[pull(8)]); helper = next(t for t in W.threads if t["id"].endswith("s1"))["title"]
    try: privacy.names.hides = lambda app, title="": "it" if title == helper else ""; got = hears("How are my PRs doing?"); check("nor is one that a private helper of a thread opened", "77" not in got and quick(a, "Is 77 merged yet?", g) is None and "Hidden" not in a.about_pulls() and "no thread" in says(lambda: a.serve(dict(act="pulls", of=77, ask="wait"), g)) and not a.eyes, got); privacy.names.hides = lambda app, title="": "it" if "Hidden" in title else ""; got = hears("How are my PRs doing?"); check("or one with a private name itself", "77" not in got and "8 (" in got, got)
    finally: privacy.names.hides = hides
    key = "ghp_" + "abcdefghij0123456789" * 2; have(a1=[pull(8, checksState="failing", watch=dict(failedChecks=[key]))]); got = hears("Did the checks fail on PR 8?"); h.asked = "is my PR ok"; check("no key in the name of a check is said, or gets to the brain", got.startswith("Yes. A check failed") and key not in got + a.about_pulls() + hears("How are my PRs doing?"), got)
    have(a1=[pull(8, seen=9000)]); check("none is failing, as far as it was looked at", (got := hears("Which of my PRs are failing?")) == "None of your pull requests in T3 Code is failing. T3 Code last looked at it 2 hours ago.", got)
    a.look(); h.asked = "have the thread for PR 8 fix the comments"; around = a.around(); check("the brain hears of them when he speaks of one", '8 "Fix the login"' in around and '"act":"pulls"' in around and "Login page" in around, around[-900:]); h.asked = "open the price list"; h.said = ""; a.wondered = 0.0; check("and only when he does", '"act":"pulls"' not in a.around())
    for t in list(W.threads): t["pullRequests"] = []
    real, W.threads[:] = W.threads[:], []; check("a T3 Code without threads", "No thread in T3 Code has a pull request" in says(lambda: a.serve(dict(act="pulls"), g)), says(lambda: a.serve(dict(act="pulls"), g))); W.threads[:] = real


def goes():
    """"The thread for PR 133", wherever a thread can be named."""
    have(b2=[pull(133)], c3=[pull(140, "Prices")]); a, h, g, opened, shown = made(at="a1")
    for text, to in (("Go to the thread for PR 133", "b2"), ("Open the PR 140 thread", "c3"), ("Take me to the thread that made pull request one thirty three", "b2")):
        shown.clear(); s = quick(a, text, g); got = s and says(lambda: a.serve(s, g)); check(f'"{text}"', shown == [to] and got is None, (s, got, shown))
    check("a number that none has: not a guess", quick(a, "Go to the thread for PR 555", g) is None and "no thread in T3 Code has pull request 555" in says(lambda: a.find("the thread for PR 555 in T3 Code")), says(lambda: a.find("the thread for PR 555 in T3 Code")))
    a, h, g, *_ = made("tell the thread for PR 133 to run the tests", yes=True); W.calls.clear(); got = says(lambda: a.serve(dict(act="send", to=["the thread for PR 133"], text="Run the tests."), g))
    check("a message to it: he sees first which thread that is, for a number can be heard wrongly", h.asked and "Fix the Firefox menu" in str(h.asked) and [c[0][2] for c in W.calls if c[0][:2] == ["thread", "send"]] == ["b2"], (got, h.asked, W.calls))
    a, h, g, *_ = made("tell the thread for PR 133 to run the tests", yes=False); W.calls.clear(); says(lambda: a.serve(dict(act="send", to=["the thread for PR 133"], text="Run the tests."), g)); check("without his yes nothing goes out", not [c for c in W.calls if c[0][:2] == ["thread", "send"]], W.calls)
    have(b2=[pull(133)]); W.threads[1]["title"] = "PR 133 cleanup"
    for order, to in (("tell the PR 133 thread to run the tests", "the PR 133 thread"), ("send run the tests to the thread for PR 133", "the thread for PR 133"), ("tell the thread for PR 133 to run the tests", "PR 133 cleanup in T3 Code"), ("tell the PR 133 agent to run the tests", "PR 133 cleanup in T3 Code"),
                      ("tell PR 133's thread to run the tests", "PR 133 cleanup in T3 Code"), ("tell the 133 thread to run the tests", "PR 133 cleanup in T3 Code"), ("tell pull request one thirty three to run the tests", "PR 133 cleanup in T3 Code"), ("ask the PR cleanup thread to run the tests", "PR 133 cleanup in T3 Code"), ("tell the PR133 agent to run the tests", "PR 133 cleanup in T3 Code"), ("tell the PR-133 agent to run the tests", "PR 133 cleanup in T3 Code"), ("tell the #133 thread to run the tests", "PR 133 cleanup in T3 Code"), ("tell P.R. 133's thread to run the tests", "PR 133 cleanup in T3 Code"), ("tell the one hundred and thirty three cleanup thread to run the tests", "PR 133 cleanup in T3 Code"), ("tell the one three three cleanup thread to run the tests", "PR 133 cleanup in T3 Code"), ("tell the 133 cleanup agent to run the tests", "the 133 cleanup agent in T3 Code")):
        a, h, g, *_ = made(order, yes=False); W.calls.clear(); says(lambda: a.serve(dict(act="send", to=[to], text="Run the tests."), g)); check(f'"{order}" when a thread is called that as well: he sees it first', h.asked and not [c for c in W.calls if c[0][:2] == ["thread", "send"]], (h.asked, W.calls))
    W.threads[1]["title"] = "1 cleanup"; have(c3=[pull(1)]); a, h, g, *_ = made("tell the #1 thread to run the tests", yes=False); W.calls.clear(); says(lambda: a.serve(dict(act="send", to=["1 cleanup in T3 Code"], text="Run the tests."), g)); check("#1 is a number as well", h.asked and not [c for c in W.calls if c[0][:2] == ["thread", "send"]], (h.asked, W.calls))
    for title, n, said in (("Twenty one cleanup", 21, "tell thread twenty one to run the tests"), ("Number one cleanup", 1, "tell the number one thread to run the tests"), ("One oh three cleanup", 103, "tell the one oh three thread to run the tests"), ("Thirteen hundred and forty two", 42, "tell the thirteen hundred and forty two thread to run the tests"), ("One thousand and five", 1005, "tell the one thousand and five thread to run the tests"), ("Thirteen oh five cleanup", 1305, "tell thread thirteen oh five to run the tests"), ("A thousand things", 1000, "tell thread a thousand to run the tests"), ("Thirteen o five", 1305, "tell the thirteen o five thread to run the tests")):
        W.threads[1]["title"] = title; have(c3=[pull(n)]); a, h, g, *_ = made(said, yes=False); W.calls.clear(); says(lambda: a.serve(dict(act="send", to=[f"{title} in T3 Code"], text="Run the tests."), g)); check(f"{said!r}: he sees it, for another one has {n}", h.asked and not [c for c in W.calls if c[0][:2] == ["thread", "send"]], (h.asked, W.calls))
    W.threads[1]["title"] = "Fix the Firefox menu 2"; have(b2=[pull(133)], c3=[pull(21)]); a, h, g, *_ = made("tell the firefox menu 2 one to run the tests", yes=False); W.calls.clear(); says(lambda: a.serve(dict(act="send", to=["the firefox menu 2 one"], text="Run the tests."), g)); check("a thread that he names by its title gets it at once, as before", not h.asked and [c for c in W.calls if c[0][:2] == ["thread", "send"]], (h.asked, W.calls))
    W.threads[1]["title"] = "Fix the Firefox menu"; a, h, g, *_ = made(at="a1")
    have(b2=[pull(133)], c3=[pull(133)]); a.look(); check("two threads have it: he is asked which one gets the message", "Which one in T3 Code" in says(lambda: a.find("the thread for PR 133", reach=True)), says(lambda: a.find("the thread for PR 133", reach=True)))
    bare = lambda n: {k: v for k, v in pull(n).items() if k != "snapshot"}          # linked a moment ago, and T3 Code has not looked at it yet
    titles = [t["title"] for t in W.threads]
    for title, had, order, to, text, card in (
            ("Fix 133", [bare(133)], "tell the 133 thread to run the tests", "133", "Run the tests.", True), ("Fix 1305", [bare(1305)], "tell the thirteen oh five thread to run the tests", "1305", "Run the tests.", True), ("Fix the Firefox menu", [pull(133)], "tell the firefox menu thread for pr 133 to run the tests", "the Firefox menu", "Run the tests.", True),
            ("Fix the Firefox menu", [pull(133)], "tell the firefox menu thread for pr 133 to run the tests", "the Firefox menu", "Run the tests for PR 133.", True), ("Fix the Firefox menu", [pull(133)], "tell the firefox menu thread for 133 to run the tests", "the Firefox menu", "Run the tests.", True), ("Fix the Firefox menu", [pull(133)], "tell the firefox menu thread that has number 133 to run the tests", "the Firefox menu", "Run the tests for 133.", True),
            ("Fix the Firefox menu", [pull(133)], "tell the firefox menu thread to rebase pr 133", "the Firefox menu", "Rebase PR 133.", False), ("Fix the Firefox menu", [pull(133)], "tell the firefox menu thread to run the tests", "the Firefox menu", "Run the tests.", False), ("Fix the Firefox menu", [pull(133)], "tell the firefox menu thread that pr 133 is merged", "the Firefox menu", "PR 133 is merged.", False),
            ("Fix the Firefox menu", [pull(133)], "tell the other one to use two workers", "the other one", "Use two workers.", True), ("Phase 2", [pull(133)], "tell the phase 2 thread to run the tests", "phase 2", "Run the tests.", False)):
        W.threads[1]["title"] = title; have(c3=had); a, h, g, *_ = made(order, yes=False); W.calls.clear(); got = says(lambda: a.serve(dict(act="send", to=[to], text=text), g)); sent = [c for c in W.calls if c[0][:2] == ["thread", "send"]]; check(f'"{order}" {"is shown first" if card else "goes out at once"}', bool(h.asked) == card and bool(sent) != card, (got, h.asked, W.calls))
    for t, title in zip(W.threads, titles): t["title"] = title
    have(b2=[pull(133)]); W.threads[0]["title"] = "PR 555 thread"; a.look(); check("one that is only called that", a.find("the PR 555 thread")["id"] == "a1"); W.threads[0]["title"] = "Login page"


def waits():
    """"Tell me when it is merged": once, when it has happened, and not before."""
    news, busy, real = [], [None], agents.pc.others; agents.pc.others = lambda host: busy[0]() if callable(busy[0]) else busy[0]

    def fresh(**by):
        have(**by); a, h, g, *_ = made(at="a1"); a.keep_peeping, h.say = lambda: None, lambda text, **k: news.append(text); news.clear(); busy[0] = None; return a, h, g

    def wait(a, g, *what): return [says(lambda: a.serve(quick(a, f"Tell me when {x}", g), g)) for x in what or ("PR 133 is merged",)]
    over = lambda **k: pull(133, **{**dict(state="merged", mergedAt=iso(5)), **k})
    a, h, g = fresh(a1=[pull(133, checksState="pending")], b2=[pull(140, "Menus")]); a.WATCHES = .05; del a.keep_peeping
    try:
        s = quick(a, "Tell me when PR 133 is merged", g); got = says(lambda: a.serve(s, g)); check("it waits", got == "I will say when 133 (Fix login) is merged." and len(a.eyes) == 1, (got, a.eyes)); time.sleep(.4); check("nothing has happened, so he hears nothing", not news, news)
        got = says(lambda: a.serve(quick(a, "Let me know when the checks are done on PR 133", g), g)); check("also for its checks", got == "I will say when 133 (Fix login) has its checks done." and len(a.eyes) == 2, (got, a.eyes)); says(lambda: a.serve(quick(a, "Let me know when the checks are done on PR 133", g), g)); check("asked twice, it waits once", len(a.eyes) == 2, a.eyes)
        have(a1=[pull(133, checksState="failing", watch=dict(failedChecks=["build"]))], b2=[pull(140, "Menus")]); time.sleep(.4); check("the checks are through, and one failed", news == ["Pull request 133 (Fix login) has a failed check, build."] and len(a.eyes) == 1, (news, a.eyes)); news.clear()
        have(a1=[pull(133, state="merged", mergedAt=iso(30))], b2=[pull(140, "Menus")]); time.sleep(.4); check("merged: he hears it once, and the waiting is over", news == ["Pull request 133 (Fix login) was merged just now."] and not a.eyes and a.peeper is None, (news, a.eyes)); time.sleep(.2); check("not again", len(news) == 1, news); news.clear()
        got = says(lambda: a.serve(quick(a, "Tell me when PR 133 is merged", g), g)); check("what has happened already he hears at once, and how old that is", got.startswith("133 (Fix login) was merged just now. So there is nothing to wait for. T3 Code looked ") and not a.eyes, got)
        says(lambda: a.serve(quick(a, "Tell me when PR 140 is merged", g), g)); W.threads, real_threads = [], W.threads; time.sleep(.3); check("it is out of sight for a moment: it goes on waiting", len(a.eyes) == 1 and not news, (a.eyes, news)); W.threads = real_threads
        a.serve(dict(act="drop"), g); check('"stop waiting" ends it', not a.eyes); a.eyes = [dict(host="github.com", repo="someone/lamp-shop", n=140, until="merged", at=time.time())]; a.forget(0); check("and so does forgetting everything", not a.eyes)
        a.file = t3.HOME / "open.json"; says(lambda: a.serve(quick(a, "Tell me when PR 140 is merged", g), g)); a.off.set(); b, h, *_ = made(at="a1"); h.say = lambda text, **k: news.append(text); b.file, b.WATCHES = a.file, .05; b.was = b.left(); check("a restart does not lose it", [x["n"] for x in b.eyes] == [140], b.eyes)
        b.resume(); have(b2=[pull(140, "Menus", "closed", closedAt=iso(20))]); time.sleep(.4); check("closed without a merge: he hears that too", news == ["Pull request 140 (Menus) was closed just now and not merged."] and not b.eyes, (news, b.eyes)); check("nothing is left on the disk", not a.file.exists()); b.off.set()
        hides = privacy.names.hides
        for what in ("forget", "hide", "drop", "close"):        # he lets go of it during the call, or right before he hears it
            for late in (False, True):
                a, h, g = fresh(a1=[pull(133)]); wait(a, g); have(a1=[over()]); then, meant = a.pull, a.meant
                act = dict(forget=lambda: a.forget(0), hide=lambda: setattr(privacy.names, "hides", lambda app, title="": "it" if "Login" in title else ""), drop=lambda: a.serve(dict(act="drop"), g), close=a.close)[what]
                if late: busy[0] = lambda: act()
                else: busy[0] = ("call", "Zoom"); a.peep_once(); waited = len(a.eyes); act(); busy[0] = None
                a.off.is_set() or a.peep_once(); check(f"{what} {'right before he hears it' if late else 'during the call'}: he does not hear it, and it is not what he spoke of", not news and (late or waited == 1) and a.pull in (then, None) and a.meant is meant, (news, a.pull)); privacy.names.hides = hides
        a, h, g = fresh(a1=[pull(133)]); wait(a, g); have(a1=[over()]); busy[0] = ("call", "Zoom"); a.peep_once(); a.peep_once(); n = len(news), len(a.eyes); busy[0] = None; a.peep_once(); a.peep_once(); check("in a call he hears nothing of it, and once when it is over", n == (0, 1) and news == ["Pull request 133 (Fix login) was merged just now."] and not a.eyes, (n, news, a.eyes))
        a, h, g = fresh(a1=[pull(133, checksState="pending")]); wait(a, g, "the checks are done on PR 133"); busy[0] = ("call", "Zoom"); have(a1=[pull(133, checksState="failing", watch=dict(failedChecks=["build"]))]); a.peep_once(); have(a1=[pull(133, "Another name")]); busy[0] = None; a.peep_once(); check("what changed during the call he hears as it is then", news == ["Pull request 133 (Another name) is green, and nothing stands in its way."], news)
        for what in ("closed", "empty", "private"):             # T3 Code cannot say it when the call is over: he hears it when it can, and only once
            a, h, g = fresh(a1=[pull(133)]); wait(a, g); have(a1=[over()]); look, all_ = a.look, W.threads[:]
            if what == "empty": W.threads[:] = []
            elif what == "private": privacy.names.hides = lambda app, title="": "it" if "Login" in title else ""
            else: a.look = lambda *x, **k: [dict(app="t3", ok=False, why="", rows=[])]
            a.peep_once(); n = len(news), len(a.eyes); a.look, W.threads[:], privacy.names.hides = look, all_, hides; a.peep_once(); a.peep_once(); check(f"T3 Code is {what} when the call is over: not said now, not lost, and told once when it is back", n == (0, 1) and len(news) == 1 and not a.eyes, (n, news, a.eyes))
        helper = next(t for t in W.threads if t["id"].endswith("s1")); was = helper["title"]; a, h, g = fresh(s1=[pull(77, "Hidden work")]); wait(a, g, "PR 77 is merged"); n = len(a.eyes); have(s1=[pull(77, "Hidden work", "merged", mergedAt=iso(4))]); helper["title"] = "Diary"; privacy.names.hides = lambda app, title="": "it" if "Diary" in title else ""; a.peep_once(); check("its helper has a private name by now: he does not hear of it", n == 1 and not news, (n, news)); helper["title"], privacy.names.hides = was, hides
        a, h, g = fresh(a1=[pull(133, checksState="pending")], b2=[pull(133, checksState="pending")]); wait(a, g, "the checks are done on PR 133"); have(a1=[pull(133, checksState="failing", seen=5, watch=dict(failedChecks=["Secret plan"]))], b2=[pull(133, checksState="failing")]); privacy.names.hides = lambda app, title="": "it" if "Login" in title else ""; a.peep_once(); check("the name of the failed check came from a thread that is private now: it is not said", len(news) == 1 and "Secret" not in news[0], news); privacy.names.hides = hides
        a, h, g = fresh(a1=[pull(133)], b2=[pull(140, "Menus")]); wait(a, g, "PR 133 is merged", "PR 140 is merged"); have(a1=[over()], b2=[pull(140, "Menus", "merged", mergedAt=iso(4))]); turns = []; busy[0] = lambda: turns.append(1) or (("call", "Zoom") if len(turns) > 1 else None); a.peep_once(); check("a call begins between two of them: the second one waits", len(news) == 1 and len(a.eyes) == 1, (news, a.eyes)); busy[0] = None; a.peep_once(); check("and comes afterwards", len(news) == 2 and not a.eyes, news)
        a, h, g = fresh(a1=[pull(133)]); a.file = t3.HOME / "off.json"; wait(a, g); have(a1=[over()]); kept = lambda: [x["n"] for x in json.loads(a.file.read_text("utf-8"))["eyes"]] if a.file.exists() else []; seen = []; busy[0] = lambda: seen.append(kept()); h.say = lambda text, **k: (seen.append(kept()), news.append(text)); a.peep_once(); check("the PC goes off at any moment before he heard it: it is still on the disk, and afterwards it is not", seen == [[133], [133]] and kept() == [] and len(news) == 1, (seen, kept()))
        a, h, g = fresh(a1=[pull(133)]); wait(a, g); have(a1=[over()]); say, h.say = h.say, lambda *x, **k: 1 / 0; failed = ""
        try: a.peep_once()
        except ZeroDivisionError: failed = "yes"
        h.say = say; n = len(a.eyes); a.peep_once(); check("it could not be said: it comes again", failed and n == 1 and len(news) == 1 and not a.eyes, (failed, n, news))
        a, h, g = fresh(a1=[pull(133)]); wait(a, g, "PR 133 is merged", "the checks are done on PR 133", "someone approves PR 133"); n = len(a.eyes); have(a1=[over()]); a.peep_once(); check("three waits end with the same merge: he hears it once", n >= 2 and len(news) == 1 and not a.eyes, (n, news, a.eyes))
        a, h, g = fresh(a1=[pull(n, f"Part {n}") for n in range(201, 231)]); says(lambda: a.serve(dict(act="pulls", of="all", ask="wait"), g)); have(a1=[pull(n, f"Part {n}", "merged", mergedAt=iso(4)) for n in range(201, 231)]); t = time.perf_counter(); a.peep_once(); took = time.perf_counter() - t; check("thirty at once: none is lost", len(news) == 30 and not a.eyes and took < 2, (len(news), took))
        a, h, g = fresh(a1=[pull(133)]); wait(a, g); a.eyes[0]["at"] -= 8 * 86400; a.peep_once(); check("after a week he hears that it stops", len(news) == 1 and news[0].startswith("I stop waiting for pull request 133 (Fix login) now. A week has gone by, and it is green") and not a.eyes, news)
        news.clear(); many = [t3.thread(f"o{i}", f"Old {i}", 50 + i) for i in range(100)]; W.threads += many; [t.update(pullRequests=[pull(300, "Far down")]) for t in W.threads if t["id"].endswith("e5")]; W.threads.append(W.threads.pop(next(i for i, t in enumerate(W.threads) if t.get("pullRequests") and t["pullRequests"][0]["number"] == 300)))
        a.look(); says(lambda: a.serve(quick(a, "Tell me when PR 300 is merged", g), g)); waited = len(a.eyes); [t["pullRequests"][0]["snapshot"].update(state="merged", mergedAt=iso(3)) for t in W.threads if t.get("pullRequests") and t["pullRequests"][0]["number"] == 300]; a.peep_once(); check("one of an old thread is not lost the moment it is merged", waited == 1 and news == ["Pull request 300 (Far down) was merged just now."], (waited, news)); W.threads[:] = [t for t in W.threads if t not in many]
        a.file = t3.HOME / "broken.json"
        for bad in ('{"eyes":[{}]}', '{"eyes":[{"host":"h","repo":"r","n":1,"until":[],"at":1}]}', '{"eyes":[{"host":"h","repo":"r","n":1,"until":{},"at":1}]}', '{"eyes":[{"host":"h","repo":"r","n":1,"until":"merged","at":NaN}]}', '{"eyes":[{"host":"h","repo":"r","n":1,"until":"merged","at":99999999999}]}', '{"eyes":1}', '{"eyes":[{"at":1}]}', '[]', '{"eyes":[{"host":"h","repo":"r","n":1,"until":"never","at":1}, {"host":"github.com","repo":"someone/lamp-shop","n":133,"until":"merged","at":%f}]}' % time.time()): a.file.write_text(bad, "utf-8"); a.left(); check(f"{bad[:40]} on the disk stops nothing", len(a.eyes) == ("lamp-shop" in bad), a.eyes)
        a.eyes = []; a.file.unlink(); have(a1=[pull(133, "A name for the title")]); a, h, g, *_ = made("ask the login thread what is new", yes=True, at="a1"); a.file = t3.HOME / "open2.json"; says(lambda: a.serve(dict(act="ask", to=["the login thread"], text="What is new?"), g)); check("what waits on the disk says nothing about pull requests", a.file.exists() and "A name for" not in a.file.read_text("utf-8") and '"pulls"' not in a.file.read_text("utf-8")); a.close()
    finally: agents.pc.others = real


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 0), t3.Server); PORT = server.server_address[1]; threading.Thread(target=server.serve_forever, daemon=True).start(); t3.home(PORT)
    sentences(); words(); addresses(); asks(); goes(); waits()
    print("pulls: " + (f"{len(BAD)} bad: {BAD}" if BAD else "all good") + f", after {time.time() - START:.0f} s"); sys.stdout.flush(); os._exit(bool(BAD))
