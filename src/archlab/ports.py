"""Say what the labs need from a cloud, without naming a cloud.

What it does: defines the two ports, object store and queue, and the errors they may raise.
Who calls it: every lab; standins.py, aws.py and azure.py fill the ports in.
What it returns: types only, so nothing here can fail while running.

    lab -> ObjectStore / Queue (this file) <- MemoryStore, S3Store, BlobStore
                                           <- MemoryQueue, SqsQueue, StorageQueue
"""

# Keeps the type hints as text, so they cost nothing when the program starts.
from __future__ import annotations

# A frozen record cannot be changed by the consumer that receives it.
from dataclasses import dataclass

# A Protocol lets an adapter fit the port without importing or inheriting from it.
from typing import Protocol


# One error for "the service does not answer", whichever cloud it came from.
class ServiceDown(RuntimeError):
    """The service does not answer now; trying again later may work."""


# The consumer needs more than the text: it must be able to give the message back.
@dataclass(frozen=True)
class Message:
    """One delivery of a message; the same message can be delivered more than once."""

    # The business content; here always the identifier of an order.
    body: str
    # Proof that this consumer holds the message now; a later delivery gets another one.
    receipt: str
    # How many times it was handed out, this time included; a high number suggests poison.
    deliveries: int


# Files are enough for a lakehouse, provided that creation can be made conditional.
class ObjectStore(Protocol):
    """Files by name: ADLS Gen2 or Blob Storage on Azure, S3 on AWS."""

    # The ordinary write: the last writer wins without any warning.
    def put(self, key: str, data: bytes) -> None:
        """Write an object and replace the old one."""

    # The one operation that makes a commit safe between two writers.
    def put_if_absent(self, key: str, data: bytes) -> bool:
        """Write only when the key is free; False means that somebody was first."""

    # A missing key raises KeyError in every adapter, so the labs see one behaviour.
    def get(self, key: str) -> bytes:
        """Read an object, or raise KeyError."""

    # Sorted names matter: the table log is read in this order.
    def keys(self, prefix: str) -> list[str]:
        """List the names under a prefix, sorted."""

    # Needed to prove that personal data really left the storage.
    def delete(self, key: str) -> None:
        """Remove an object; a missing one is not an error."""


# The queue lends messages; it does not give them away until the work is confirmed.
class Queue(Protocol):
    """Work to do later: Service Bus on Azure, SQS on AWS."""

    # The sender does not learn whether a message was sent twice.
    def send(self, body: str) -> None:
        """Store a message, or raise ServiceDown."""

    # Peek-lock on Service Bus and visibility timeout on SQS are the same idea.
    def receive(self) -> Message | None:
        """Lend the next message to this consumer, or return None when none is ready."""

    # Only after this call is the message gone for good.
    def complete(self, message: Message) -> None:
        """Confirm the work, so that the message is never delivered again."""

    # A failure gives the message back; the queue counts the attempt.
    def abandon(self, message: Message) -> None:
        """Give the message back for another attempt."""

    # Poison messages wait here for a person instead of blocking the others.
    def dead_letters(self) -> list[str]:
        """Return the messages that failed too many times."""
