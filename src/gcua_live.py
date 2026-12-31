"""TerpPilot bindings for the isolated Windows fixture. No installed add-on."""
from dataclasses import dataclass
import json
import secrets
from threading import Event, Lock

from gcua_actor import check_png, display, visible
from gcua_runtime import check_call


TITLE = "TerpPilot fixture"
BUTTON = "Apply fixture"
CLASS = "TerpPilotLabFixture"


class LiveGate:
    def __init__(self, host):
        self.host = host
        self.cancelled = Event()

    def cancel(self):
        self.cancelled.set()
        session = self.host.s
        session.terppilot.halted = True
        if session.pending:
            session.answer(False, "stop", session.pending)

    def approve(self, action_summary: str, risk_detail: str) -> bool:
        import door
        import native
        import privacy
        import words

        self.host.private()
        session = self.host.s
        epoch, job = session.epoch, session.job

        def active():
            return (not self.cancelled.is_set() and not door.left() and native.locked() is False
                    and session.active and session.job is job and session.epoch == epoch
                    and not session.terppilot.halted and not session.gone)

        if (not active() or len(action_summary) + len(risk_detail) > 6000
                or words.shown(action_summary) != action_summary
                or "\n".join(filter(None, map(words.shown, risk_detail.split("\n")))) != risk_detail):
            return False
        for text in (action_summary, risk_detail):
            if not text or not visible(text) or privacy.secret(text):
                return False
        # Check the original source as well as its escaped rendering.
        if risk_detail.startswith("{"):
            try:
                items = json.loads(risk_detail).values()
            except (ValueError, RecursionError):
                return False
            for item in items:
                if isinstance(item, str) and (not visible(item) or privacy.secret(item)):
                    return False
        if not active():
            return False
        answer = self.host.approve(action_summary, risk_detail, literal_lines=True)
        return answer is True and bool(active())


@dataclass(frozen=True)
class Prepared:
    op: str
    args: tuple
    observation: str
    target: tuple
    step: tuple
    summary: str
    detail: str
    key: tuple


