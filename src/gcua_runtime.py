"""Private lab interpreter. Only data goes over the pipes. No application imports."""
import ast
import json
import math
import os
from pathlib import Path
from queue import Empty, Full, Queue
import secrets
import subprocess
import sys
import tempfile
from threading import Event, Lock, Thread, current_thread
from time import monotonic
from typing import Callable


FRAME = 128 * 1024
OUTPUT = 8192
SOURCE = 16384
CALLS = 128
API = {"ui.read": 0, "ui.click": 1, "ui.type": 2, "ui.scroll": 1,
       "ui.screenshot": 0, "todo.update": 3}
FIELDS = {
    "run": {"source"}, "close": set(),
    "call": {"seq", "op", "args"}, "reply": {"seq", "ok", "value", "error"},
    "done": {"ok", "stdout", "stderr", "truncated", "error"},
}


class ProtocolError(ValueError):
    pass


def require(ok):
    if not ok:
        raise ProtocolError("invalid frame")


def check_call(op, args):
    require(type(op) is str and op in API and type(args) is list and len(args) == API[op])
    require(all(type(arg) is str and len(arg.encode("utf-8")) <= 2048 for arg in args))
    if op == "ui.scroll":
        require(args[0] in ("up", "down"))


def _unique(pairs):
    value = dict(pairs)
    require(len(value) == len(pairs))
    return value


def _invalid(_):
    raise ProtocolError("invalid number")


def _check(frame):
    require(type(frame) is dict)
    kind = frame.get("kind")
    require(type(kind) is str and kind in FIELDS)
    require(frame.keys() == {"v", "epoch", "turn", "kind"} | FIELDS[kind])
    require(type(frame["v"]) is int and frame["v"] == 1)
    require(type(frame["epoch"]) is str and 0 < len(frame["epoch"]) <= 64)
    require(type(frame["turn"]) is int and 0 < frame["turn"] < 2**63)
    if kind in ("call", "reply"):
        require(type(frame["seq"]) is int and 1 <= frame["seq"] <= CALLS)
    if kind == "run":
        require(type(frame["source"]) is str and len(frame["source"].encode()) <= SOURCE)
    if kind == "call":
        check_call(frame["op"], frame["args"])
    if kind in ("done", "reply"):
        require(type(frame["ok"]) is bool and type(frame["error"]) is str)
        require(frame["error"] == "" if frame["ok"] else frame["error"] in ("refused", "invalid"))
    if kind == "reply":
        require(type(frame["value"]) is dict)
    if kind == "done":
        require(type(frame["truncated"]) is bool)
        for key in ("stdout", "stderr"):
            require(type(frame[key]) is str and len(frame[key].encode()) <= OUTPUT)


def encode(frame):
    _check(frame)
    data = json.dumps(frame, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode() + b"\n"
    require(len(data) <= FRAME)
    return data


def read_frame(pipe):
    raw = pipe.readline(FRAME + 1)
    if not raw:
        raise EOFError
    require(len(raw) <= FRAME and raw.endswith(b"\n"))
    try:
        msg = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique, parse_constant=_invalid)
        # Also reject escaped lone surrogates and numbers that overflowed to infinity.
        encode(msg)
        return msg
    except (ValueError, RecursionError) as exc:
        raise ProtocolError("bad message") from exc


def _write(pipe, data):
    remaining = memoryview(data)
    while remaining:
        n = pipe.write(remaining)
        if not n:
            raise EOFError
        remaining = remaining[n:]
    pipe.flush()


class Buffer:
    """Keep a UTF-8 prefix. Always consume subsequent writes."""
    def __init__(self, limit=OUTPUT):
        self.limit, self.data, self.truncated = limit, bytearray(), False

    def add(self, data):
        room = self.limit - len(self.data)
        self.data.extend(data[:room])
        self.truncated |= len(data) > room

    def text(self):
        return self.data.decode("utf-8", "ignore")


