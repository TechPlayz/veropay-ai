from collections import OrderedDict
from threading import Lock
from time import monotonic

from fastapi import HTTPException, Request


class RateLimits:
    """Bounded, process-local fixed windows per action and caller."""

    def __init__(self):
        self.buckets = {}
        self.lock = Lock()

    def check(self, action, caller, limit, seconds):
        with self.lock:
            now = monotonic()
            bucket = self.buckets.setdefault(action, OrderedDict())
            while bucket and next(iter(bucket.values()))[0] <= now:
                bucket.popitem(last=False)

            entry = bucket.get(caller)
            if entry is None and len(bucket) >= 4096:
                raise HTTPException(429, "Too many requests. Try again later.",
                                    headers={"Retry-After": str(seconds)})
            end, count = entry or (now + seconds, 0)
            if count >= limit:
                raise HTTPException(429, "Too many requests. Try again later.",
                                    headers={"Retry-After": str(max(1, int(end - now + 1)))})
            bucket[caller] = (end, count + 1)


def limit_request(request: Request, action: str, limit: int, seconds: int, user_id=None):
    address = request.client.host if request.client else "unknown"
    caller = user_id if user_id is not None else address
    request.app.state.rate_limits.check(action, caller, limit, seconds)
