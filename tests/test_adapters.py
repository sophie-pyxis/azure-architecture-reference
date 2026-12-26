"""Hold every adapter to the same contract: memory, AWS protocol and Azure protocol.

What it does: runs the same tests on three object stores and three queues.
Who calls it: pytest; the Azure cases run only when Azurite is installed.
What it returns: nothing; a failure means that the labs would not behave like this on that service.

    one test -> MemoryStore | S3Store on moto | BlobStore on Azurite -> same answer
"""

# Keeps the type hints as text, so they cost nothing when the program starts.
from __future__ import annotations

# Names that are unique, because one emulator serves all tests.
import itertools

# A fixture that needs another fixture only sometimes.
import pytest

# The experiments are the best proof that a store is good enough.
from archlab import lab_data

# The contract under test.
from archlab.ports import ObjectStore, Queue

# The default implementation.
from archlab.standins import MemoryQueue, MemoryStore

# Every test gets a new container and a new queue.
names = (f"lab{number}" for number in itertools.count())


# The reader sees the service in the name of the test.
@pytest.fixture(params=["memory", "aws", "azure"])
def store(request: pytest.FixtureRequest) -> ObjectStore:
    """Return an empty object store of each kind."""
    # Nothing to start.
    if request.param == "memory":
        # A plain dictionary.
        return MemoryStore()
    # The AWS protocol.
    if request.param == "aws":
        # Imported late, because the package is optional.
        from archlab.aws import S3Store

        # The emulator starts when the first test asks for it.
        return S3Store(request.getfixturevalue("moto_url"), next(names))
    # Imported late, because the package is optional.
    from archlab.azure import BlobStore

    # Skips here when Azurite is missing.
    emulator = request.getfixturevalue("azurite")
    # A new container.
    return BlobStore(emulator.blob, emulator.key, next(names))


# The same three kinds for messages.
@pytest.fixture(params=["memory", "aws", "azure"])
def queue(request: pytest.FixtureRequest) -> Queue:
    """Return an empty queue of each kind that buries a message after three deliveries."""
    # Nothing to start.
    if request.param == "memory":
        # A limit of three keeps the tests short.
        return MemoryQueue(max_deliveries=3)
    # The AWS protocol.
    if request.param == "aws":
        # Imported late, because the package is optional.
        from archlab.aws import SqsQueue

        # The same limit.
        return SqsQueue(request.getfixturevalue("moto_url"), next(names), max_deliveries=3)
    # Imported late, because the package is optional.
    from archlab.azure import StorageQueue

    # Skips here when Azurite is missing.
    emulator = request.getfixturevalue("azurite")
    # The same limit, applied by our own code.
    return StorageQueue(emulator.queue, emulator.key, next(names), max_deliveries=3)


# The ordinary operations, in one story.
def test_a_store_keeps_replaces_lists_and_deletes(store: ObjectStore) -> None:
    """Files behave as the port says."""
    # Two files under one prefix.
    store.put("a/2", b"old")
    # Written in the wrong order on purpose.
    store.put("a/1", b"one")
    # The second write wins without a question.
    store.put("a/2", b"new")
    # Another prefix, which must not appear.
    store.put("b/1", b"other")
    # The content of the second write.
    assert store.get("a/2") == b"new"
    # Sorted by name.
    assert store.keys("a/") == ["a/1", "a/2"]
    # Gone after this.
    store.delete("a/1")
    # A second time must be harmless.
    store.delete("a/1")
    # The missing file is noticed.
    with pytest.raises(KeyError):
        # Every adapter must raise the same error.
        store.get("a/1")


# The operation that carries the whole table format.
def test_only_the_first_conditional_write_wins(store: ObjectStore) -> None:
    """The second writer gets False and the first content stays."""
    # The key is free.
    assert store.put_if_absent("log/0", b"first")
    # Now it is not.
    assert not store.put_if_absent("log/0", b"second")
    # Nothing was overwritten.
    assert store.get("log/0") == b"first"


# The experiment is the real customer of the port.
def test_no_commit_is_lost_on_any_store(store: ObjectStore) -> None:
    """Eight writers with the same starting version give eight commits."""
    # All eight must be in the log.
    assert lab_data.writers(store) == 8


# Atomic visibility must not depend on the stand-in.
def test_a_retry_adds_the_day_once_on_any_store(store: ObjectStore) -> None:
    """The table shows complete days only; the folder does not."""
    # The four numbers of the experiment.
    result = lab_data.crash_and_retry(store)
    # Yesterday during the failure, two days after the retry.
    assert (result["table_rows_during_failure"], result["table_rows_after_retry"]) == (1000, 2000)
    # The design that we refuse shows half a day, then a day and a half.
    assert (result["folder_rows_during_failure"], result["folder_rows_after_retry"]) == (1500, 2500)


# A message is lent, given back, and lent again with a higher count.
def test_an_abandoned_message_comes_back_with_a_higher_count(queue: Queue) -> None:
    """The count of deliveries survives the return."""
    # One message goes in.
    queue.send("7")
    # The first loan.
    first = queue.receive()
    # The body arrives unchanged.
    assert first is not None and (first.body, first.deliveries) == ("7", 1)
    # While it is lent, nobody else gets it.
    assert queue.receive() is None
    # The worker could not do it.
    queue.abandon(first)
    # The second loan.
    second = queue.receive()
    # The same message, one delivery more.
    assert second is not None and (second.body, second.deliveries) == ("7", 2)
    # This time it worked.
    queue.complete(second)
    # The queue is empty for good.
    assert queue.receive() is None


# Poison must leave the queue after the limit, on every service.
def test_poison_goes_to_the_dead_letters_after_three_deliveries(queue: Queue) -> None:
    """The bad message is set aside and the good one is delivered."""
    # The bad one.
    queue.send("poison")
    # The good one.
    queue.send("good")
    # The bodies that a worker completed.
    done = []
    # Until nothing is left.
    while (message := queue.receive()) is not None:
        # The worker cannot process this one.
        if message.body == "poison":
            # Never more than three times.
            assert message.deliveries <= 3
            # Back to the queue.
            queue.abandon(message)
        # Everything else works.
        else:
            # Confirm the good one.
            queue.complete(message)
            # Remember what was done.
            done.append(message.body)
    # The good message did not suffer.
    assert done == ["good"]
    # A person finds the bad one here.
    assert queue.dead_letters() == ["poison"]