def _bounded(value):
    # Count repeated references too, before serialization or comparison. A list
    # can contain many references to an earlier list, even with no arithmetic.
    left, nodes = 65536, 2048

    def visit(x, depth):
        nonlocal left, nodes
        nodes -= 1
        if nodes < 0 or depth > 16:
            raise ValueError
        t = type(x)
        if t in (dict, list):
            if len(x) > 128:
                raise ValueError
            if t is dict:
                for key, item in x.items():
                    if type(key) is not str:
                        raise ValueError
                    visit(key, depth + 1)
                    visit(item, depth + 1)
            else:
                for item in x:
                    visit(item, depth + 1)
        elif t is str:
            length = len(x.encode())
            if length > 4096:
                raise ValueError
            left -= length
            if left < 0:
                raise ValueError
        elif t is int and x.bit_length() <= 63 or t is float and math.isfinite(x):
            pass
        elif t not in (bool, type(None)):
            raise ValueError

    visit(value, 0)
    return value


def _name(node):
    if (not isinstance(node, ast.Name) or not node.id.isascii() or node.id.startswith("_")
            or "__" in node.id or len(node.id) > 48 or node.id in ("ui", "todo", "print")):
        raise ValueError
    return node.id


def _operation(node):
    f = node.func
    if not node.keywords:
        if isinstance(f, ast.Name) and f.id == "print" and len(node.args) <= 8:
            return "print"
        if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name):
            op = f.value.id + "." + f.attr
            if API.get(op) == len(node.args):
                return op
    raise ValueError


def _parse(source):
    """Validate every branch before interpreting any statement."""
    tree = ast.parse(source)
    if not tree.body or sum(1 for _ in ast.walk(tree)) > 512:
        raise ValueError

    def validate(node, depth):
        if depth > 20:
            raise ValueError
        if isinstance(node, ast.Call):
            _operation(node)
            children = node.args
        elif isinstance(node, (ast.Assign, ast.For)):
            target, = node.targets if isinstance(node, ast.Assign) else [node.target]
            _name(target)
            if isinstance(node, ast.For):
                if node.orelse:
                    raise ValueError
                children = [node.iter, *node.body]
            else:
                children = [node.value]
        elif isinstance(node, ast.Name):
            _name(node)
            return
        elif isinstance(node, ast.Constant):
            _bounded(node.value)
            return
        elif isinstance(node, ast.Dict):
            if len(node.keys) > 128 or any(not isinstance(k, ast.Constant)
                                          or type(k.value) is not str for k in node.keys):
                raise ValueError
            if len({k.value for k in node.keys}) != len(node.keys):
                raise ValueError
            children = [*node.keys, *node.values]
        elif isinstance(node, ast.Compare):
            if len(node.ops) != 1 or not isinstance(node.ops[0], (ast.Eq, ast.NotEq, ast.Lt,
                                                                    ast.LtE, ast.Gt, ast.GtE)):
                raise ValueError
            children = [node.left, *node.comparators]
        elif isinstance(node, (ast.Module, ast.Expr, ast.If, ast.Subscript, ast.List, ast.Load)):
            if isinstance(node, ast.List) and len(node.elts) > 128:
                raise ValueError
            children = ast.iter_child_nodes(node)
        else:
            raise ValueError
        for child in children:
            validate(child, depth + 1)

    validate(tree, 0)
    return tree.body


class _Refused(Exception):
    pass


