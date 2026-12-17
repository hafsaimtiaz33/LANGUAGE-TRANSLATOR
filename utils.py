"""Small helper to run slow work in a background thread safely."""
import queue
import threading


def run_async(widget, func, callback):
    q = queue.Queue()

    def worker():
        try:
            q.put((True, func()))
        except Exception as exc:  # noqa
            q.put((False, exc))

    threading.Thread(target=worker, daemon=True).start()

    def poll():
        try:
            ok, res = q.get_nowait()
        except queue.Empty:
            try:
                widget.after(100, poll)
            except Exception:
                pass
            return
        try:
            callback(ok, res)
        except Exception:
            pass

    poll()
