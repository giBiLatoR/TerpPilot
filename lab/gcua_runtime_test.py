"""Fast pipe and policy tests. No Windows application, driver or model imports."""
import base64
import io
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
from threading import Event, Thread
from time import monotonic, sleep
from types import SimpleNamespace as NS
import unittest
from unittest.mock import Mock, patch
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parent))
import opengcua_fork_test as lab
import gcua_runtime as runtime
from gcua_actor import Actor, Journal, check_png, parse_turn, run_model
from gcua_live import BUTTON, CLASS, TITLE, LabTask, LiveDesktop, LiveGate
from gcua_runtime import FRAME, ProtocolError, Worker, encode, read_frame


def _pipe_child(mode):
    """Stand in for a damaged producer, never an approval source."""
    inp, out = sys.stdin.buffer, sys.stdout.buffer
    request = read_frame(inp)
    header = {k: request[k] for k in ("v", "turn", "epoch")}
    call = dict(header, kind="call", op="ui.read", args=[], seq=1)
    done = dict(header, kind="done", ok=True, stdout="🌺", stderr="", truncated=False, error="")
    if mode == "hold":
        out.write(encode(call))
        read_frame(inp)
        sleep(30)
    elif mode == "duplicate":
        out.write(encode(call))
        read_frame(inp)
        out.write(encode(call))
    elif mode == "stale":
        out.write(encode(dict(call, epoch="expired")))
    elif mode == "order":
        out.write(encode(dict(call, turn=request["turn"] + 1)))
    elif mode == "oversize":
        out.write(b"x" * (FRAME + 1))
    elif mode == "forged":
        out.write(json.dumps(dict(call, approved=True)).encode() + b"\n")
    elif mode == "stderr":
        sys.stderr.buffer.write(b"x" * (1024 * 1024))
        out.write(encode(done))
    elif mode == "unicode":
        data = encode(done)
        split = data.index("🌺".encode()) + 2
        out.write(data[:split])
        sleep(.02)
        out.write(data[split:])
    elif mode == "lost":
        return
    inp.read()


def substitute(mode):
    def spawn(directory):
        return subprocess.Popen([sys.executable, "-I", "-S", "-B", "-u", str(Path(__file__).resolve()),
                                 "--pipe-child", mode], executable=getattr(sys, "_base_executable", None),
                                shell=False, env={k: os.environ[k] for k in ("SystemRoot", "WINDIR")
                                                  if k in os.environ},
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), cwd=directory)
    return patch.object(runtime, "_spawn", spawn)


