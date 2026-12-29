import queue
import threading


def run_with_timeout(func, *args, timeout, **kwargs):
    result = queue.Queue(maxsize=1)

    def worker():
        try:
            result.put((True, func(*args, **kwargs)))
        except BaseException as exc:
            result.put((False, exc))

    thread = threading.Thread(target=worker, daemon=True)
    thread.start()

    try:
        ok, value = result.get(timeout=timeout)
    except queue.Empty:
        raise TimeoutError(
            f"{func.__name__}() did not return within {timeout}s"
        ) from None

    if ok:
        return value

    raise value


if __name__ == "__main__":
    import time

    # should succeed
    started = time.monotonic()
    try:
        run_with_timeout(time.sleep, 3, timeout=2)
        print(f"Fail (returned after {time.monotonic() - started:.1f}s)")
    except TimeoutError:
        print(f"Success (returned after {time.monotonic() - started:.1f}s)")

    # should fail
    started = time.monotonic()
    try:
        run_with_timeout(time.sleep, 3600, timeout=2)
        print(f"Fail (returned after {time.monotonic() - started:.1f}s)")
    except TimeoutError:
        print(f"Success (returned after {time.monotonic() - started:.1f}s)")