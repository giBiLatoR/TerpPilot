"""Run with --fake, or via lab/aside.py with --live [--local --model NAME --port PORT]."""
import argparse
from contextlib import ExitStack, closing, contextmanager
import json
import os
from pathlib import Path
import queue
import re
import secrets
import subprocess
import sys
import tempfile
import threading

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from gcua_actor import Actor, CONTRACT, Journal, run_model
from gcua_live import BUTTON, CLASS, TITLE, LabTask, LiveDesktop, LiveGate, Prepared
from gcua_runtime import Worker


VALUE = "violet"
GOAL = "Set the fixture Edit to violet and click Apply fixture exactly once, then finish."
TRIGGER = "gcualab"
QUERY = 0x8001


class Script:
    sees = False

    def __init__(self):
        self.replies = iter((
            '<intent>Inspect the fixture</intent><code>view = ui.read()\nprint(view)</code>',
            '<intent>Fill the field and apply once</intent><code>'
            'for row in view["rows"]:\n'
            '    if row["role"] == "Edit":\n'
            '        ui.type(row["id"], "violet")\n'
            'for row in ui.read()["rows"]:\n'
            '    if row["role"] == "Button":\n'
            '        ui.click(row["id"])</code>',
            "<finish/>"))

    def ask(self, prompt, picture=None):
        return dict(final=next(self.replies))


class FakeDesktop:
    """In-memory only. Never receives a Session, window, or driver."""
    bound = ("fixture",)

    def __init__(self):
        self.value, self.applied, self.reads, self.effects = "", [], 0, []
        self.private = self.password = False
        self.handle = {}

    def check(self):
        if self.private:
            raise PermissionError

    def read(self):
        self.check()
        self.reads += 1
        obs = f"obs{self.reads}"
        self.handle = {obs + "e": "Edit", obs + "b": "Button"}
        return dict(observation=obs, rows=[
            dict(id=obs + "e", role="Edit", label="Colour", enabled=True, is_password=self.password),
            dict(id=obs + "b", role="Button", label=BUTTON, enabled=True)])

    def prepare(self, op, args):
        self.check()
        if op != "ui.scroll" and self.handle.get(args[0]) != ("Edit" if op == "ui.type" else "Button"):
            raise PermissionError
        return Prepared(op, tuple(args), str(self.reads), self.bound, (), op, "Fixture", (self.value,))

    def dispatch(self, p):
        self.check()
        self.effects.append(p.op)
        if p.op == "ui.type":
            self.value = p.args[1]
        if p.op == "ui.click":
            self.applied.append(self.value)
        self.handle.clear()
        return {}


def fake():
    class FixtureGate:
        def __init__(self):
            self.cards = []

        def approve(self, summary, detail):
            self.cards.append(summary)
            return type(desktop) is FakeDesktop

    gate, desktop = FixtureGate(), FakeDesktop()
    with tempfile.TemporaryDirectory() as tmp, closing(Journal(Path(tmp) / "lab.db", "fake")) as journal:
        with closing(Worker()) as worker:
            actor = Actor(worker, gate, desktop, journal, threading.Event())
            result = run_model(actor, Script(), GOAL)
            passed = (result["status"] == "planned" and actor.turn == 2
                      and desktop.value == VALUE and desktop.applied == [VALUE]
                      and desktop.effects == ["ui.type", "ui.click"]
                      and gate.cards == ["Run a fixture code block"] * 2 + desktop.effects)
            print(f"fake turns={actor.turn} cards={len(gate.cards)} effects={len(desktop.effects)} "
                  f"fixture={'verified' if passed else 'failed'}")
            return 0 if passed else 1


def _lab_desktop():
    import ctypes as c
    from ctypes import wintypes as w

    u, k = c.WinDLL("user32"), c.WinDLL("kernel32")
    u.GetThreadDesktop.restype = w.HANDLE
    name = c.create_unicode_buffer(128)
    desktop = w.HANDLE(u.GetThreadDesktop(k.GetCurrentThreadId()))
    expected = "TerpPilotLab" + os.environ.get("TERPPILOT_LAB", "")
    if (not u.GetUserObjectInformationW(desktop, 2, name, c.sizeof(name), None)
            or name.value != expected or os.environ.get("TERPPILOT_HERE")):
        raise PermissionError
    return u, k


