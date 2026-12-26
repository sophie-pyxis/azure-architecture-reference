"""Stand in for the cloud inside this process, with switches to break it.

What it does: implements both ports with plain dictionaries; the queue has a `down` switch.
Who calls it: the demo, the web lab and most tests; it is the default because it needs nothing.
What it returns: objects that behave like the ports in ports.py.

    send -> waiting -> receive -> lent -> complete -> gone
               ^                   |
               +---- abandon ------+--> too many deliveries -> dead
"""

# Keeps the type hints as text, so they cost nothing when the program starts.
from __future__ import annotations

# Both ends of a deque are fast; a list would move every item on each receive.
from collections import deque

# Many threads use the web lab at once, so each change must happen alone.
from threading import RLock

# The contract that both classes promise to follow.
from archlab.ports import Message, ServiceDown


# The dictionary plays the storage account; the lock plays its strong consistency.
class MemoryStore:
    """Files in memory with an atomic conditional write."""

    # Each lab gets a new store, so that no experiment sees the files of another.
    def __init__(self) -> None:
        """Start empty."""
        # Bytes, not objects: a reader can never change what was stored.
        self.files: dict[str, bytes] = {}
        # Without it, two threads could both find the same key free.
        self.lock = RLock()

    # Same promise as the port: silent replacement.
    def put(self, key: str, data: bytes) -> None:
        """Write an object and replace the old one."""
        # The same lock as the conditional write, or this one could slip into its middle.
        with self.lock:
            # No question asked: this is the operation that loses work when two writers meet.
            self.files[key] = data

    # The check and the write must be one step, or the race comes back.
    def put_if_absent(self, key: str, data: bytes) -> bool:
        """Write only when the key is free."""
        # Hold the lock over both the question and the write.
        with self.lock:
            # Somebody was first: say so and leave their file alone.
            if key in self.files:
                # The caller decides whether to read again and retry.
                return False
            # The key is free and nobody else can enter now.
            self.files[key] = data
        # The caller owns this version from here on.
        return True

    # KeyError comes from the dictionary itself, as the port promises.
    def get(self, key: str) -> bytes:
        """Read an object, or raise KeyError."""
        # No default value: a missing file must be noticed.
        return self.files[key]

    # list() copies the names first, because another thread may add one meanwhile.
    def keys(self, prefix: str) -> list[str]:
        """List the names under a prefix, sorted."""
        # Both clouds list names in this order, and the table log depends on it.
        return sorted(key for key in list(self.files) if key.startswith(prefix))

    # The port accepts the deletion of something that is not there.
    def delete(self, key: str) -> None:
        """Remove an object; a missing one is not an error."""
        # The default value makes a repeated clean-up harmless.
        self.files.pop(key, None)


# Strict order is the hardest case: sessions on Service Bus and groups on SQS FIFO work so.
class MemoryQueue:
    """A queue in strict order that lends messages and counts deliveries."""

    # Ten is the default maximum delivery count of a Service Bus queue.
    def __init__(self, max_deliveries: int | None = 10) -> None:
        """Start empty; None means that a message may fail for ever."""
        # None exists only to show what happens without a limit.
        self.max_deliveries = max_deliveries
        # Each item is the body and the number of deliveries so far.
        self.waiting: deque[tuple[str, int]] = deque()
        # Messages in the hands of a consumer, by receipt.
        self.lent: dict[str, Message] = {}
        # Kept until a person looks: a dead-letter queue has no automatic clean-up.
        self.dead: list[str] = []
        # The switch that the experiments use to break the queue.
        self.down = False
        # Total deliveries show how much work poison wastes.
        self.delivered = 0
        # The API, the relay and the worker run in different threads.
        self.lock = RLock()

    # Every operation asks first, as a network call would fail first.
    def _check(self) -> None:
        """Raise when the experiment switched the queue off."""
        # The same error type for every outage, so callers need one rule.
        if self.down:
            # The name helps when the message reaches a log.
            raise ServiceDown("queue")

    # The new message goes last, because order is part of the promise.
    def send(self, body: str) -> None:
        """Store a message at the end."""
        # A queue that is down accepts nothing.
        self._check()
        # Zero deliveries so far.
        self.waiting.append((body, 0))

    # Lending instead of removing is what makes a crash survivable.
    def receive(self) -> Message | None:
        """Lend the first message."""
        # A queue that is down lends nothing.
        self._check()
        # Two consumers must never get the same receipt.
        with self.lock:
            # An empty queue is normal, not an error.
            if not self.waiting:
                # The worker sleeps a little and asks again.
                return None
            # The oldest message goes first.
            body, count = self.waiting.popleft()
            # The total doubles as a unique receipt.
            self.delivered += 1
            # This delivery counts, even if the worker dies one moment later.
            message = Message(body, str(self.delivered), count + 1)
            # Remember it, or a dead worker would take the message with it.
            self.lent[message.receipt] = message
        # The worker must now complete or abandon it.
        return message

    # Confirming work is a network call too, so it can fail after the work is done.
    def complete(self, message: Message) -> None:
        """Forget the message for good."""
        # A queue that is down cannot record the end of the work.
        self._check()
        # A second confirmation is harmless.
        self.lent.pop(message.receipt, None)

    # Back to the front, because later messages must not overtake it.
    def abandon(self, message: Message) -> None:
        """Give the message back, or bury it after too many attempts."""
        # The hand-over from lent to waiting must be one step.
        with self.lock:
            # An old receipt must not create a second copy.
            if self.lent.pop(message.receipt, None) is None:
                # The loan had ended and somebody else has the message.
                return
            # The limit turns an endless failure into one message for a person.
            if self.max_deliveries is not None and message.deliveries >= self.max_deliveries:
                # Out of the way of the others.
                self.dead.append(message.body)
            # Under the limit the message deserves another attempt.
            else:
                # The count travels with it; a reset would hide the poison.
                self.waiting.appendleft((message.body, message.deliveries))

    # On the clouds a timer does this; here the experiment decides the moment.
    def expire_locks(self) -> None:
        """Give back everything that dead consumers were holding."""
        # Newest first, so that the oldest ends at the front again.
        for message in reversed(list(self.lent.values())):
            # The same path as a failure: the attempt was counted.
            self.abandon(message)

    # A person calls this after the cause is repaired; doing it earlier only repeats the failure.
    def redrive(self) -> int:
        """Send the dead letters again with a fresh count, and return how many there were."""
        # No message may be in both places, so the move is one step.
        with self.lock:
            # Take all of them before the first one is sent.
            dead, self.dead = self.dead, []
            # They go to the end, because other work has moved on.
            self.waiting.extend((body, 0) for body in dead)
        # The person sees whether the button did something.
        return len(dead)

    # A copy, so a reader cannot empty the evidence by mistake.
    def dead_letters(self) -> list[str]:
        """Return the messages that failed too many times."""
        # The bodies are enough to find the orders.
        return list(self.dead)
