"""Check the web lab from the outside, as a browser and as an attacker would use it.

What it does: starts the real server on a free port and sends real requests; time is moved by hand.
Who calls it: pytest, on every push.
What it returns: nothing; a failed assertion names the address and the status.

    test -> HTTP -> Handler -> Lab (with a clock of the test) -> JSON -> assert
"""

# Keeps the type hints as text, so they cost nothing when the program starts.
from __future__ import annotations

# The server answers in JSON.
import json

# The server needs its own thread.
import threading

# The fixture cleans up after the test.
from collections.abc import Iterator

# A client that lets a test send a wrong Host header.
from http.client import HTTPConnection

# One value type for every answer.
from typing import Any

# The test runner.
import pytest

# The module under test.
from archlab.server import Lab, serve


# Everything a test needs to talk to one server.
class Client:
    """A server, its lab and a clock that only moves when the test says so."""

    # Each test has its own server.
    def __init__(self) -> None:
        """Start on a free port."""
        # Seconds, moved by the test.
        self.now = 0.0
        # The lab reads the time from here.
        self.lab = Lab(clock=lambda: self.now)
        # Port 0 means: any free port.
        self.server = serve(0, self.lab)
        # The port that the system chose.
        self.port = int(self.server.server_address[1])
        # Requests are answered beside the test.
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    # One request, one answer.
    def call(self, method: str, path: str, body: object = None, **headers: str) -> tuple[int, Any]:
        """Send a request and return status and content."""
        # A new connection each time, as simple as possible.
        connection = HTTPConnection("127.0.0.1", self.port, timeout=5)
        # Underscores become hyphens, as in real header names.
        names = {name.replace("_", "-"): value for name, value in headers.items()}
        # Only POST has a body.
        data = None if body is None else body if isinstance(body, bytes) else json.dumps(body).encode()
        # A test can replace the type.
        kind = {"Content-Type": "application/json"} if data is not None else {}
        # Send the request now.
        connection.request(method, path, data, {**kind, **names})
        # Wait for the answer.
        answer = connection.getresponse()
        # Read it completely, so that the connection can close.
        content = answer.read()
        # No open connection is left behind.
        connection.close()
        # Files stay text; everything else is JSON.
        is_json = answer.headers["Content-Type"].startswith("application/json")
        # Status first, as in HTTP.
        return answer.status, json.loads(content) if is_json else content.decode()

    # The most common request.
    def buy(self, key: str = "key-00000001", amount: int = 2500) -> tuple[int, Any]:
        """Place one order."""
        # The key goes into the header.
        return self.call("POST", "/api/orders", {"amount": amount}, Idempotency_Key=key)


# Started and stopped around each test.
@pytest.fixture
def client() -> Iterator[Client]:
    """Return a client with its own server."""
    # Start the server.
    client = Client()
    # The test runs here.
    yield client
    # Stop the loop.
    client.server.shutdown()
    # Free the port.
    client.server.server_close()


# The ordinary day.
def test_an_order_is_accepted_and_paid(client: Client) -> None:
    """One order, one tick, one charge."""
    # 202: accepted, not yet paid.
    assert client.buy() == (202, {"order": 1})
    # Relay and worker.
    client.lab.tick()
    # The state in one answer.
    state = client.call("GET", "/api/state")[1]
    # All three numbers agree.
    assert (state["orders"], state["paid"], state["charges"]) == (1, 1, 1)


# The browser repeats, the shop does not.
def test_a_repeated_request_gives_the_same_order(client: Client) -> None:
    """The same key twice is one order; another amount is a conflict."""
    # The same answer both times.
    assert client.buy() == client.buy()
    # 409: the key is taken.
    assert client.buy(amount=1)[0] == 409


# The whole story of a lost zone, without waiting.
def test_a_lost_zone_costs_nine_seconds_and_no_order(client: Client) -> None:
    """Orders get 503 during the promotion and work after it, with the same key."""
    # Zone 1 holds the primary.
    client.call("POST", "/api/faults", {"name": "zone", "on": True})
    # Nobody can write now.
    assert client.buy()[0] == 503
    # The page can show it.
    assert client.call("GET", "/api/state")[1]["primary"] == 0
    # Just before the end of the promotion.
    client.now = 8.9
    # Still no primary.
    assert client.buy()[0] == 503
    # The standby is ready.
    client.now = 9.0
    # The same key gives the first order.
    assert client.buy() == (202, {"order": 1})
    # The primary moved.
    assert client.call("GET", "/api/state")[1]["primary"] == 2
    # Zone 1 comes back.
    client.call("POST", "/api/faults", {"name": "zone", "on": False})
    # And is lost again.
    client.call("POST", "/api/faults", {"name": "zone", "on": True})
    # Only the standby was there, so the customer sees nothing.
    assert client.buy("key-00000002")[0] == 202