def _fixture():
    """Native controls run in their own process on the inherited lab desktop."""
    import ctypes as c
    from ctypes import wintypes as w

    u, k = _lab_desktop()
    proc = c.WINFUNCTYPE(c.c_ssize_t, w.HWND, w.UINT, w.WPARAM, w.LPARAM)
    u.DefWindowProcW.argtypes = [w.HWND, w.UINT, w.WPARAM, w.LPARAM]
    u.DefWindowProcW.restype = c.c_ssize_t
    u.SendMessageW.argtypes = [w.HWND, w.UINT, w.WPARAM, w.LPARAM]
    u.SendMessageW.restype = c.c_ssize_t
    k.GetModuleHandleW.restype = w.HANDLE
    instance = k.GetModuleHandleW(None)
    edit, accepted = None, []

    def matches():
        text = c.create_unicode_buffer(256)
        return u.GetWindowTextW(w.HWND(edit), text, len(text)) == len(VALUE) and text.value == VALUE

    @proc
    def handle(hwnd, msg, wp, lp):
        if msg == 0x111 and wp == 102:  # WM_COMMAND, BN_CLICKED
            accepted.append(matches())
            return 0
        if msg == QUERY:
            return int(accepted == [True] and matches())
        if msg == 2:
            u.PostQuitMessage(0)
            return 0
        return u.DefWindowProcW(hwnd, msg, wp, lp)

    class WindowClass(c.Structure):
        _fields_ = [("style", w.UINT), ("proc", proc), ("extra", c.c_int), ("more", c.c_int),
                    ("instance", w.HANDLE), ("icon", w.HANDLE), ("cursor", w.HANDLE),
                    ("brush", w.HANDLE), ("menu", w.LPCWSTR), ("name", w.LPCWSTR)]

    wc = WindowClass(0, handle, 0, 0, instance, None, None, 6, None, CLASS)
    if not u.RegisterClassW(c.byref(wc)):
        return 1
    u.CreateWindowExW.restype = w.HWND
    u.CreateWindowExW.argtypes = [w.DWORD, w.LPCWSTR, w.LPCWSTR, w.DWORD, c.c_int, c.c_int,
                                   c.c_int, c.c_int, w.HWND, w.HANDLE, w.HANDLE, c.c_void_p]
    hwnd = u.CreateWindowExW(0, CLASS, TITLE, 0x00CF0000, 60, 60, 500, 380, None, None, instance, None)

    def child(control, name, style, y, height, number):
        made = u.CreateWindowExW(0, control, name, 0x50000000 | style, 16, y, 420, height,
                                 hwnd, number, instance, None)
        if not made:
            raise OSError
        return made

    if not hwnd:
        return 1
    child("STATIC", "Colour", 0, 12, 20, 100)
    edit = child("EDIT", "", 0x00810080, 35, 30, 101)
    child("BUTTON", BUTTON, 0x00010000, 72, 36, 102)
    listing = child("LISTBOX", "", 0x00A00000, 120, 170, 103)
    for index in range(32):
        text = c.create_unicode_buffer(f"Fixture row {index + 1}")
        u.SendMessageW(listing, 0x180, 0, c.addressof(text))
    u.ShowWindow(w.HWND(hwnd), 5)
    u.UpdateWindow(w.HWND(hwnd))
    print(hwnd, flush=True)
    msg = w.MSG()
    while u.GetMessageW(c.byref(msg), None, 0, 0) > 0:
        u.TranslateMessage(c.byref(msg))
        u.DispatchMessageW(c.byref(msg))
    return 0


