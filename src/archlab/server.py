"""Serve the web application lab on this computer, with buttons that break it.

What it does: gives the shop of lab_web.py an HTTP interface, a worker in the background and fault switches.
Who calls it: `python -m archlab`; the page in web/ calls the addresses below.
What it returns: JSON for /api/..., files for everything else; errors have a status and a sentence.

    browser -> POST /api/orders (Idempotency-Key) -> Lab.order() -> Shop
            -> POST /api/faults, /api/redrive     -> Lab
            -> GET  /api/state                    <- Lab.state()
    thread  -> Lab.tick() every 0.4 s: relay, then one message for the worker
"""

# Keeps the type hints as text, so they cost nothing when the program starts.
from __future__ import annotations

# The page and the server exchange JSON.
import json

# Windows treats a port that is taken in its own way.
import os

# The worker runs beside the web server.
import threading

# A steady clock, which a change of the system time cannot move.
import time

# Tests pass their own clock, so that they never wait.
from collections.abc import Callable

# The web server of the standard library is enough for one reader on one computer.
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# Finds the files of the page inside the installed package.
from importlib.resources import files

# The rules of the shop, with the errors that become status codes.
from archlab.lab_web import KeyReused, Payments, Shop, WorkerDied

# One error type covers every part that is switched off.
from archlab.ports import ServiceDown

# The queue with the switch.
from archlab.standins import MemoryQueue

# One second here stands for ten seconds on a cloud, or the reader would leave.
FASTER = 10
# 90 seconds on a cloud, by the numbers in zones.py.
PROMOTION = 90 / FASTER
# A lock of 30 seconds on a cloud.
LOCK = 30 / FASTER
# The switches of the page; anything else is refused.
FAULTS = ("worker", "queue", "payment", "zone")
# The only files that the server hands out, so no path can escape from the folder.
PAGES = {
    # The page itself.
    "/": ("index.html", "text/html"),
    # The behaviour of the page.
    "/app.js": ("app.js", "text/javascript"),
    # The colours of the page.
    "/style.css": ("style.css", "text/css"),
}


# Everything that a button can do, without any HTTP, so that tests stay simple.
class Lab:
    """The shop together with its faults and its clock."""

    # The clock is an argument, because a test must not wait nine seconds.
    def __init__(self, clock: Callable[[], float] = time.monotonic) -> None:
        """Start a healthy shop."""
        # Seconds from an unknown start; only differences count.
        self.clock = clock
        # The part between the shop and the worker.
        self.queue = MemoryQueue()
        # The company outside.
        self.payments = Payments()
        # Orders and outbox.
        self.shop = Shop(self.queue, self.payments)
        # All switches are off at the start.
        self.faults = dict.fromkeys(FAULTS, False)
        # Where the primary of the database runs.
        self.primary = 1
        # The moment when the standby takes over; None when nothing is going on.
        self.promoted_at: float | None = None
        # The moment when a dead worker loses its message.
        self.lock_ends: float | None = None
        # True: the next worker dies after the charge.
        self.crash = False
        # The page shows how many workers died.
        self.deaths = 0
        # Buttons and worker must not change the lab at the same time.
        self.guard = threading.RLock()

    # The customer needs the database; the other faults must not matter here.
    def order(self, key: str, amount: int) -> int:
        """Accept an order, or raise ServiceDown while the database has no primary."""
        # The worker waits until the order is complete.
        with self.guard:
            # Look at the clock first, because the standby may be ready.
            self._database()
            # The shop answers a repeated key with the same number.
            order = self.shop.place(key, amount)
            # With this fault the provider refuses everything that is ordered now.
            if self.faults["payment"] and str(order) not in self.payments.broken:
                # It stays refused until the switch goes back.
                self.payments.broken.add(str(order))
        # The page shows the number.
        return order

    # Both the shop and the worker need the primary.
    def _database(self) -> None:
        """Finish a promotion whose time has come, or raise ServiceDown."""
        # Nothing is going on.
        if self.promoted_at is None:
            # The primary answers.
            return
        # The standby is still taking over.
        if self.clock() < self.promoted_at:
            # The page asks again with the same key.
            raise ServiceDown("database")
        # The other zone has the primary now, with every confirmed order.
        self.primary, self.promoted_at = 3 - self.primary, None

    # One switch, one meaning.
    def fault(self, name: str, on: bool) -> None:
        """Switch a fault on or off."""
        # A tick must not see half of the change.
        with self.guard:
            # A second click on the same position changes nothing.
            if self.faults[name] == on:
                # A promotion must not start twice.
                return
            # Remember the position for the page.
            self.faults[name] = on
            # The queue has its own switch.
            self.queue.down = self.faults["queue"]
            # The provider is repaired.
            if name == "payment" and not on:
                # Dead letters can now be sent again.
                self.payments.broken.clear()
            # Losing the zone hurts only when the primary is in it.
            if name == "zone" and on and self.primary == 1:
                # From now on nobody can write until this moment.
                self.promoted_at = self.clock() + PROMOTION

    # The thread calls it; a test calls it by hand.
    def tick(self) -> None:
        """Run the relay once and give one message to the worker."""
        # Buttons wait for the end of the step.
        with self.guard:
            # The time of the dead worker is over.
            if self.lock_ends is not None and self.clock() >= self.lock_ends:
                # The queue lends the message to the next worker.
                self.queue.expire_locks()
                # Nobody is dead any more.
                self.lock_ends = None
            # Several parts can be down.
            try:
                # Relay and worker read the database too.
                self._database()
                # Messages leave the outbox when the queue answers.
                self.shop.relay()
                # The worker can be switched off, and a dead one needs time to return.
                if not self.faults["worker"] and self.lock_ends is None:
                    # One message per tick, slow enough to watch.
                    self.shop.work(dies=self.crash)
            # Try again at the next tick; nothing is lost meanwhile.
            except ServiceDown:
                # Every waiting piece of work is in the database or in the queue.
                return
            # The worker died after it charged the card.
            except WorkerDied:
                # Only one worker dies per click.
                self.crash = False
                # The page shows that it happened.
                self.deaths += 1
                # Nobody else gets the message before this moment.
                self.lock_ends = self.clock() + LOCK

    # One answer with everything, so that the numbers on the page belong together.
    def state(self) -> dict[str, object]:
        """Return the numbers and switches that the page shows."""
        # No tick may change a number in the middle.
        with self.guard, self.shop.lock:
            # The outbox holds the messages that the queue does not have yet.
            waiting = self.shop.sql.execute("SELECT COUNT(*) FROM outbox WHERE sent = 0").fetchone()[0]
            # Every accepted order.
            orders = self.shop.sql.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
            # Names are the same in app.js.
            return {
                # Accepted, paid or not.
                "orders": orders,
                # Written down as paid.
                "paid": self.shop.paid(),
                # What the provider really took; must never be more than the orders.
                "charges": len(self.payments.charges),
                # Safe in the database, not yet in the queue.
                "outbox": waiting,
                # In the queue or in the hands of a worker.
                "queue": len(self.queue.waiting) + len(self.queue.lent),
                # Work for a person.
                "dead": self.queue.dead_letters(),
                # Workers that died after a charge.
                "deaths": self.deaths,
                # The zone of the primary, or 0 while there is none.
                "primary": 0 if self.promoted_at is not None and self.clock() < self.promoted_at else self.primary,
                # The positions of the switches.
                "faults": dict(self.faults),
            }


