"""All apps at once, kept warm: for programs that stay open and ask often.

    hub = Hub()
    hub.list()                      # [{"app", "ok", "why", "rows"}], every app asked at the same time
    hub["codex"].send(conv, ...)     # the one adapter per app, with its connection already open
"""
from __future__ import annotations

import threading
import time
from concurrent.futures import ThreadPoolExecutor, TimeoutError as Late, wait as waiting
from typing import Dict, List, Optional

from .core import Adapter, ConnectError, app_names, canonical_app, get_adapter


def plain(e: Exception) -> str:
    """The reason without the app's name in front, which the caller shows anyway."""
    text = str(e) or e.__class__.__name__
    head, sep, rest = text.partition(": ")
    return rest if sep and head in app_names() else text


class Hub:
    def __init__(self, adapters: Optional[Dict[str, Adapter]] = None):
        self.apps = adapters or {n: get_adapter(n) for n in app_names()}
        self._pool = ThreadPoolExecutor(2 * len(self.apps), thread_name_prefix="agents")
        self._asking: dict = {}
        self._lock = threading.Lock()               # between asking an app and writing down that it is asked
        self._last: Dict[str, List[dict]] = {}

    def __getitem__(self, app: str) -> Adapter:
        return self.apps[app if app in self.apps else canonical_app(app)]

    def list(self, limit: int = 60, wait: float = 6.0, only: Optional[List[str]] = None, fresh: bool = False) -> List[dict]:
        """One slow or closed app never holds up or breaks the others. fresh: how it is from now on, not what an app was asked a moment ago."""
        names = [n if n in self.apps else canonical_app(n) for n in only] if only else list(self.apps)
        end, out, asked = time.time() + wait, [], {}
        with self._lock:
            began = [self._asking[n] for n in names if n in self._asking] if fresh else []
        waiting(began, wait)
        with self._lock:
            for n in names:                         # an app still busy with the last question is not asked twice
                if n not in self._asking or self._asking[n].done():
                    self._asking[n] = self._pool.submit(self.apps[n].list, limit)
                asked[n] = self._asking[n]
        for n in names:
            try:
                if asked[n] in began:
                    raise Late
                rows = self._last[n] = asked[n].result(max(0.0, end - time.time()))
                out.append({"app": n, "ok": True, "why": "", "rows": rows})
            except Late:
                out.append({"app": n, "ok": False, "why": "it did not answer in time", "rows": self._last.get(n, [])})
            except ConnectError as e:
                out.append({"app": n, "ok": False, "why": plain(e), "rows": []})
            except Exception as e:                  # an update of the app changed something under us
                out.append({"app": n, "ok": False, "why": f"it answered in a way I do not know ({e.__class__.__name__})", "rows": []})
        return out

    def warm(self) -> None:
        """Open every connection, so the first real question does not pay for it."""
        self._pool.submit(self.list)

    def close(self) -> None:
        self._pool.shutdown(wait=False, cancel_futures=True)
        for a in self.apps.values():
            a.close()
