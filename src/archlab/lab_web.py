"""Lab 3, web application: an order is accepted once and charged once, whatever breaks.

What it does: keeps orders in a relational database, hands the slow part to a queue, and pays in a worker.
Who calls it: server.py for the page, demo.py and tests/test_lab_web.py for the experiments.
What it returns: `Shop` with its steps as methods, and one function per experiment.

    place() -> [orders + outbox in one transaction] -> relay() -> queue -> work() -> payment provider
       ^ same key: same order                                        |
                                                 fails ten times: dead letter
"""

# Keeps the type hints as text, so they cost nothing when the program starts.
from __future__ import annotations

# A real relational database that comes with Python; on the clouds it is PostgreSQL.
import sqlite3

# The page uses several threads, and the database connection is shared by them.
from threading import RLock

# The queue is a port, so the same shop runs on SQS or Queue Storage.
from archlab.ports import Message, Queue, ServiceDown

# The experiments need the switches of the stand-in.
from archlab.standins import MemoryQueue

# Orders and messages live in one database, because one transaction must hold both.
SCHEMA = """
CREATE TABLE orders (id INTEGER PRIMARY KEY, key TEXT NOT NULL UNIQUE, amount INTEGER NOT NULL, paid INTEGER NOT NULL);
CREATE TABLE outbox (id INTEGER PRIMARY KEY, order_id TEXT NOT NULL, sent INTEGER NOT NULL);
"""


# A key names one purchase; using it for another one is a mistake of the client.
class KeyReused(ValueError):
    """The idempotency key belongs to an order with another amount."""


# The provider says no every time: trying again cannot help.
class Refused(RuntimeError):
    """The payment provider cannot process this order."""


# The experiments raise it between two steps, where a crash hurts most.
class WorkerDied(RuntimeError):
    """The worker disappeared before it confirmed its message."""


# Real providers offer the same promise under the name "idempotency key".
class Payments:
    """A payment provider that charges once per key."""

    # The provider is outside our system, so it has its own memory.
    def __init__(self) -> None:
        """Start without charges."""
        # The key decides whether a request is new.
        self.charges: dict[str, int] = {}
        # Orders that the provider can never process.
        self.broken: set[str] = set()

    # The answer for a repeated key is the answer of the first time.
    def charge(self, key: str, order: str, amount: int) -> None:
        """Charge an amount once per key, or raise Refused."""
        # A poison order fails in the same way each time.
        if order in self.broken:
            # The worker must give the message back.
            raise Refused(order)
        # setdefault keeps the first charge and ignores the repetition.
        self.charges.setdefault(key, amount)


# The whole application, with each step apart so that a failure can fall between two.
class Shop:
    """Orders with an outbox, a relay and a worker."""

    # Both services come from outside, so an experiment can break them.
    def __init__(self, queue: Queue, payments: Payments) -> None:
        """Create an empty shop."""
        # The queue may be down while the shop is open.
        self.queue = queue
        # The provider may be slow while the shop is open.
        self.payments = payments
        # The server uses the connection from many threads, protected by the lock below.
        self.sql = sqlite3.connect(":memory:", check_same_thread=False)
        # One statement per table.
        self.sql.executescript(SCHEMA)
        # SQLite allows one transaction per connection.
        self.lock = RLock()

    # The customer waits for this step only.
    def place(self, key: str, amount: int, outbox: bool = True) -> int:
        """Accept an order once per key and return its number."""
        # `with self.sql` commits at the end, or undoes everything after an error.
        with self.lock, self.sql:
            # The same key means: the client did not get our answer and asks again.
            known = self.sql.execute("SELECT id, amount FROM orders WHERE key = ?", (key,)).fetchone()
            # A repeated request must not create a second order.
            if known:
                # Another amount under the same key would hide a mistake.
                if known[1] != amount:
                    # The server answers 409, so the client can correct it.
                    raise KeyReused(key)
                # The same answer as the first time.
                return int(known[0])
            # A new order starts unpaid.
            new = self.sql.execute("INSERT INTO orders (key, amount, paid) VALUES (?, ?, 0)", (key, amount))
            # SQLite chose the number.
            order = int(new.lastrowid or 0)
            # The chosen design writes the message in the same transaction as the order.
            if outbox:
                # Either both rows exist or neither does.
                self.sql.execute("INSERT INTO outbox (order_id, sent) VALUES (?, 0)", (str(order),))
        # The refused design sends after the transaction, so a failure here loses the message.
        if not outbox:
            # An exception leaves an order that nobody will ever charge.
            self.queue.send(str(order))
        # The customer can go; the payment follows.
        return order

    # Runs again and again; a queue that is down only delays it.
    def relay(self) -> int:
        """Send waiting messages from the outbox to the queue and return how many went out."""
        # The number tells the experiments when the outbox is empty.
        sent = 0
        # One relay at a time keeps the order of the messages.
        with self.lock:
            # The oldest message goes first.
            waiting = self.sql.execute("SELECT id, order_id FROM outbox WHERE sent = 0 ORDER BY id").fetchall()
            # One by one, because each may fail.
            for row, order in waiting:
                # The queue may be down.
                try:
                    # A crash after this line sends the message twice, never zero times.
                    self.queue.send(order)
                # The rest waits safely in the database.
                except ServiceDown:
                    # The next run starts at the same message.
                    break
                # Marked only after the queue has it.
                with self.sql:
                    # The row stays as evidence; a clean-up job may delete it later.
                    self.sql.execute("UPDATE outbox SET sent = 1 WHERE id = ?", (row,))
                # One more is out.
                sent += 1
        # Zero means empty outbox or silent queue.
        return sent

    # Everything the worker does to one message, with the dangerous moment marked.
    def work(self, dies: bool = False, stable_key: bool = True) -> Message | None:
        """Pay one order and return its message; None means that no work was ready."""
        # The message is lent to us from here.
        message = self.queue.receive()
        # Nothing to do now.
        if message is None:
            # The caller decides how long to wait.
            return None
        # The database knows the amount; the message carries only the number.
        with self.lock:
            # A message always follows its order, because both came from one transaction.
            key, amount = self.sql.execute("SELECT key, amount FROM orders WHERE id = ?", (message.body,)).fetchone()
        # The provider can refuse.
        try:
            # The refused design invents a key per attempt, so the provider sees new purchases.
            self.payments.charge(key if stable_key else f"attempt-{message.receipt}", message.body, amount)
        # A failure that repeats must end in the dead letters, not in a loop.
        except Refused:
            # The queue counts and decides.
            self.queue.abandon(message)
            # The message was handled, although not paid.
            return message
        # The money has moved and nobody has written it down yet.
        if dies:
            # The queue will lend the message to somebody else.
            raise WorkerDied(message.body)
        # Paying twice changes nothing here.
        with self.lock, self.sql:
            # The customer sees "paid" from now on.
            self.sql.execute("UPDATE orders SET paid = 1 WHERE id = ?", (message.body,))
        # Last of all, because everything before may be repeated.
        self.queue.complete(message)
        # The order is paid.
        return message

    # The page and the experiments count in the same way.
    def paid(self) -> int:
        """Return the number of paid orders."""
        # The lock keeps this read out of the middle of a transaction.
        with self.lock:
            # Zero when there is no order.
            return int(self.sql.execute("SELECT COUNT(*) FROM orders WHERE paid = 1").fetchone()[0])


