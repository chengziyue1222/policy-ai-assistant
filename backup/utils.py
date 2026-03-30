import functools
import random
import time
from typing import Any, Callable


def sleep_random(min_seconds: float = 1, max_seconds: float = 3) -> None:
    """Sleep random seconds to reduce anti-crawler risk."""
    time.sleep(random.uniform(min_seconds, max_seconds))


def retry_request(
    func: Callable[..., Any],
    retries: int = 3,
    delay: float = 1.0,
    exceptions: tuple[type[Exception], ...] = (Exception,),
) -> Callable[..., Any]:
    """Retry wrapper for unstable request calls."""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        last_err: Exception | None = None
        for idx in range(1, retries + 1):
            try:
                return func(*args, **kwargs)
            except exceptions as exc:
                last_err = exc
                if idx < retries:
                    time.sleep(delay * idx)
        if last_err is not None:
            raise last_err
        raise RuntimeError("retry_request reached unexpected branch")

    return wrapper