class LiveDesktop:
    """Bind a disposable native window and refuse every other surface."""
    def __init__(self, host, window, stop):
        import horizon

        self.host, self.window, self.stop = host, window, stop
        self.pilot, self.epoch = host.terppilot, host.s.epoch
        self.bound = horizon.target(window)
        self.hwnd, self.pid = self.bound[:2]
        self.job = getattr(host.s, "job", None)
        self.observation, self.signature, self.handles = None, None, {}

    def bind(self, window):
        import horizon

        if horizon.target(window) != self.bound:
            raise PermissionError
        self.window, self.job = window, self.host.s.job
        self.check()

    def _scope(self):
        import door
        import fresh
        import gaming
        import horizon
        import native

        s, w = self.host.s, self.window
        if (self.stop.is_set() or door.left() or native.locked() is not False or s.gone
                or not s.active or self.epoch != s.epoch or s.job is not self.job
                or self.pilot is not s.terppilot or self.pilot.halted
                or not self.pid or not self.hwnd or s.desktop.only != {self.pid}
                or fresh.owner(self.hwnd) != self.pid or native.kind(self.hwnd) != CLASS
                or native.title(self.hwnd) != TITLE or gaming.closed(self.hwnd, self.bound[3])
                or horizon.target(w) != self.bound or not horizon.same_page(w, self.bound)
                or horizon.target(self.pilot.window) != self.bound
                or w.term or w.painted or w.blind or hasattr(w, "tap")):
            raise PermissionError

    def check(self):
        self._scope()
        self.pilot.check()
        self._scope()

    def _controls(self):
        import pilot
        import privacy
        import words

        self.check()
        w = self.window
        rows = w.read().rows
        self.check()
        if not w.read_out or len(rows) > 128 or w.title != TITLE:
            raise PermissionError
        controls = {}
        for index, row in rows.items():
            label = row.get("label") or ""
            role = row["role"]
            if (row.get("private") or row.get("is_password") or row.get("seen")
                    or row.get("painted") or pilot.secret(row, w) or privacy.BOX.search(label)
                    or privacy.secret(label) or privacy.secret(str(row.get("value") or ""))):
                raise PermissionError
            if role != "Edit" and (role != "Button" or label != BUTTON):
                continue
            if (type(index) is not int or row.get("enabled") is not True
                    or row.get("offscreen") or row.get("is_offscreen") or row.get("read_only")
                    or len(label) > 160 or not visible(label) or words.shown(label) != label
                    or self.pilot.sensitive(row, w, click=role == "Button")):
                raise PermissionError
            controls[index] = row
        if sorted(row["role"] for row in controls.values()) != ["Button", "Edit"]:
            raise PermissionError
        self.check()
        return controls

    @staticmethod
    def _signature(controls):
        fields = ("role", "label", "enabled", "value", "automation_id", "class_name",
                  "parent_index", "element_index", "bounds", "actions", "hint")
        return display({i: [r.get(k) for k in fields] for i, r in controls.items()})

    def read(self) -> dict:
        self.observation, self.handles = None, {}
        controls = self._controls()
        self.signature = self._signature(controls)
        self.observation = secrets.token_hex(12)
        rows = []
        for index, row in controls.items():
            handle = secrets.token_hex(12)
            self.handles[handle] = index
            rows.append(dict(id=handle, role=row["role"], label=row.get("label") or "", enabled=True))
        return dict(observation=self.observation, rows=rows)

    def prepare(self, op: str, args: list) -> Prepared:
        import effects
        import privacy

        check_call(op, args)
        if not self.observation:
            raise PermissionError
        controls = self._controls()
        if self._signature(controls) != self.signature:
            raise PermissionError
        target = (*self.bound, TITLE)
        if op == "ui.scroll":
            step = dict(do="scroll", way=args[0])
        elif op in ("ui.type", "ui.click") and args[0] in self.handles:
            index = self.handles[args[0]]
            row = controls[index]
            target += (index, row["role"], row.get("label") or "")
            if op == "ui.type" and row["role"] == "Edit":
                if not visible(args[1]) or not args[1].isprintable() or privacy.secret(args[1]):
                    raise PermissionError
                step = dict(do="set", id=index, value=args[1])
            elif op == "ui.click" and row["role"] == "Button":
                step = dict(do="click", id=index)
            else:
                raise PermissionError
        else:
            raise PermissionError
        summary = self.pilot.risk(step.copy(), self.window) or "Perform " + op + " in the fixture"
        card = self.pilot.beside(step.copy(), self.window, summary)
        if card.get("broken") or privacy.secret(summary) or privacy.secret(display(card)):
            raise PermissionError
        key = effects.approval_key(card, batch=False)
        self.check()
        return Prepared(op, tuple(args), self.observation, target, tuple(step.items()),
                        summary, display(card), key)

    def dispatch(self, p: Prepared) -> dict:
        step = dict(p.step)

        def still_valid(candidate):
            if candidate != dict(p.step):
                return False
            return p == self.prepare(p.op, list(p.args))

        try:
            if not still_valid(step):
                raise PermissionError
            self.check()
            self.pilot.act(step, self.window, bound=self.bound, pair_ready=still_valid)
            self.check()
            return dict(stage="receipt_unverified")
        finally:
            self.observation, self.handles = None, {}

    def screenshot(self) -> str:
        controls = self._signature(self._controls())
        reply = self.window.hands.call("get_window_state", **self.window.at,
                                       include_accessibility_tree=False, include_screenshot=True,
                                       max_image_dimension=1024)
        self.check()
        if (reply.get("ok") is not True or reply.get("private")
                or controls != self._signature(self._controls())):
            raise PermissionError
        return check_png(reply["image"])


class LabTask:
    DO = {"gcualab"}
    PROMPT = ""

    def __init__(self, actor, run_once, trigger):
        self.actor, self.run_once, self.trigger = actor, run_once, trigger
        self.armed, self.claimed, self.lock = True, None, Lock()

    def quick(self, text, window) -> dict | None:
        with self.lock:
            if (self.armed and text == self.trigger and not self.actor.stop.is_set()
                    and window and window.at == self.actor.desktop.window.at):
                self.armed, self.claimed = False, window
                return {"do": "gcualab"}
        return None

    def serve(self, step, window) -> str:
        with self.lock:
            if (not window or self.claimed is not window or step != {"do": "gcualab"}
                    or self.actor.stop.is_set()):
                raise PermissionError
            self.claimed = None
        self.actor.desktop.bind(window)
        return self.run_once()

    def told(self, step) -> None:
        pass

    def stop(self):
        with self.lock:
            self.armed, self.claimed = False, None
        self.actor.interrupt()

    def close(self):
        self.stop()
        self.actor.worker.close()
