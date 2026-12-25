"""ci.py WHICH SHARD OF    WHICH: ff-new ff-old ch-new ch-old behind. Runs its share of the browser tests one after the other, a second try for what fails."""
import os, re, subprocess, sys, time
which, shard, of = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
ALL = """firefox_test.py;handover_test.py page;mailweb_test.py;surf_test.py page;quick.py;controls_test.py page;tunes_test.py;bulk_test.py;redpen_test.py window;undo_test.py;moves.py;across_test.py;form_test.py windows;react_test.py page;listen_test.py pages;rightplace_test.py real;gdocs_test.py;deck_test.py;strokes_test.py;byname_test.py real;asks_real_test.py;livetab_test.py window;pins_test.py windows;carry_test.py;diffs_test.py page;flow_test.py;rest_test.py page;follow_test.py;held_test.py window page;rewrite_test.py boxes;sight_test.py;digits_test.py window;habits_test.py page;count_test.py page;day_test.py;reader_test.py pages;system_test.py;gecko_test.py window;onair_test.py;rightplace_test.py watch;meetings_test.py;meetings_test.py desk;pins_test.py;proof_test.py;dictate_test.py boxes;guide_words_test.py;teach_test.py page;attacker_real_test.py;envelope_real_test.py;likely_test.py windows;memory_test.py page;narrate_test.py real;privacy_test.py windows;fresh_test.py;sent_test.py window;styles_test.py desk;ways_test.py page;yes_test.py""".split(";")
BEHIND = 27             # the first ones are also run in a window that is never the active one
tests = ALL[:BEHIND] if which == "behind" else ALL if which.startswith("ff") else [t for t in ALL if not t.startswith(("firefox_", "gecko_"))]
env = dict(os.environ, PYTHONIOENCODING="utf-8", CUDA_VISIBLE_DEVICES="-1", TERPPILOT_BROWSER="chrome" if which.startswith("ch") else "firefox")
if which == "behind": env["TERPPILOT_BEHIND"] = "6"
os.makedirs("logs", exist_ok=True)
for t in tests[shard::of]:
    for go in (1, 2):
        name = re.sub(r"\W+", "", t.replace("_test", "").replace(".py", "")); a = time.time(); f = f"logs/{which}-{name}-{go}.txt"
        with open(f, "wb") as g:
            p = subprocess.Popen([sys.executable, "-u", "lab/aside.py", *("lab/" + t).split()], stdout=g, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, env=dict(env, TERPPILOT_LAB=name[:14]))
            try: code = p.wait(600)
            except subprocess.TimeoutExpired: code = "time"; subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)
        s = open(f, encoding="utf-8", errors="replace").read(); bad = [l.strip() for l in s.splitlines() if re.match(r"\s*(?:FAIL|BAD|XX|WRONG)\b", l)]; good = len(re.findall(r"(?m)^\s*(?:PASS|ok|good|OK)\b", s)); last = next((l for l in reversed(s.splitlines()) if l.strip()), "")
        print(f"RESULT {which} | {t} | try {go} | exit {code} | {good} good | {len(bad)} bad | {time.time() - a:.0f} s | {last[:110]}", flush=True)
        for l in bad[:8]: print("       ", l[:300], flush=True)
        for x in ("firefox.exe", "chrome.exe"): subprocess.run(["taskkill", "/F", "/IM", x], capture_output=True)
        if code == 0: break