# Queue and worker are behind the customer.
def test_the_customer_does_not_notice_a_missing_queue_or_worker(client: Client) -> None:
    """Orders are accepted, wait in the right place, and are paid later."""
    # The queue goes first.
    client.call("POST", "/api/faults", {"name": "queue", "on": True})
    # Accepted all the same.
    assert client.buy()[0] == 202
    # The relay tries and fails.
    client.lab.tick()
    # The message is still in the database.
    assert client.call("GET", "/api/state")[1]["outbox"] == 1
    # The worker stops as well.
    client.call("POST", "/api/faults", {"name": "worker", "on": True})
    # The queue is back.
    client.call("POST", "/api/faults", {"name": "queue", "on": False})
    # The message moves one step.
    client.lab.tick()
    # Now it waits in the queue.
    assert client.call("GET", "/api/state")[1]["queue"] == 1
    # The worker is back.
    client.call("POST", "/api/faults", {"name": "worker", "on": False})
    # One tick is enough.
    client.lab.tick()
    # Nothing was lost.
    assert client.call("GET", "/api/state")[1]["paid"] == 1


# The worker dies in the worst moment.
def test_a_dead_worker_does_not_cause_a_second_charge(client: Client) -> None:
    """The message comes back after the lock, and the provider knows the key."""
    # The next worker will die.
    client.call("POST", "/api/faults", {"name": "crash"})
    # One order comes in.
    client.buy()
    # The worker charges and dies.
    client.lab.tick()
    # Money moved, order still open.
    state = client.call("GET", "/api/state")[1]
    # One charge, no paid order, one death.
    assert (state["charges"], state["paid"], state["deaths"]) == (1, 0, 1)
    # The lock ends.
    client.now = 3.0
    # A new worker takes over.
    client.lab.tick()
    # Still one charge.
    state = client.call("GET", "/api/state")[1]
    # The order is paid once.
    assert (state["charges"], state["paid"]) == (1, 1)


# A person must be able to finish the story.
def test_refused_payments_become_dead_letters_and_can_be_sent_again(client: Client) -> None:
    """Ten attempts, one dead letter, one repair, one charge."""
    # The provider refuses.
    client.call("POST", "/api/faults", {"name": "payment", "on": True})
    # One order comes in.
    client.buy()
    # The default limit of the queue.
    for _ in range(10):
        # One attempt each.
        client.lab.tick()
    # Order 1 waits for a person.
    assert client.call("GET", "/api/state")[1]["dead"] == ["1"]
    # The provider is repaired.
    client.call("POST", "/api/faults", {"name": "payment", "on": False})
    # The button sends one message.
    assert client.call("POST", "/api/redrive", {}) == (200, {"sent": 1})
    # The worker gets it.
    client.lab.tick()
    # Paid at last.
    assert client.call("GET", "/api/state")[1]["paid"] == 1


# Everything that a client can do wrong.
@pytest.mark.parametrize(
    # The arguments of the test.
    ("path", "body", "headers", "status"),
    # One wrong request per line, with the reason above it.
    [
        # No key: a repetition would be a second purchase.
        ("/api/orders", {"amount": 1}, {}, 400),
        # A negative amount would pay the customer.
        ("/api/orders", {"amount": -1}, {"Idempotency_Key": "key-00000001"}, 400),
        # True counts as 1 in Python.
        ("/api/orders", {"amount": True}, {"Idempotency_Key": "key-00000001"}, 400),
        # Text is not a number.
        ("/api/orders", {"amount": "1"}, {"Idempotency_Key": "key-00000001"}, 400),
        # Not an object at all.
        ("/api/orders", [1], {"Idempotency_Key": "key-00000001"}, 400),
        # Broken JSON text.
        ("/api/orders", b"{", {"Idempotency_Key": "key-00000001"}, 400),
        # The type that a form on another site would send.
        ("/api/orders", {"amount": 1}, {"Content_Type": "text/plain"}, 400),
        # Too large to be an order.
        ("/api/orders", {"amount": 1, "x": "x" * 1000}, {"Idempotency_Key": "key-00000001"}, 400),
        # An unknown switch.
        ("/api/faults", {"name": "disk", "on": True}, {}, 400),
        # A list cannot be a name.
        ("/api/faults", {"name": [], "on": True}, {}, 400),
        # An unknown address.
        ("/api/nothing", {}, {}, 404),
        # Another site that points its name to this computer.
        ("/api/orders", {"amount": 1}, {"Host": "example.com"}, 403),
    ],
)
# Each line of the list is one run.
def test_bad_requests_are_refused(client: Client, path: str, body: Any, headers: dict[str, str], status: int) -> None:
    """A wrong request is refused with a sentence and changes nothing."""
    # Send the wrong request.
    answer = client.call("POST", path, body, **headers)
    # The status and a sentence.
    assert answer[0] == status and answer[1]["error"]
    # No order was created.
    assert client.call("GET", "/api/state")[1]["orders"] == 0


# Two labs on one port would mix their orders.
def test_a_taken_port_is_refused(client: Client) -> None:
    """The second server on the same port fails at once."""
    # The error of the system differs, but its class does not.
    with pytest.raises(OSError):
        # The port of the first server.
        serve(client.port, Lab())


# The page is part of the package.
def test_the_page_and_its_files_are_served(client: Client) -> None:
    """The three files arrive; a path outside the folder does not."""
    # The page names the lab.
    assert "Break the shop" in client.call("GET", "/")[1]
    # Behaviour and colours.
    assert client.call("GET", "/app.js")[0] == client.call("GET", "/style.css")[0] == 200
    # The classic attempt to leave the folder.
    assert client.call("GET", "/../server.py")[0] == 404
    # Strangers do not even see the page.
    assert client.call("GET", "/", Host="example.com")[0] == 403
