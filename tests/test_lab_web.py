"""Check the web lab: one order per key, one charge per order, and no order without its message.

What it does: runs the experiments and the edge cases between two steps.
Who calls it: pytest, on every push.
What it returns: nothing; a failed assertion names the broken promise.

    place -> relay -> work -> charges == orders?
"""

# The test runner.
import pytest

# The module under test.
from archlab import lab_web, zones

# The queue with the switch.
from archlab.standins import MemoryQueue


# Most tests start in the same way.
@pytest.fixture
def shop() -> lab_web.Shop:
    """Return an empty shop with a healthy queue."""
    # The defaults of the lab.
    return lab_web.Shop(MemoryQueue(), lab_web.Payments())


# The customer clicks twice, or the answer gets lost.
def test_the_same_key_gives_the_same_order(shop: lab_web.Shop) -> None:
    """A repeated request creates nothing new."""
    # The same number both times.
    assert shop.place("key-1", 500) == shop.place("key-1", 500)
    # One message only.
    assert shop.relay() == 1


# A key that means two things would hide a bug of the client.
def test_a_key_cannot_be_used_for_another_amount(shop: lab_web.Shop) -> None:
    """The second purchase under an old key is refused."""
    # The first use.
    shop.place("key-1", 500)
    # The error becomes status 409 in the server.
    with pytest.raises(lab_web.KeyReused):
        # The same key, another price.
        shop.place("key-1", 900)


# The dangerous moment: money has moved, and nobody wrote it down.
def test_a_worker_that_dies_after_the_charge_does_not_charge_twice() -> None:
    """The key of the order makes the second attempt harmless; a key per attempt does not."""
    # Every tenth of 200 orders kills a worker.
    assert lab_web.crash_after_charge(stable_key=True) == {"charges": 200, "paid": 200}
    # The same deaths with the refused design cost twenty customers their money.
    assert lab_web.crash_after_charge(stable_key=False) == {"charges": 220, "paid": 200}


# One bad order must not stop the shop.
def test_the_limit_of_deliveries_frees_the_orders_behind_the_poison() -> None:
    """Without a limit nine orders are paid; with a limit of ten, ninety-nine."""
    # A thousand attempts, and most of them wasted on one order.
    assert lab_web.poison(None)["paid"] == 9
    # Ten attempts for the poison and one for each of the others.
    assert lab_web.poison(10) == {"paid": 99, "dead_letters": 1, "deliveries": 109}


# The outage of the queue must stay invisible for the customer.
def test_the_outbox_keeps_orders_that_a_direct_message_loses() -> None:
    """Sixty orders are never paid when the message leaves after the transaction."""
    # The refused design.
    assert lab_web.queue_down(outbox=False)["never_paid"] == 60
    # The chosen design: nobody sees an error, and nothing is lost.
    assert lab_web.queue_down(outbox=True) == {"orders": 200, "customer_errors": 0, "never_paid": 0}


# The relay can die between sending and marking.
def test_a_message_that_is_sent_twice_is_paid_once(shop: lab_web.Shop) -> None:
    """At-least-once delivery is safe, because the charge has a key."""
    # One order comes in.
    shop.place("key-1", 500)
    # The message leaves.
    shop.relay()
    # The mark was never written, as after a crash.
    shop.sql.execute("UPDATE outbox SET sent = 0")
    # The same message leaves again.
    assert shop.relay() == 1
    # The worker handles both.
    while shop.work() is not None:
        # The work happens in the condition above.
        continue
    # One order, one charge.
    assert (len(shop.payments.charges), shop.paid()) == (1, 1)


# After the repair, a dead letter is an ordinary message again.
def test_a_repaired_order_can_be_sent_again() -> None:
    """Redrive gives a dead letter a fresh count."""
    # A limit of two keeps the test short.
    queue = MemoryQueue(max_deliveries=2)
    # The provider refuses order 1.
    payments = lab_web.Payments()
    # Known before the order exists.
    payments.broken.add("1")
    # The shop between them.
    shop = lab_web.Shop(queue, payments)
    # The order that will fail.
    shop.place("key-1", 500)
    # Its message leaves the database.
    shop.relay()
    # Two attempts, then the end.
    while shop.work() is not None:
        # The work happens in the condition above.
        continue
    # A person has work now.
    assert queue.dead_letters() == ["1"]
    # The provider is repaired.
    payments.broken.clear()
    # One message goes back.
    assert queue.redrive() == 1
    # This time it is paid.
    shop.work()
    # The order is complete.
    assert shop.paid() == 1


# The most expensive mistake of the diagram with three zones.
def test_more_zones_for_the_app_do_not_help_when_the_database_has_one() -> None:
    """The outage has the same length until the database has a standby."""
    # One row per design.
    alone, wide, safe = zones.compare()
    # Three zones and not one request saved.
    assert wide["failed_zone_1"] == alone["failed_zone_1"] == 3000
    # The standby turns 300 seconds into 90.
    assert safe["failed_zone_1"] == 900
    # Another zone can fail too, and then only the wide designs notice.
    assert (alone["failed_zone_2"], wide["failed_zone_2"]) == (0, 100)


# The retry does not remove the outage; it changes who carries it.
def test_a_retry_with_the_same_key_turns_failures_into_waiting() -> None:
    """Nobody is lost, and the longest wait is the time of the promotion."""
    # The design with a standby.
    safe = zones.compare()[2]
    # No failure, ninety seconds of waiting.
    assert (safe["failed_with_retry"], safe["longest_wait_with_retry"]) == (0, 90)
