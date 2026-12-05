"""Observe the DOM until an exact expected value is available or the deadline expires."""

import time


def observe_until(read, expected, timeout=2):
    # Browser input events may return before a queued cross-tab write has rendered.
    deadline = time.monotonic() + timeout
    actual = read()
    while actual != expected and time.monotonic() < deadline:
        time.sleep(0.025)
        actual = read()
    return actual
