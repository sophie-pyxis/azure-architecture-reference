"""Speak the real Blob and Queue Storage protocols, against Azurite on this computer.

What it does: fits both ports to the official Azure libraries for Python.
Who calls it: tests/test_adapters.py, only when Azurite (an npm program) is installed.
What it returns: BlobStore and StorageQueue; the Service Bus emulator needs Docker, so it is not used.

    lab -> BlobStore / StorageQueue -> azure-storage-* -> HTTP -> Azurite on 127.0.0.1
"""

# Keeps the type hints as text, so they cost nothing when the program starts.
from __future__ import annotations

# The two errors that mean "somebody was first" and "it is not there".
from azure.core.exceptions import ResourceExistsError, ResourceNotFoundError

# Blob Storage is the service under ADLS Gen2, without its folders and their permissions.
from azure.storage.blob import ContainerClient

# Queue Storage is the simple queue of a storage account; it is not Service Bus.
from azure.storage.queue import QueueClient

# The same gate as on the AWS side: only this computer.
from archlab.isolation import local

# The shape of a delivery is the same for all queues.
from archlab.ports import Message

# The name of the account that the tests ask Azurite to create.
ACCOUNT = "archlab"


# Name and key travel together, so a client cannot be built with half of them.
def credential(key: str) -> dict[str, str]:
    """Return the credential of the invented account; on Azure a managed identity replaces it."""
    # The key is invented by the test on each run, so there is no secret to keep.
    return {"account_name": ACCOUNT, "account_key": key}


# A container on Azure is what S3 calls a bucket.
class BlobStore:
    """The object store port on Blob Storage."""

    # The container is created here, because an emulator starts empty.
    def __init__(self, endpoint: str, key: str, container: str) -> None:
        """Connect and create the container."""
        # The account is part of the path here, and part of the host name on Azure.
        address = f"{local(endpoint)}/{ACCOUNT}"
        # One client per container, because every call here stays inside it.
        self.blobs = ContainerClient(address, container, credential=credential(key))
        # Names are unique inside the account, not across all accounts as on S3.
        self.blobs.create_container()

    # overwrite=True has to be said aloud: this library refuses by default.
    def put(self, key: str, data: bytes) -> None:
        """Write an object and replace the old one."""
        # The next read sees this write: Blob Storage is strongly consistent.
        self.blobs.upload_blob(key, data, overwrite=True)

    # Without overwrite the library sends If-None-Match: *, the same header as on S3.
    def put_if_absent(self, key: str, data: bytes) -> bool:
        """Write only when the key is free."""
        # The refusal arrives as an exception.
        try:
            # The service checks and writes in one step.
            self.blobs.upload_blob(key, data, overwrite=False)
        # Somebody was first.
        except ResourceExistsError:
            # The caller reads again and tries the next version.
            return False
        # The blob is ours.
        return True

    # The port promises KeyError, so the Azure error is translated.
    def get(self, key: str) -> bytes:
        """Read an object, or raise KeyError."""
        # A missing blob arrives as an exception too.
        try:
            # readall() joins the pieces of a long download.
            return bytes(self.blobs.download_blob(key).readall())
        # The container exists, so this can only mean the blob.
        except ResourceNotFoundError as error:
            # The original error stays attached for the person who debugs.
            raise KeyError(key) from error

    # The library follows the pages by itself.
    def keys(self, prefix: str) -> list[str]:
        """List the names under a prefix, sorted."""
        # Only the names are needed; the properties would cost memory.
        return list(self.blobs.list_blob_names(name_starts_with=prefix))

    # The port accepts a missing name, but this library does not.
    def delete(self, key: str) -> None:
        """Remove an object; a missing one is not an error."""
        # Asking first would leave a gap for another writer.
        try:
            # With soft delete on, Azure keeps a copy for some days.
            self.blobs.delete_blob(key)
        # The goal is reached already.
        except ResourceNotFoundError:
            # A repeated clean-up is harmless.
            return


# This service counts deliveries but never acts on them: that part is our code.
class StorageQueue:
    """The queue port on Queue Storage, with dead letters done by the application."""

    # Service Bus would need only the limit; here a second queue is ours to run.
    def __init__(self, endpoint: str, key: str, name: str, max_deliveries: int = 10) -> None:
        """Connect and create the main queue and the poison queue."""
        # The limit lives in the application, so two applications can disagree.
        self.max_deliveries = max_deliveries
        # The account is part of the path here, and part of the host name on Azure.
        address = f"{local(endpoint)}/{ACCOUNT}"
        # The queue where the work arrives.
        self.main = QueueClient(address, name, credential=credential(key))
        # The suffix is the one that Azure Functions uses.
        self.poison = QueueClient(address, f"{name}-poison", credential=credential(key))
        # Both are created the same way.
        for queue in (self.main, self.poison):
            # An emulator starts empty, so the queues do not exist yet.
            queue.create_queue()

    # Queue Storage has no detection of duplicates.
    def send(self, body: str) -> None:
        """Store a message."""
        # The message expires after seven days unless another life is asked for.
        self.main.send_message(body)

    # The rule about poison runs here, before the worker sees the message.
    def receive(self) -> Message | None:
        """Lend one message, and move poison out of the way."""
        # The loop ends with a good message or with an empty queue.
        while (item := self.main.receive_message(visibility_timeout=30)) is not None:
            # Two values identify the loan, so they travel together in the receipt.
            message = Message(item.content, f"{item.id} {item.pop_receipt}", item.dequeue_count or 1)
            # Up to the limit the worker gets it.
            if message.deliveries <= self.max_deliveries:
                # The worker must now complete or abandon it.
                return message
            # Copy first: a crash after this line leaves a duplicate, never a loss.
            self.poison.send_message(message.body)
            # Then remove it from the main queue.
            self.complete(message)
        # Nothing is ready now.
        return None

    # The pop receipt proves that this consumer holds the loan.
    def complete(self, message: Message) -> None:
        """Forget the message for good."""
        # The two values come apart again.
        self.main.delete_message(*message.receipt.split(" "))

    # Ending the loan now makes the message ready again.
    def abandon(self, message: Message) -> None:
        """Give the message back at once."""
        # The two values of the loan, as in complete().
        number, receipt = message.receipt.split(" ")
        # The content is sent again, so the message comes back complete.
        self.main.update_message(number, receipt, visibility_timeout=0, content=message.body)

    # peek reads without lending, which SQS cannot do.
    def dead_letters(self) -> list[str]:
        """Return the messages that failed too many times, 32 at most."""
        # 32 is the largest number that one call may ask for.
        return [str(item.content) for item in self.poison.peek_messages(max_messages=32)]