class Pipes(unittest.TestCase):
    def worker(self, **options):
        worker = Worker(**options)
        self.addCleanup(worker.close)
        return worker

    def send(self, worker, source="print(1)", rpc=None, stop=None):
        return worker.run(worker.turn + 1, source, rpc or Mock(return_value={}), stop or Event(),
                          deadline=monotonic() + 5)

    def reaped(self, worker):
        self.assertTrue(worker.revoked.is_set())
        self.assertIsNotNone(worker.process.poll())
        self.assertTrue(all(p.closed for p in (worker.process.stdin, worker.process.stdout, worker.process.stderr)))
        self.assertFalse(any(t.is_alive() for t in worker.threads))
        self.assertIsNone(worker.directory)

    def test_namespace_commit_and_task_boundary(self):
        worker = self.worker()
        self.assertTrue(self.send(worker, 'x = {"a": ["leaf"]}')["ok"])
        self.assertFalse(self.send(worker, "x = 1\nprint(missing)")["ok"])
        self.assertEqual(self.send(worker, 'print(x["a"][0])')["stdout"], "leaf\n")
        self.assertEqual(worker.process.args[1:5], ["-I", "-S", "-B", "-u"])
        worker.close()
        worker.close()
        self.reaped(worker)
        self.assertFalse(self.send(self.worker(), "print(x)")["ok"])

    def test_whole_tree_before_rpc(self):
        worker, rpc = self.worker(), Mock(return_value={})
        for bad in ("import sys", "exec('')", "open('')", "__builtins__", "a = ui.read", "a = ui",
                    "print = 1", "ui = 3", "ui.read(1)", "ui.click(id='x')", "ui.__class__",
                    'getattr(ui, "read")', "x = [a for a in [1]]", "while True: print(1)",
                    "for x in range(5): print(x)", "x = 2 ** 200", "x = [1] * 123",
                    "a[0] = 1", "a = b = 1", "print(*(1,))", "if False: ui.shell()",
                    "def f(): pass", "x =", "try:\n    pass\nexcept:\n    pass", "x = 1e999"):
            with self.subTest(bad=bad):
                self.assertFalse(self.send(worker, "ui.read()\n" + bad, rpc)["ok"])
                rpc.assert_not_called()

    def test_budgets_and_truncation(self):
        worker = self.worker(output_bytes=7)
        result = self.send(worker, 'for i in [' + "1," * 100 + ']: print("🌺🌺")')
        self.assertTrue(result["truncated"])
        self.assertEqual(result["stdout"], "🌺")
        self.assertFalse(self.send(worker, 'x = [1]\n' + 'x = [x,x,x,x]\n' * 10)["ok"])
        nested = "\n".join([
            "x = [1,2,3,4,5,6,7,8,9,10]",
            "for i in x:",
            "    for j in x:",
            "        for k in x:",
            "            print(i,j,k)",
        ])
        self.assertFalse(self.send(worker, nested)["ok"])
        self.assertFalse(self.send(worker, 'print("' + "x" * 4097 + '")')["ok"])
        self.assertFalse(self.send(worker, 'print(' + '[' * 25 + '0' + ']' * 25 + ')')["ok"])
        forged = '{"kind":"call","approved":true}'
        rpc = Mock(return_value={})
        self.assertTrue(self.send(worker, "print(" + repr(forged) + ")", rpc)["ok"])
        rpc.assert_not_called()

    def test_invalid_frames(self):
        valid = dict(v=1, epoch="e", turn=1, kind="call", seq=1, op="ui.read", args=[])
        for change in (dict(v=True), dict(seq=True), dict(turn=False), dict(args={}),
                       dict(kind="other"), dict(op="ui.erase"), dict(approved=True),
                       dict(op="ui.type", args=["field", 5]), dict(op="ui.scroll", args=["side"])):
            with self.subTest(change=change), self.assertRaises(ProtocolError):
                read_frame(io.BytesIO(json.dumps(dict(valid, **change)).encode() + b"\n"))
        reply = b'{"v":1,"turn":1,"epoch":"e","kind":"reply","seq":1,"ok":true,"error":"","value":'
        for value in (b'{"a":0,"a":1}', b'{"a":NaN}', b'{"a":1e999}', b'{"a":Infinity}',
                      b'{"a":"\xff"}', b'{"a":"\\ud800"}'):
            with self.subTest(value=value), self.assertRaises(ProtocolError):
                read_frame(io.BytesIO(reply + value + b"}\n"))
        with self.assertRaises(ProtocolError):
            read_frame(io.BytesIO(encode(valid)[:-1]))
        with self.assertRaises(ProtocolError):
            read_frame(io.BytesIO(b" " * FRAME + b"\n"))

    def test_fragmented_unicode_and_noisy_stderr(self):
        for mode in ("unicode", "stderr"):
            with self.subTest(mode=mode), substitute(mode):
                worker = self.worker(output_bytes=16)
                done = self.send(worker)
                self.assertEqual(done["stdout"], "🌺")
                if mode == "stderr":
                    self.assertTrue(done["truncated"])
                    self.assertLessEqual(len(worker.diagnostics.data), 16)
                worker.close()
                self.reaped(worker)

    def test_bad_peer_is_retired(self):
        for mode in ("forged", "stale", "order", "oversize", "duplicate", "lost"):
            with self.subTest(mode=mode), substitute(mode):
                worker, called = self.worker(), Mock(return_value={})
                with self.assertRaises(ProtocolError):
                    self.send(worker, rpc=called)
                self.assertEqual(called.call_count, int(mode == "duplicate"))
                self.reaped(worker)

    def test_blocked_read_timeout_and_stop(self):
        for cancel in (False, True):
            with self.subTest(cancel=cancel), substitute("hold"):
                worker, stop = self.worker(timeout_s=2 if cancel else .5), Event()

                def arrived(*args):
                    if cancel:
                        stop.set()
                    return {}

                with self.assertRaises(InterruptedError if cancel else TimeoutError):
                    self.send(worker, rpc=arrived, stop=stop)
                self.reaped(worker)