# Experiment 1: the worker dies after the charge, on every tenth order.
def crash_after_charge(stable_key: bool, orders: int = 200) -> dict[str, int]:
    """Return the charges and the paid orders when the worker dies again and again."""
    # A queue with the default limit.
    queue = MemoryQueue()
    # The provider keeps its own list of charges.
    payments = Payments()
    # The shop that uses both.
    shop = Shop(queue, payments)
    # All orders arrive first, so that the count is simple.
    for number in range(orders):
        # Each customer has a key.
        shop.place(f"key-{number}", 1000)
    # All messages go to the queue.
    shop.relay()
    # Orders that already killed a worker once.
    killed: set[str] = set()
    # The loop ends when the queue is empty.
    while queue.waiting:
        # The next order in line.
        order = queue.waiting[0][0]
        # Every tenth order kills its first worker.
        dies = int(order) % 10 == 0 and order not in killed
        # The death is part of the plan.
        try:
            # Charge, and maybe die.
            shop.work(dies, stable_key)
        # A new worker starts.
        except WorkerDied:
            # This order kills only once.
            killed.add(order)
            # The loan ends and the message comes back.
            queue.expire_locks()
    # Both numbers should be equal to the number of orders.
    return {"charges": len(payments.charges), "paid": shop.paid()}


# Experiment 2: one order of a hundred can never be paid.
def poison(limit: int | None, orders: int = 100, attempts: int = 1000) -> dict[str, int]:
    """Return what gets done in a fixed number of attempts, with and without a limit."""
    # None means: try for ever.
    queue = MemoryQueue(limit)
    # The provider that will refuse one order.
    payments = Payments()
    # The shop that uses both.
    shop = Shop(queue, payments)
    # All orders arrive first.
    for number in range(orders):
        # Each customer has a key.
        shop.place(f"key-{number}", 1000)
    # Order 10 is the poison; ninety good orders wait behind it.
    payments.broken.add("10")
    # All messages go to the queue.
    shop.relay()
    # A fixed amount of work, or the first case would never end.
    for _ in range(attempts):
        # An empty queue ends the shift.
        if shop.work() is None:
            # All that could be done is done.
            break
    # Three numbers: useful work, work for a person, and total effort.
    return {"paid": shop.paid(), "dead_letters": len(queue.dead), "deliveries": queue.delivered}


# Experiment 3: the queue is down while customers buy.
def queue_down(outbox: bool, orders: int = 200) -> dict[str, int]:
    """Return the orders that were accepted and never paid, with and without an outbox."""
    # A queue with a switch.
    queue = MemoryQueue()
    # The shop, with a provider that works.
    shop = Shop(queue, Payments())
    # Customers who saw an error although their order was saved.
    errors = 0
    # One purchase after the other.
    for number in range(orders):
        # Down for 60 of the 200 purchases.
        queue.down = 70 <= number < 130
        # The refused design lets the failure reach the customer.
        try:
            # The order is saved in both designs.
            shop.place(f"key-{number}", 1000, outbox)
        # The order exists, the message does not.
        except ServiceDown:
            # The customer does not know whether the purchase counts.
            errors += 1
        # The relay runs all the time, also during the outage.
        shop.relay()
    # The worker finishes everything that reached the queue.
    while shop.work() is not None:
        # The work happens in the condition above.
        continue
    # A shop with 200 orders should have 200 payments.
    return {"orders": orders, "customer_errors": errors, "never_paid": orders - shop.paid()}