class _Interpreter:
    def __init__(self, state, rpc):
        self.state, self.rpc, self.output = state.copy(), rpc, Buffer()
        self.left = 4096

    def tick(self):
        self.left -= 1
        if self.left < 0:
            raise ValueError

    def expr(self, node):
        self.tick()
        if isinstance(node, ast.Constant):
            return node.value
        if isinstance(node, ast.Name):
            return self.state[node.id]
        if isinstance(node, ast.List):
            return _bounded([self.expr(x) for x in node.elts])
        if isinstance(node, ast.Dict):
            return _bounded({k.value: self.expr(v) for k, v in zip(node.keys, node.values)})
        if isinstance(node, ast.Subscript):
            obj, key = self.expr(node.value), self.expr(node.slice)
            if type(obj) is dict and type(key) is str or type(obj) in (str, list) and type(key) is int:
                return obj[key]
            raise ValueError
        if isinstance(node, ast.Compare):
            a, b = self.expr(node.left), self.expr(node.comparators[0])
            op = node.ops[0]
            if isinstance(op, ast.Eq):
                return a == b
            if isinstance(op, ast.NotEq):
                return a != b
            if isinstance(op, ast.Lt):
                return a < b
            if isinstance(op, ast.LtE):
                return a <= b
            if isinstance(op, ast.Gt):
                return a > b
            return a >= b
        if isinstance(node, ast.Call):
            op = _operation(node)
            args = [self.expr(x) for x in node.args]
            if op != "print":
                return _bounded(self.rpc(op, args))
            if not self.output.truncated:
                line = " ".join(x if isinstance(x, str) else json.dumps(x, ensure_ascii=False) for x in args)
                self.output.add((line + "\n").encode())
            return None
        raise ValueError

    def put(self, name, value):
        self.state[name] = value
        _bounded(self.state)

    def block(self, body):
        for node in body:
            self.tick()
            if isinstance(node, ast.Assign):
                self.put(node.targets[0].id, self.expr(node.value))
            elif isinstance(node, ast.Expr):
                self.expr(node.value)
            elif isinstance(node, ast.If):
                self.block(node.body if self.expr(node.test) else node.orelse)
            elif isinstance(node, ast.For):
                items = self.expr(node.iter)
                if type(items) is not list:
                    raise ValueError
                for item in items:
                    self.put(node.target.id, item)
                    self.block(node.body)
            else:
                raise ValueError

    def run(self, source):
        error = ""
        try:
            self.block(_parse(source))
        except ProtocolError:
            raise
        except _Refused:
            error = "refused"
        except (SyntaxError, ValueError, TypeError, LookupError, OverflowError, RecursionError):
            error = "invalid"
        return dict(kind="done", ok=not error, stdout=self.output.text(), stderr="",
                    truncated=self.output.truncated, error=error)


def worker_main() -> int:
    inp, out = sys.stdin.buffer, sys.stdout.buffer
    state, epoch, previous = {}, None, 0

    def call(op, args):
        nonlocal seq
        seq += 1
        if seq > CALLS:
            raise ValueError
        try:
            check_call(op, args)
        except ProtocolError:
            raise ValueError from None
        _write(out, encode(dict(header, kind="call", seq=seq, op=op, args=args)))
        reply = read_frame(inp)
        require(reply["kind"] == "reply" and reply["seq"] == seq)
        require(all(reply[k] == v for k, v in header.items()))
        if not reply["ok"]:
            raise _Refused
        return reply["value"]

    while True:
        try:
            msg = read_frame(inp)
        except EOFError:
            return 0
        epoch = epoch or msg["epoch"]
        require(msg["epoch"] == epoch)
        if msg["kind"] == "close":
            return 0
        require(msg["kind"] == "run" and msg["turn"] > previous)
        previous, seq = msg["turn"], 0
        header = dict(v=1, epoch=epoch, turn=previous)
        interpreter = _Interpreter(state, call)
        done = interpreter.run(msg["source"])
        _write(out, encode(dict(header, **done)))
        if done["ok"]:
            state = interpreter.state


def _spawn(directory):
    command = [sys.executable, "-I", "-S", "-B", "-u",
               str(Path(__file__).resolve()), "--worker"]
    # On Windows a venv executable can be a launcher waiting on another
    # process. Hold the interpreter's own handle so kill/wait covers the pipes.
    executable = getattr(sys, "_base_executable", sys.executable) if os.name == "nt" else None
    env = {k: os.environ[k] for k in ("SystemRoot", "WINDIR") if k in os.environ}
    return subprocess.Popen(command, executable=executable, shell=False, close_fds=True,
                            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                            cwd=directory, env=env, stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE)


