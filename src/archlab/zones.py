"""Lab 3, second half: which design survives the loss of a zone, second by second.

What it does: sends ten requests per second to a web application and switches one zone off for five minutes.
Who calls it: demo.py and tests/test_zones.py; nothing sleeps, because time is only a counter.
What it returns: failed requests and the longest wait, for each design and each lost zone.

    second 60: zone off -> 90: balancer stops using it -> 150: standby is primary -> 360: zone back
"""

# Keeps the type hints as text, so they cost nothing when the program starts.
from __future__ import annotations

# A design is compared, never changed, so it is frozen.
from dataclasses import dataclass

# Ten per second is enough to see thirds of the traffic.
RATE = 10
# The whole experiment lasts ten minutes.
LENGTH = 600
# The zone disappears after one quiet minute.
LOST = 60
# It returns five minutes later.
BACK = 360
# Typical time for Container Apps to stop using a lost zone, by its reliability guide.
EVICT = 30
# The middle of the 60 to 120 seconds that Azure and AWS both state for a database failover.
PROMOTE = 90


# Two decisions make the difference: where the application runs and where the database runs.
@dataclass(frozen=True)
class Design:
    """The places of the application and of its database."""

    # One instance per zone in this list.
    app: tuple[int, ...]
    # Primary first; a second zone is a synchronous standby.
    database: tuple[int, ...]


# In the order in which teams usually spend their money.
DESIGNS = {
    # The cheapest design and the usual start.
    "all in one zone": Design((1,), (1,)),
    # The trap: the diagram shows three zones and the outage is as long as before.
    "app in three zones": Design((1, 2, 3), (1,)),
    # The part that was missing.
    "app in three zones, standby database": Design((1, 2, 3), (1, 2)),
}


# The zone matters: a design can be safe against one zone and not against another.
def available(design: Design, lost: int, second: int, instance: int) -> bool:
    """Say whether a request to one instance works at this second."""
    # Outside the window everything runs.
    if not LOST <= second < BACK:
        # The standby may be primary by now, which the customer cannot see.
        return True
    # The database is in reach if its primary survived, or once a standby took over.
    database = design.database[0] != lost or (len(design.database) > 1 and second >= LOST + PROMOTE)
    # The request needs both parts.
    return database and design.app[instance] != lost


# The balancer notices the loss late, so some requests still go to the dead zone.
def choose(design: Design, lost: int, second: int, number: int) -> int:
    """Return the instance that the balancer picks for a request."""
    # After the health checks failed, only the living instances are left.
    if LOST + EVICT <= second < BACK:
        # The list can be empty when there is only one instance.
        alive = [index for index, zone in enumerate(design.app) if zone != lost]
        # Without another instance the balancer has no better idea.
        return alive[number % len(alive)] if alive else 0
    # In turns, as a simple balancer does.
    return number % len(design.app)


# The clock is a loop, so ten minutes take a few milliseconds.
def run(design: Design, lost: int, retry: bool = False) -> dict[str, int]:
    """Count the customers who got no answer; `retry` lets the client ask again every five seconds."""
    # Customers without an answer, and the longest time that one had to wait.
    failed, longest = 0, 0
    # Each request has a number, which the balancer uses.
    for number in range(RATE * LENGTH):
        # The second in which the customer pressed the button.
        start = number // RATE
        # One attempt, or an attempt every five seconds until the end.
        moments = range(start, LENGTH, 5) if retry else (start,)
        # The first moment that works; a new attempt can land on another instance.
        waits = (
            # The time that this customer has waited so far.
            now - start
            # The balancer gives each attempt the next instance.
            for attempt, now in enumerate(moments)
            # Only an attempt that works ends the wait.
            if available(design, lost, now, choose(design, lost, now, number + attempt))
        )
        # None means that no attempt worked.
        wait = next(waits, None)
        # Count the customer who gave up.
        failed += wait is None
        # Remember the most patient customer.
        longest = max(longest, wait or 0)
    # Both numbers matter: no failure with a long wait is also bad news.
    return {"failed": failed, "longest_wait": longest}


# Zone 1 holds the database primary; zone 2 holds only application instances or the standby.
def compare() -> list[dict[str, str | int]]:
    """Return one row per design with the failed requests for each lost zone."""
    # The retry column belongs to the client, not to the infrastructure.
    return [
        # Two runs without retry and one with it.
        {
            # The name of the design comes first, because it labels the row.
            "design": name,
            # The bad case for every design here.
            "failed_zone_1": run(design, 1)["failed"],
            # The case that makes a wide application worse than a narrow one.
            "failed_zone_2": run(design, 2)["failed"],
            # The same loss of zone 1 when the page asks again with the same key.
            "failed_with_retry": run(design, 1, retry=True)["failed"],
            # What the customer pays for that patience, in seconds.
            "longest_wait_with_retry": run(design, 1, retry=True)["longest_wait"],
        }
        # The order of the dictionary is the order of the story.
        for name, design in DESIGNS.items()
    ]