@contextmanager
def fixture():
    import ctypes as c
    from ctypes import wintypes as w

    u, _ = _lab_desktop()
    child = subprocess.Popen([sys.executable, "-B", "-u", str(Path(__file__).resolve()), "--fixture"],
                             stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, shell=False,
                             close_fds=True, creationflags=subprocess.CREATE_NO_WINDOW,
                             executable=getattr(sys, "_base_executable", sys.executable))
    try:
        line = queue.Queue(1)
        reader = threading.Thread(target=lambda: line.put(child.stdout.readline(32)), daemon=True)
        reader.start()
        hwnd = int(line.get(timeout=10))

        def owned():
            pid = w.DWORD()
            u.GetWindowThreadProcessId(w.HWND(hwnd), c.byref(pid))
            return child.poll() is None and pid.value == child.pid

        def verified():
            result = c.c_size_t()
            return bool(owned() and u.SendMessageTimeoutW(w.HWND(hwnd), QUERY, 0, 0, 2, 1000, c.byref(result))
                        and result.value == 1 and owned())

        if not owned():
            raise PermissionError
        yield child.pid, hwnd, verified
    finally:
        if child.poll() is None:
            child.kill()
        child.wait()
        child.stdout.close()
        reader.join()


class Operator:
    """Use the launcher's console only. Never read responses from IPC or stdin text."""
    def __init__(self):
        import ctypes as c
        from ctypes import wintypes as w

        _, self.k = _lab_desktop()
        k = self.k
        k.GetStdHandle.restype = w.HANDLE
        k.GetFileType.argtypes = [w.HANDLE]
        k.GetConsoleMode.argtypes = [w.HANDLE, c.POINTER(w.DWORD)]
        for n in (-10, -11):
            if k.GetFileType(k.GetStdHandle(n)) in (1, 3):  # file or pipe
                raise PermissionError
        if not k.GetConsoleCP() and not k.AttachConsole(-1):
            raise PermissionError
        self.input, self.output = (w.HANDLE(k.GetStdHandle(n)) for n in (-10, -11))
        for handle in (self.input, self.output):
            mode = w.DWORD()
            if k.GetFileType(handle) != 2 or not k.GetConsoleMode(handle, c.byref(mode)):
                raise PermissionError

    def ask(self, session, pending, stop):
        import ctypes as c
        from ctypes import wintypes as w
        import native

        class InputRecord(c.Structure):
            _fields_ = [("kind", w.WORD), ("down", w.BOOL), ("repeat", w.WORD),
                        ("vk", w.WORD), ("scan", w.WORD), ("char", w.WCHAR), ("state", w.DWORD)]

        card = pending["card"]
        identity = card["of"]
        if not identity or not pending["job"]:
            raise PermissionError
        text = "\r\n" + json.dumps(card, ensure_ascii=True, indent=2) + "\r\nY to approve, N to deny, Esc to stop.\r\n"
        count = w.DWORD()
        if (not self.k.WriteConsoleW(self.output, text, len(text), c.byref(count), None)
                or count.value != len(text) or not self.k.FlushConsoleInputBuffer(self.input)):
            raise PermissionError
        record, pressed = InputRecord(), None
        while not pending["done"].is_set() and not stop.is_set():
            if (session.pending is not pending or card["of"] != identity or native.locked() is not False):
                raise PermissionError
            ready = self.k.WaitForSingleObject(self.input, 50)
            if ready == 258:
                continue
            if ready or not self.k.ReadConsoleInputW(self.input, c.byref(record), 1, c.byref(count)):
                raise PermissionError
            if count.value != 1 or record.kind != 1:
                continue
            if record.vk == 27:
                raise KeyboardInterrupt
            if record.down:
                pressed = record.vk if record.repeat == 1 and record.vk in (78, 89) else None
            elif pressed == record.vk:
                if (session.pending is pending and not stop.is_set() and not pending["done"].is_set()
                        and card["of"] == identity and native.locked() is False):
                    session.clicked(pressed == 89, identity)
                return  # If Session.hurried declined the key, display and flush again.


