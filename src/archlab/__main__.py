"""Start the web application lab: `python -m archlab`.

What it does: starts the background worker and the web server, and prints the address.
Who calls it: `python tasks.py up`; set ARCHLAB_PORT when port 8130 is taken.
What it returns: nothing; Ctrl+C ends it.

    main() -> pump() in a thread + serve() on http://127.0.0.1:8130
"""

# The port can be changed without touching the code.
import os

# The worker needs its own thread.
import threading

# All the behaviour lives there; this file only starts it.
from archlab.server import Lab, pump, serve


# A function, so that importing this file starts nothing.
def main() -> None:
    """Run until the reader presses Ctrl+C."""
    # A word instead of a number stops here with a clear message from Python.
    port = int(os.environ.get("ARCHLAB_PORT", "8130"))
    # One lab for the life of the program; nothing is saved.
    lab = Lab()
    # Set at the end, so that the thread stops as well.
    stop = threading.Event()
    # A taken port fails here, before the thread exists.
    server = serve(port, lab)
    # daemon: the thread never keeps the program alive.
    threading.Thread(target=pump, args=(lab, stop), daemon=True).start()
    # flush, because some terminals hold the line back.
    print(f"Open http://127.0.0.1:{port} and break something. Ctrl+C stops the lab.", flush=True)
    # The server needs an orderly end.
    try:
        # Waits for requests until Ctrl+C.
        server.serve_forever()
    # The normal way to stop.
    except KeyboardInterrupt:
        # Not an error, so there is no stack trace.
        print("Stopped.")
    # In every case.
    finally:
        # The worker finishes its tick and ends.
        stop.set()
        # The port is free again.
        server.server_close()


# Runs only as a program, never on import.
if __name__ == "__main__":
    # The only statement with an effect.
    main()
