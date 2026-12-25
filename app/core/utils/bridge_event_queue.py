"""Nonblocking delivery for consumers sharing an upstream bridge reader."""

from __future__ import annotations

import asyncio
import sys
from threading import Lock

from app.core.errors import response_failed_event
from app.core.utils.sse import format_sse_event

_MAX_ITEMS = 4096
_MAX_BYTES = 32 * 1024 * 1024
_PROCESS_MAX_BYTES = 256 * 1024 * 1024
_budget_lock = Lock()
_buffered_bytes = 0


class BridgeEventQueue(asyncio.Queue[str | None]):
    """Charge retained strings, including deferred reasoning, until delivery.

    Leave the base queue unbounded so put() never suspends the shared reader.
    The two control slots for an explicit failure and EOF remain available even
    when all payload capacity is occupied. Upstream settlement runs independently.
    """

    def __init__(self) -> None:
        super().__init__()
        self.response_id: str | None = None
        self._held = 0
        self._deferred = 0
        self._closed = False
        self._failure: str | None = None

    def _reserve(self, item: str, deferred_count: int = 0) -> bool:
        global _buffered_bytes
        size = sys.getsizeof(item)
        if self.qsize() + deferred_count >= _MAX_ITEMS or self._held + size > _MAX_BYTES:
            return False
        with _budget_lock:
            if _buffered_bytes + size > _PROCESS_MAX_BYTES:
                return False
            _buffered_bytes += size
            self._held += size
        return True

    def _release(self, size: int) -> None:
        global _buffered_bytes
        if size:
            with _budget_lock:
                self._held -= size
                _buffered_bytes -= size

    def defer(self, item: str, pending: list[str]) -> bool:
        if self._closed or not self._reserve(item, len(pending)):
            return False
        self._deferred += sys.getsizeof(item)
        pending.append(item)
        return True

    def release_deferred(self) -> None:
        self._release(self._deferred)
        self._deferred = 0

    def put_nowait(self, item: str | None) -> None:
        if self._closed:
            return
        if item is None:
            self._closed = True
        elif not self._reserve(item):
            self._closed = True
            self._failure = format_sse_event(
                response_failed_event(
                    "stream_incomplete",
                    "Stream delivery buffer exhausted.",
                    response_id=self.response_id,
                )
            )
            super().put_nowait(self._failure)
            item = None
        super().put_nowait(item)

    def get_nowait(self) -> str | None:
        item = super().get_nowait()
        if item is not None and item is not self._failure:
            self._release(sys.getsizeof(item))
        return item

    def discard(self) -> None:
        self._closed = True
        self.release_deferred()
        while not self.empty():
            self.get_nowait()

    def __del__(self) -> None:
        self._release(self._held)