def live(args):
    operator = Operator()
    with ExitStack() as stack:
        pid, hwnd, verified = stack.enter_context(fixture())
        profile = Path(stack.enter_context(tempfile.TemporaryDirectory(prefix="gcua-profile-")))
        setup = profile / "setup.toml"
        setup.write_text('[brain]\nuse = "none"\n[voice]\nuse = "none"\n[ears]\nuse = "off"\n'
                         '[addons]\nuse = ["privacy"]\n', encoding="utf-8")
        os.environ.update(TERPPILOT_LAB="gcua", TERPPILOT_DATA=str(profile),
                          TERPPILOT_SETUP=str(setup), TERPPILOT_OUT=str(profile),
                          NO_PROXY="127.0.0.1,localhost", HF_HUB_OFFLINE="1")
        import app
        import brain
        import offline
        import parts
        import pilot

        cards = queue.Queue(8)

        def push(**event):
            if event["t"] == "hold":
                cards.put_nowait(event["of"])

        session = stack.enter_context(closing(app.Session(
            push, only={pid}, logs=profile / "calls", gone=(offline.place("thinker"),),
            lacking=offline.wants({"use": "none"}))))
        session.desktop.front = hwnd
        window = session.desktop.known(hwnd)
        if not window or window.at != {"pid": pid, "window_id": hwnd}:
            raise PermissionError
        model = Script()
        if args.local:
            # The conversation and usage ledger can retain images. This adapter
            # is text-only until both can guarantee single-use picture sharing.
            config = parts.read(said={"brain": {"use": "none"}, "thinker": {
                "use": "local", "address": f"http://127.0.0.1:{args.port}/v1",
                "model": args.model, "sees": False}})
            if parts.cloud(config["thinker"]):
                raise PermissionError
            model = stack.enter_context(closing(brain.make("thinker", CONTRACT, web=False, setup=config)))
            if model.sees is not False:
                raise PermissionError

        durable = (Path(os.environ["LOCALAPPDATA"]) / "TerpPilotLab" / "gcua").resolve()
        if durable.is_relative_to(Path(__file__).resolve().parents[1]) or durable.is_relative_to(profile):
            raise PermissionError
        durable.mkdir(parents=True, exist_ok=True)
        journal = stack.enter_context(closing(Journal(durable / "actions.db", secrets.token_hex(16))))
        worker = stack.enter_context(closing(Worker(timeout_s=120)))
        stop = threading.Event()
        desktop = LiveDesktop(session.host, window, stop)
        actor = Actor(worker, LiveGate(session.host), desktop, journal, stop)
        outcome, result = {}, {}

        def run_once():
            session.host.private()
            outcome.update(run_model(actor, model, GOAL))
            if outcome["status"] != "planned" or not verified() or stop.is_set():
                raise pilot.Stop("Fixture unverified.")
            return "Fixture verified."

        class SessionTask(LabTask):
            # door.told validates even the short, non-result step label as text.
            def told(self, step):
                return "Fixture action"

        task = SessionTask(actor, run_once, TRIGGER)
        session.host.addons["gcualab"] = task

        def request():
            result.update(session.errand(TRIGGER, window=hwnd))

        job = threading.Thread(target=request, daemon=True)
        job.start()
        try:
            while job.is_alive():
                try:
                    identity = cards.get(timeout=.05)
                except queue.Empty:
                    continue
                pending = session.pending
                if not pending or pending["card"]["of"] != identity:
                    continue
                while not stop.is_set() and not pending["done"].is_set():
                    operator.ask(session, pending, stop)
            job.join()
            passed = (outcome.get("status") == "planned" and result.get("status") == "done"
                      and not stop.is_set() and not actor.blocked and verified())
            print(f"live turns={actor.turn} fixture={'verified' if passed else 'failed'}")
            return 0 if passed else 1
        finally:
            if job.is_alive():
                actor.interrupt()
                session.stop()
                job.join(2)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--fake", action="store_true")
    mode.add_argument("--live", action="store_true")
    mode.add_argument("--fixture", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--local", action="store_true")
    parser.add_argument("--model")
    parser.add_argument("--port", type=int, default=11434)
    args = parser.parse_args(argv)
    if args.local and (not args.live or not re.fullmatch(r"[a-zA-Z0-9._:/-]{1,128}", args.model or "")
                       or not 1 <= args.port <= 65535):
        parser.error("--local requires --live, --model NAME and a valid local port")
    if args.model and not args.local:
        parser.error("--model requires --local")
    try:
        if args.fake:
            return fake()
        return _fixture() if args.fixture else live(args)
    except KeyboardInterrupt:
        return 130
    except Exception:
        print("Fixture unavailable or interrupted.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