# One object per request; the lab is attached to the class by serve().
class Handler(BaseHTTPRequestHandler):
    """Translate HTTP into calls of the lab."""

    # Set by serve(), before the first request.
    lab: Lab
    # A client that stops talking must not hold a thread for ever.
    timeout = 10

    # Other pages in the same browser must not be able to call this server.
    def _allowed(self) -> bool:
        """Check that the request was really meant for this computer."""
        # A foreign name that points to 127.0.0.1 is a known attack (DNS rebinding).
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0]
        # Only the two names of the loopback interface pass.
        if host in ("127.0.0.1", "localhost"):
            # The request may continue.
            return True
        # 403 says: understood and refused.
        self._send(403, {"error": "Open the lab at http://127.0.0.1."})
        # The caller must stop here.
        return False

    # All answers leave through here, so that the headers are always the same.
    def _send(self, status: int, body: dict[str, object] | bytes, kind: str = "application/json") -> None:
        """Send one answer."""
        # Files are bytes already.
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        # The status comes first in HTTP.
        self.send_response(status)
        # The page contains letters outside ASCII.
        self.send_header("Content-Type", f"{kind}; charset=utf-8")
        # Without the length the browser would wait for more.
        self.send_header("Content-Length", str(len(data)))
        # The browser may load only files of this server.
        self.send_header("Content-Security-Policy", "default-src 'self'; frame-ancestors 'none'")
        # The numbers change all the time.
        self.send_header("Cache-Control", "no-store")
        # Tells a well-behaved client when to come back.
        if status == 503:
            # One second is right for the accelerated clock.
            self.send_header("Retry-After", "1")
        # An empty line ends the headers.
        self.end_headers()
        # The content closes the answer.
        self.wfile.write(data)

    # The name do_GET is given by the standard library.
    def do_GET(self) -> None:
        """Answer the page, its files and the state."""
        # Strangers get nothing, not even the page.
        if not self._allowed():
            # The refusal is on its way.
            return
        # The page asks for this twice per second.
        if self.path == "/api/state":
            # One consistent picture of the lab.
            self._send(200, self.lab.state())
        # The three files of the page.
        elif self.path in PAGES:
            # The table gives the name and the type.
            name, kind = PAGES[self.path]
            # Read from the package, so it works from any folder.
            self._send(200, files("archlab").joinpath("web", name).read_bytes(), kind)
        # Everything else does not exist.
        else:
            # A sentence is kinder than a number alone.
            self._send(404, {"error": "There is nothing at this address."})

    # The name do_POST is given by the standard library.
    def do_POST(self) -> None:
        """Accept an order or move a switch."""
        # Strangers get nothing.
        if not self._allowed():
            # The refusal is on its way.
            return
        # Each kind of failure has its own status.
        try:
            # The body is checked before anything happens.
            status, answer = self._post(self._json())
        # The client sent something that we cannot use.
        except ValueError as error:
            # 409 for a key that was used for something else, 400 for the rest.
            status, answer = (409 if isinstance(error, KeyReused) else 400), {"error": str(error)}
        # A part is down; the same request may work soon.
        except ServiceDown as error:
            # 503 invites the client to try again with the same key.
            status, answer = 503, {"error": f"The {error} is not available. Try again with the same key."}
        # One place sends all answers.
        self._send(status, answer)

    # A page on another site cannot send this content type without asking first.
    def _json(self) -> dict[str, object]:
        """Read and check the body."""
        # The type also stops simple forms from other sites.
        if self.headers.get("Content-Type") != "application/json":
            # Told as a sentence, because a person may read it.
            raise ValueError("The body must be application/json.")
        # A wrong number raises ValueError by itself.
        size = int(self.headers.get("Content-Length") or 0)
        # An order needs less than one hundred bytes.
        if not 0 < size <= 1000:
            # Nothing is read, so a large body costs nothing.
            raise ValueError("The body must have between 1 and 1000 bytes.")
        # Broken JSON raises a kind of ValueError.
        body = json.loads(self.rfile.read(size))
        # A list or a number has no fields.
        if not isinstance(body, dict):
            # Every address here expects fields.
            raise ValueError("The body must be a JSON object.")
        # The fields are checked by the caller.
        return body

    # The three things that a client can ask for.
    def _post(self, body: dict[str, object]) -> tuple[int, dict[str, object]]:
        """Do what the address says and return status and answer."""
        # A customer buys something.
        if self.path == "/api/orders":
            # The key and the amount decide everything.
            key, amount = self.headers.get("Idempotency-Key") or "", body.get("amount")
            # Without a key a repeated request would be a second purchase.
            if not 8 <= len(key) <= 100:
                # The page uses a random identifier of 36 letters.
                raise ValueError("The header Idempotency-Key must have 8 to 100 characters.")
            # True is a number for Python, so the exact type is checked.
            if type(amount) is not int or not 1 <= amount <= 100_000:
                # Cents, as everywhere in this repository.
                raise ValueError("The amount must be a whole number of cents from 1 to 100000.")
            # 202: accepted, and the payment comes later.
            return 202, {"order": self.lab.order(key, amount)}
        # A switch was moved.
        if self.path == "/api/faults":
            # Name and position.
            name, on = body.get("name"), body.get("on")
            # This one is a push button, because it works only once.
            if name == "crash":
                # The next worker will die after the charge.
                self.lab.crash = True
            # Only known switches, and only true or false.
            elif isinstance(name, str) and name in FAULTS and isinstance(on, bool):
                # The lab knows what it means.
                self.lab.fault(name, on)
            # Anything else is a mistake in the page.
            else:
                # The list helps the person who uses curl.
                raise ValueError(f"Known faults: {', '.join(FAULTS)}, crash.")
            # The page draws the new positions at once.
            return 200, self.lab.state()
        # The person has repaired the cause.
        if self.path == "/api/redrive":
            # The number shows whether there was anything to send.
            return 200, {"sent": self.lab.queue.redrive()}
        # A wrong address is the only case that is left.
        return 404, {"error": "There is nothing at this address."}

    # One line per request would bury the address that the reader needs.
    def log_message(self, format: str, *args: object) -> None:
        """Stay silent."""


# The standard server lets two programs share one port on Windows, and then nobody knows who answers.
class LocalServer(ThreadingHTTPServer):
    """A web server that refuses a port which is already taken."""

    # On macOS and Linux this setting only allows a quick restart, so it stays on there.
    allow_reuse_address = os.name != "nt"


# Split from the endless loop, so that a test can start and stop it.
def serve(port: int, lab: Lab) -> ThreadingHTTPServer:
    """Return a server that listens on this computer only."""
    # A new class per server, so that two labs never share a state.
    handler = type("LabHandler", (Handler,), {"lab": lab})
    # 127.0.0.1 keeps the lab invisible for the network.
    return LocalServer(("127.0.0.1", port), handler)


# Runs in a thread that ends with the program.
def pump(lab: Lab, stop: threading.Event) -> None:
    """Tick until somebody sets the event."""
    # wait() returns True as soon as the event is set.
    while not stop.wait(0.4):
        # Relay, then one message.
        lab.tick()