def png():
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    image = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
    image += chunk(b"IDAT", zlib.compress(b"\0\0\0\0")) + chunk(b"IEND", b"")
    return base64.b64encode(image).decode()


def block(code):
    return "<intent>Fixture</intent><code>" + code + "</code>"


CLICK = 'ui.click(ui.read()["rows"][1]["id"])'
TYPE = 'ui.type(ui.read()["rows"][0]["id"],"violet")'
SCROLL = 'ui.read()\nui.scroll("down")'


class Gate:
    def __init__(self, *answers):
        self.answers, self.seen, self.cancelled = iter(answers), [], Event()

    def approve(self, summary, detail):
        self.seen.append((summary, json.loads(detail)))
        reply = next(self.answers)
        return reply() if callable(reply) else reply

    def cancel(self):
        self.cancelled.set()


class Policy(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "journal.db"

    def actor(self, *decisions, desktop=None, timeout=5, task="fixture", gate=None):
        worker, journal = Worker(timeout_s=timeout), Journal(self.path, task)
        self.addCleanup(journal.close)
        self.addCleanup(worker.close)
        return Actor(worker, gate if gate is not None else Gate(*decisions),
                     desktop or lab.FakeDesktop(), journal, Event())

    def test_one_pair_only(self):
        raw = block('\nprint("a")\n')
        self.assertEqual(parse_turn(" \n" + raw + " "), ("Fixture", '\nprint("a")\n'))
        for bad in (raw + raw, raw[:-1], raw + "trailing", "prefix" + raw, block(" "),
                    block("<code>duplicate</code>"), block("<intent>nested</intent>"),
                    block("\x60\x60\x60print(1)\x60\x60\x60"), block("x" * 17000), block("\u202e"),
                    "<intent> </intent><code>x</code>", block("<foo>")):
            with self.subTest(bad=bad[:50]), self.assertRaises(ValueError):
                parse_turn(bad)

    def test_block_is_mandatory_even_without_mutations(self):
        for index, answer in enumerate((False, None, 1, object(), lambda: 1 / 0)):
            actor = self.actor(answer, task=f"task{index}")
            with patch.object(actor.worker, "run") as run:
                result = actor.submit(1, block("ui.read()"))
                self.assertEqual(result["status"], "denied")
                self.assertEqual(result["journal"][0]["stage"], "denied")
                run.assert_not_called()
            actor.journal.close()
        actor = self.actor(gate=object())
        self.assertEqual(actor.submit(1, block("print(1)"))["status"], "denied")
        self.assertIsNone(actor.worker.process)

    def test_every_mutation_is_separate(self):
        for index, (code, op) in enumerate(((CLICK, "ui.click"), (TYPE, "ui.type"), (SCROLL, "ui.scroll"))):
            with self.subTest(op=op):
                actor = self.actor(True, True, False, task=f"task{index}")
                source = code + "\n" + code + "\n" + CLICK
                result = actor.submit(1, block(source))
                self.assertEqual([x[0] for x in actor.gate.seen], ["Run a fixture code block", op, op])
                self.assertEqual(actor.gate.seen[0][1]["source"], source)
                self.assertEqual(actor.desktop.effects, [op])
                self.assertEqual(result["status"], "denied")
                self.assertEqual([r["stage"] for r in result["action_feedback"]],
                                 ["receipt_unverified", "not_dispatched"])
                actor.journal.close()

    def test_invalid_observation_and_revalidation(self):
        for index, code in enumerate(('ui.scroll("up")', 'ui.click("unknown")',
                                      'x = ui.read()["rows"][1]["id"]\nui.read()\nui.click(x)',
                                      'ui.read()\nui.scroll("side")')):
            actor = self.actor(True, True, task=f"stale{index}")
            self.assertNotEqual(actor.submit(1, block(code))["status"], "finished")
            self.assertEqual(actor.desktop.effects, [])
            actor.journal.close()
        actor = self.actor(True, lambda: setattr(actor.desktop, "value", "changed") or True)
        self.assertEqual(actor.submit(1, block(TYPE))["status"], "denied")
        self.assertEqual(actor.desktop.effects, [])

    def test_bound_todos_and_unverified_claim(self):
        actor = self.actor(True, True, True)
        ids = [str(i) for i in range(64)]
        source = ("for key in " + repr(ids) + ':\n    todo.update(key,"check","claimed_verified")')
        first = actor.submit(1, block(source))
        self.assertEqual(len(first["todo"]), 64)
        self.assertEqual(first["action_feedback"], [])
        second = actor.submit(2, block(CLICK + '\ntodo.update("0","checked","claimed_verified")'))
        self.assertEqual(second["action_feedback"][0]["verification"], "unverified")
        self.assertIs(second["action_feedback"][0]["retryable"], False)
        self.assertNotIn("65", actor.submit(3, block('todo.update("65","more","pending")'))["todo"])
        actor.journal.close()
        for index, args in enumerate((("", "what", "attempted"), ("a", "", "pending"),
                                      ("a", "a" * 257, "pending"), ("a", "done", "verified"))):
            actor = self.actor(True, task=f"invalid{index}")
            self.assertFalse(actor.submit(1, block("todo.update" + repr(args)))["todo"])
            actor.journal.close()

    def test_vision_is_a_separately_approved_one_shot(self):
        actor = self.actor(True, True, True, True)
        picture = png()
        actor.desktop.screenshot = Mock(return_value=picture)
        replies = iter((block("print(ui.read())"), block("print(ui.screenshot())"),
                        block("print(3)"), "<finish/>"))
        brain = NS(sees=True, ask=Mock(side_effect=lambda *a, **k: {"final": next(replies)}))
        result = run_model(actor, brain, "inspect")
        self.assertEqual(result["status"], "planned")
        self.assertEqual([x.kwargs["picture"] for x in brain.ask.call_args_list], [None, None, picture, None])
        self.assertFalse(any(picture in call.args[0] for call in brain.ask.call_args_list))
        actor.desktop.screenshot.assert_called_once_with()
        self.assertEqual(actor.gate.seen[2][1]["op"], "ui.screenshot")
        self.assertIsNone(actor.image)
        self.assertNotIn(picture, str(result))
        for bad in ("not png", picture[:-8], "a" * (6 * 1024 * 1024 + 1)):
            with self.assertRaises(ValueError):
                check_png(bad)

    def test_reject_unsupported_denied_and_duplicate_sharing(self):
        for index, (sees, approval, captures) in enumerate(((False, True, 0), (True, 1, 0),
                                                          (True, False, 0), (True, True, 1))):
            actor = self.actor(True, approval, task=f"image{index}")
            actor.desktop.screenshot = Mock(return_value=png())
            actor.brain = NS(sees=sees)
            result = actor.submit(1, block("ui.screenshot()\nui.screenshot()"))
            self.assertEqual(result["status"], "denied")
            self.assertIsNone(actor.image)
            self.assertEqual(actor.desktop.screenshot.call_count, captures)
            actor.journal.close()
        actor = self.actor(True, True)
        actor.brain = NS(sees=True)
        actor.desktop.screenshot = png
        actor.submit(1, block("ui.screenshot()"))
        self.assertIsNotNone(actor.image)
        actor.interrupt()
        self.assertIsNone(actor.image)

    def test_stop_and_timeout_during_approval_or_dispatch(self):
        for cancel in (False, True):
            for stage in ("block", "approval", "dispatch"):
                with self.subTest(stage=stage, cancel=cancel):
                    entered, release = Event(), Event()

                    def stall():
                        entered.set()
                        release.wait(5)
                        return True

                    actor = self.actor(stall if stage == "block" else True,
                                       stall if stage == "approval" else True, timeout=3 if cancel else .6,
                                       task=stage + str(cancel))
                    if stage == "dispatch":
                        original = actor.desktop.dispatch

                        def dispatch(prepared):
                            original(prepared)
                            stall()

                        actor.desktop.dispatch = dispatch
                    result = {}
                    job = Thread(target=lambda: result.update(actor.submit(1, block(CLICK + "\n" + TYPE))))
                    job.start()
                    try:
                        self.assertTrue(entered.wait(2))
                        if cancel:
                            actor.stop.set()
                        self.assertTrue(actor.gate.cancelled.wait(2))
                        if stage == "block":
                            self.assertIsNone(actor.worker.process)
                        else:
                            self.assertIsNotNone(actor.worker.process.poll())
                    finally:
                        release.set()
                        job.join(3)
                    self.assertFalse(job.is_alive())
                    self.assertEqual(actor.desktop.effects, ["ui.click"] if stage == "dispatch" else [])
                    self.assertEqual(result["status"], "outcome_unknown" if stage == "dispatch" else "interrupted")
                    actor.journal.close()

    def test_loss_after_effect_blocks_restart(self):
        actor = self.actor(True, True)
        original = actor.desktop.dispatch

        def lose(prepared):
            original(prepared)
            raise OSError("private diagnostic")

        actor.desktop.dispatch = lose
        result = actor.submit(1, block(TYPE))
        self.assertEqual(result["status"], "outcome_unknown")
        self.assertNotIn("private diagnostic", str(result))
        self.assertEqual(actor.journal.db.execute("PRAGMA synchronous").fetchone()[0], 2)
        actor.journal.close()
        saved = self.path.read_bytes()
        self.assertNotIn(b"violet", saved)
        self.assertNotIn(b"obs1e", saved)
        fresh = self.actor(True, True, desktop=actor.desktop)
        for turn in (1, 2):
            self.assertEqual(fresh.submit(turn, block(TYPE))["status"], "outcome_unknown")
        self.assertFalse(fresh.gate.seen)
        self.assertEqual(fresh.desktop.effects, ["ui.type"])

    def test_recover_stranded_and_preserve_partial_results(self):
        actor = self.actor(True, True)
        journal = actor.journal
        self.assertEqual(actor.submit(1, block(CLICK))["status"], "finished")
        self.assertEqual(actor.submit(1, block(CLICK))["status"], "invalid")
        journal.transition(2, 0, "block", "reserved")
        journal.transition(2, 0, "block", "running")
        journal.transition(2, 1, "ui.click", "intent")
        with self.assertRaises(Exception):
            journal.transition(2, 1, "ui.click", "intent")
        journal.transition(2, 2, "ui.type", "intent")
        journal.transition(2, 2, "ui.type", "dispatching")
        journal.close()
        fresh = self.actor()
        states = [r["stage"] for r in fresh.journal.recover()]
        self.assertEqual(states, ["finished", "receipt_unverified", "interrupted",
                                  "not_dispatched", "outcome_unknown"])
        self.assertEqual(fresh.submit(3, block(CLICK))["status"], "outcome_unknown")
        self.assertIsNone(fresh.worker.process)

    def test_journal_fault_never_dispatches(self):
        actor = self.actor(True, True)
        original = actor.journal.transition

        def transition(*args):
            if args[-1] == "dispatching":
                raise OSError
            original(*args)

        with patch.object(actor.journal, "transition", transition):
            self.assertNotEqual(actor.submit(1, block(CLICK))["status"], "finished")
        self.assertFalse(actor.desktop.effects)
        self.assertTrue(actor.worker.revoked.is_set())

    def test_cancel_during_dispatch_commit_proves_no_effect(self):
        actor = self.actor(True, True)
        transition = actor.journal.transition

        def commit(*args):
            transition(*args)
            if args[-1] == "dispatching":
                actor.stop.set()

        with patch.object(actor.journal, "transition", commit):
            result = actor.submit(1, block(TYPE))
        self.assertFalse(actor.desktop.effects)
        self.assertEqual(result["status"], "interrupted")
        self.assertEqual(result["action_feedback"][0]["stage"], "not_dispatched")
        actor.journal.close()
        fresh = self.actor(True)
        self.assertFalse(fresh.blocked)
        self.assertEqual(fresh.submit(2, block("print(1)"))["status"], "finished")

    def test_lost_receipt_is_unknown_even_if_dispatch_returned(self):
        actor = self.actor(True, True)
        transition = actor.journal.transition

        def commit(*args):
            if args[-1] == "receipt_unverified":
                raise OSError
            transition(*args)

        with patch.object(actor.journal, "transition", commit):
            result = actor.submit(1, block(CLICK))
        self.assertEqual(result["status"], "outcome_unknown")
        self.assertEqual(result["action_feedback"][0]["stage"], "outcome_unknown")
        self.assertEqual(actor.desktop.effects, ["ui.click"])
        actor.journal.close()
        self.assertTrue(self.actor().blocked)

    def test_dropped_answer_is_never_executed_or_treated_as_finished(self):
        for index, raw in enumerate((block(CLICK), "<finish/>")):
            actor = self.actor(True, True, task=f"dropped{index}")
            brain = NS(dropped=False, drop=Mock())

            def ask(prompt, picture):
                brain.dropped = True
                return {"final": raw}

            brain.ask = ask
            self.assertEqual(run_model(actor, brain, "test")["status"], "interrupted")
            self.assertFalse(actor.gate.seen)
            self.assertFalse(actor.desktop.effects)
            self.assertIsNone(actor.worker.process)
            self.assertFalse(actor.journal.recover())
            actor.journal.close()

    def test_no_replay_under_new_worker(self):
        actor = self.actor(True, True)
        actor.submit(1, block(CLICK))
        actor.worker.close()
        actor.journal.close()
        second = self.actor(True, True, desktop=actor.desktop)
        self.assertNotEqual(second.submit(1, block(CLICK))["status"], "finished")
        self.assertEqual(second.desktop.effects, ["ui.click"])
        self.assertEqual(second.gate.seen, [])


class Bindings(unittest.TestCase):
    def setUp(self):
        self.closed = False
        self.window = NS(at=dict(pid=12, window_id=34), app="fixture", read_out=True, title=TITLE,
                         term=None, blind=False, painted={}, rows={
                             1: dict(role="Edit", label="Colour", enabled=True, value=""),
                             2: dict(role="Button", label=BUTTON, enabled=True)})
        self.window.read = lambda: self.window
        self.window.hands = NS(call=Mock(return_value=dict(ok=True, image=png())))
        self.card = {"name": "review"}
        self.pilot = NS(window=self.window, halted=False, risk=Mock(return_value=""),
                        act=Mock(), check=Mock(), sensitive=Mock(return_value=None),
                        beside=Mock(side_effect=lambda *a: self.card))
        session = NS(active=True, epoch=1, job=object(), pending=None, gone=False, terppilot=self.pilot,
                     desktop=NS(only={12}))
        self.host = NS(s=session, terppilot=self.pilot, private=Mock(), approve=Mock(return_value=True))
        self.modules = dict(
            door=NS(left=lambda: False), native=NS(locked=lambda: False, kind=lambda h: CLASS, title=lambda h: TITLE),
            words=NS(shown=lambda text: " ".join(text.split())),
            privacy=NS(secret=lambda text: "hidden" in text, BOX=NS(search=lambda x: False)),
            fresh=NS(owner=lambda hwnd: 12), gaming=NS(closed=lambda *a: self.closed),
            pilot=NS(secret=lambda *a: False), effects=NS(approval_key=lambda card, batch: tuple(card.items())),
            horizon=NS(target=lambda w: (w.at["window_id"], w.at["pid"], None, "", w.app),
                       same_page=lambda *a: True))
        mock = patch.dict(sys.modules, self.modules)
        mock.start()
        self.addCleanup(mock.stop)
        self.stop = Event()
        self.desktop = LiveDesktop(self.host, self.window, self.stop)

    def test_exact_local_display_and_expiry(self):
        gate = LiveGate(self.host)
        self.assertIs(gate.approve("Review", "line 1\nline 2"), True)
        self.host.private.assert_called_once_with()
        self.host.approve.assert_called_once_with("Review", "line 1\nline 2", literal_lines=True)
        for bad in ("", "a  b", " a", "a\n\nb", "a\u202e", "a" * 6001, "hidden", "password"):
            self.assertFalse(gate.approve("Review", bad))
        self.assertEqual(self.host.approve.call_count, 1)
        self.host.approve.side_effect = lambda *a, **k: setattr(self.host.s, "epoch", 2) or True
        self.assertFalse(gate.approve("Review", "one"))
        self.modules["native"].locked = lambda: None
        self.assertFalse(gate.approve("Review", "two"))

    def test_only_bound_steps_and_nested_guard(self):
        self.pilot.act.side_effect = lambda step, w, bound, pair_ready: self.assertTrue(pair_ready(step))
        for op, expected in (("ui.type", dict(do="set", id=1, value="violet")),
                             ("ui.click", dict(do="click", id=2)),
                             ("ui.scroll", dict(do="scroll", way="up"))):
            with self.subTest(op=op):
                view = self.desktop.read()
                edit, button = view["rows"]
                args = {"ui.type": [edit["id"], "violet"], "ui.click": [button["id"]], "ui.scroll": ["up"]}
                prepared = self.desktop.prepare(op, args[op])
                self.desktop.dispatch(prepared)
                call = self.pilot.act.call_args
                self.assertEqual(call.args, (expected, self.window))
                self.assertEqual(call.kwargs["bound"], self.desktop.bound)
                self.assertFalse(call.kwargs["pair_ready"](dict(expected, extra=1)))
                with self.assertRaises(PermissionError):
                    self.desktop.prepare(op, args[op])
        self.window.hands.call.assert_not_called()
        self.assertEqual(self.desktop.screenshot(), png())
        self.window.hands.call.assert_called_once_with("get_window_state", pid=12, window_id=34,
                                                      include_accessibility_tree=False,
                                                      include_screenshot=True, max_image_dimension=1024)

    def test_changed_card_value_and_scope(self):
        handle = self.desktop.read()["rows"][0]["id"]
        prepared = self.desktop.prepare("ui.type", [handle, "violet"])
        self.card["name"] = "different"
        with self.assertRaises(PermissionError):
            self.desktop.dispatch(prepared)
        handle = self.desktop.read()["rows"][0]["id"]
        self.window.rows[1]["value"] = "changed"
        with self.assertRaises(PermissionError):
            self.desktop.prepare("ui.type", [handle, "violet"])
        for change in (dict(is_password=True), dict(enabled=False), dict(private=True), dict(seen=True)):
            with patch.dict(self.window.rows[1], change), self.assertRaises(PermissionError):
                self.desktop.read()
        with patch.dict(self.window.rows, {3: self.window.rows[1]}), self.assertRaises(PermissionError):
            self.desktop.read()
        with patch.dict(self.window.at, pid=13), self.assertRaises(PermissionError):
            self.desktop.read()
        with patch.object(self.modules["fresh"], "owner", return_value=99), self.assertRaises(PermissionError):
            self.desktop.read()
        with patch.object(self.modules["horizon"], "same_page", return_value=False), self.assertRaises(PermissionError):
            self.desktop.read()
        self.closed = True
        with self.assertRaises(PermissionError):
            self.desktop.screenshot()
        self.closed = False
        self.host.s.epoch += 1
        with self.assertRaises(PermissionError):
            self.desktop.read()
        self.pilot.act.assert_not_called()
        self.window.hands.call.assert_not_called()

    def test_in_memory_addon_is_one_shot(self):
        actor = NS(desktop=self.desktop, stop=self.stop, interrupt=self.stop.set)
        run = Mock(return_value="verified")
        task = LabTask(actor, run, "fixture")
        self.assertIsNone(task.quick("other", self.window))
        step = task.quick("fixture", self.window)
        self.assertEqual(task.serve(step, self.window), "verified")
        self.assertIsNone(task.quick("fixture", self.window))
        with self.assertRaises(PermissionError):
            task.serve(step, self.window)
        task.stop()
        self.assertTrue(self.stop.is_set())
        run.assert_called_once_with()


if __name__ == "__main__":
    if sys.argv[1:2] == ["--pipe-child"]:
        _pipe_child(sys.argv[2])
    else:
        unittest.main()