class Worker:
    """One epoch. The caller dispatches on the current job, never on a pipe thread."""
    def __init__(self, *, timeout_s: float = 30.0, output_bytes: int = OUTPUT):
        if not math.isfinite(timeout_s) or timeout_s <= 0 or not 0 <= output_bytes <= OUTPUT:
            raise ValueError
        self.timeout_s, self.output_bytes = timeout_s, output_bytes
        self.epoch, self.turn = secrets.token_hex(16), 0
        self.process = self.directory = None
        self.revoked, self.broken, self.expecting = Event(), Event(), Event()
        self.lifecycle, self.busy = Lock(), Lock()
        self.requests, self.replies = Queue(1), Queue(1)
        self.diagnostics, self.threads = Buffer(output_bytes), []

    def _reader(self):
        try:
            while not self.revoked.is_set():
                message = read_frame(self.process.stdout)
                require(self.expecting.is_set())
                self.expecting.clear()
                self.replies.put_nowait(message)
        except (OSError, EOFError, ValueError, Full):
            self.broken.set()

    def _writer(self):
        try:
            while not self.revoked.is_set():
                try:
                    data = self.requests.get(timeout=.05)
                except Empty:
                    continue
                self.expecting.set()
                _write(self.process.stdin, data)
        except (OSError, EOFError, ValueError):
            self.broken.set()

    def _drain(self):
        try:
            while data := self.process.stderr.read1(4096):
                self.diagnostics.add(data)
        except (OSError, ValueError):
            self.broken.set()

    def _start(self):
        with self.lifecycle:
            if self.revoked.is_set():
                raise InterruptedError
            if self.process is None:
                self.directory = tempfile.TemporaryDirectory(prefix="gcua-")
                self.process = _spawn(self.directory.name)
                for task in (self._reader, self._writer, self._drain):
                    thread = Thread(target=task, daemon=True)
                    thread.start()
                    self.threads.append(thread)

    def _shutdown(self, graceful):
        self.revoked.set()
        with self.lifecycle:
            child = self.process
            if child is not None and not child.stdout.closed:
                if graceful:
                    try:
                        # Closing the idle input is the protocol's EOF shutdown.
                        child.stdin.close()
                        child.wait(.25)
                    except (subprocess.TimeoutExpired, OSError):
                        pass
                if child.poll() is None:
                    child.kill()
                child.wait()
                for thread in self.threads:
                    if thread is not current_thread():
                        thread.join()
                for stream in (child.stdin, child.stdout, child.stderr):
                    try:
                        stream.close()
                    except OSError:
                        pass
            if self.directory is not None:
                self.directory.cleanup()
                self.directory = None

    def interrupt(self) -> None:
        self._shutdown(False)

    def close(self) -> None:
        self._shutdown(not self.busy.locked())

    def run(self, turn: int, source: str, rpc: Callable[[int, str, list], dict],
            stop: Event, *, deadline: float) -> dict:
        if not self.busy.acquire(False):
            raise RuntimeError("active turn")
        end = min(deadline, monotonic() + self.timeout_s)
        finished = Event()

        def check():
            if not math.isfinite(end) or monotonic() >= end:
                raise TimeoutError
            if self.broken.is_set():
                raise ProtocolError("pipe lost")
            if stop.is_set() or self.revoked.is_set():
                raise InterruptedError

        def guard():
            while not finished.wait(.01):
                try:
                    check()
                except (OSError, ProtocolError):
                    self.interrupt()
                    return

        watcher = Thread(target=guard, daemon=True)
        watcher.start()
        try:
            check()
            require(type(turn) is int and turn > self.turn)
            header = dict(v=1, epoch=self.epoch, turn=turn)
            request = encode(dict(header, kind="run", source=source))
            self._start()
            check()
            self.turn, seq = turn, 0
            self.requests.put_nowait(request)
            while True:
                check()
                try:
                    msg = self.replies.get(timeout=.02)
                except Empty:
                    continue
                check()
                require(all(msg[k] == value for k, value in header.items()))
                if msg["kind"] == "done":
                    result = {k: msg[k] for k in FIELDS["done"]}
                    for key in ("stdout", "stderr"):
                        buf = Buffer(self.output_bytes)
                        buf.add(result[key].encode())
                        result[key] = buf.text()
                        result["truncated"] |= buf.truncated
                    if self.diagnostics.data:
                        result["stderr"] = "worker diagnostic"[:self.output_bytes]
                    result["truncated"] |= self.diagnostics.truncated
                    check()
                    return result
                seq += 1
                require(msg["kind"] == "call" and msg["seq"] == seq)
                value = rpc(seq, msg["op"], msg["args"])
                check()
                self.requests.put_nowait(encode(dict(header, kind="reply", seq=seq,
                                                       ok=True, value=value, error="")))
        except BaseException:
            self.interrupt()
            raise
        finally:
            finished.set()
            watcher.join()
            self.busy.release()


if __name__ == "__main__" and sys.argv[1:] == ["--worker"]:
    try:
        sys.exit(worker_main())
    except (OSError, ValueError, EOFError, RecursionError):
        sys.exit(2)
