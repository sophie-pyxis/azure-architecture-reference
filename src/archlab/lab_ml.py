"""Lab 2, machine learning: publish a table of scores, and know when a table is not enough.

What it does: scores every customer at night, publishes the result with one pointer, and compares it
with an endpoint that scores on request.
Who calls it: demo.py and tests/test_lab_ml.py.
What it returns: `ScoreTable` for the design, and one function per experiment.

    score all -> scores/7.json -> complete? -> pointer = 7 -> applications read 7
                                     |
                                     +-- no: the pointer stays on 6
"""

# Keeps the type hints as text, so they cost nothing when the program starts.
from __future__ import annotations

# Scores are stored as JSON, so a person can open the file.
import json

# A model is plain data here: a name and two weights.
from dataclasses import dataclass

# The generator gets a fixed seed, so each run gives the same customers.
from random import Random

# The pointer and the scores are files on the same port as in lab 1.
from archlab.ports import ObjectStore

# From this score upwards the customer gets the offer.
CUTOFF = 0.5


# Two facts per customer are enough to show the problem.
@dataclass(frozen=True)
class Customer:
    """What the model knows about one customer."""

    # Purchases of the last month, scaled from 0 to 1.
    habit: float
    # What the customer did today, scaled from 0 to 1.
    today: float


# Weights are visible on purpose: the lab is about delivery, not about training.
@dataclass(frozen=True)
class Model:
    """A linear model with a name."""

    # The name goes into each published table, so a decision can be traced.
    name: str
    # Weight of the habit.
    habit: float
    # Weight of today.
    today: float

    # The same function serves the night job and the endpoint, or they would disagree.
    def score(self, customer: Customer) -> float:
        """Return a score between 0 and 1."""
        # Rounding keeps the file identical on every system.
        return round(self.habit * customer.habit + self.today * customer.today, 6)


# The champion is the model in use.
CHAMPION = Model("champion", 0.6, 0.4)
# This challenger had its weights exchanged by a mistake in the order of the features.
SWAPPED = Model("swapped", 0.4, 0.6)


# The pointer is the only thing that changes when a version goes live.
class ScoreTable:
    """Published scores with a pointer to the version in use."""

    # The store is passed in, so the same code runs on any cloud.
    def __init__(self, store: ObjectStore) -> None:
        """Point to a store."""
        # Versions are never overwritten, only added.
        self.store = store

    # Writing and publishing are two steps, so a bad result can stop between them.
    def write(self, version: int, model: Model, customers: list[Customer], stop_at: int | None = None) -> None:
        """Store the scores of a version; `stop_at` loses the machine after that many customers."""
        # A lost machine leaves a shorter list, not an error in the file.
        scores = [model.score(customer) for customer in customers[:stop_at]]
        # The name of the model travels with its scores.
        self.store.put(f"scores/{version}.json", json.dumps({"model": model.name, "scores": scores}).encode())

    # The check compares with the number of customers, not with the previous file.
    def publish(self, version: int, expected: int) -> bool:
        """Move the pointer if the version is complete; False leaves the old one in use."""
        # Read back what was stored, because that is what the readers will get.
        scores = json.loads(self.store.get(f"scores/{version}.json"))["scores"]
        # Half a table would give the other customers no answer.
        if len(scores) != expected:
            # The old version stays: old answers are better than none.
            return False
        # One small write changes the version for everybody.
        self.store.put("scores/current", str(version).encode())
        # The new version is in use.
        return True

    # Readers follow the pointer on every read, so a rollback reaches them at once.
    def read(self) -> list[float]:
        """Return the scores in use."""
        # The pointer holds only a number.
        version = self.store.get("scores/current").decode()
        # The scores of all customers, in order.
        return [float(score) for score in json.loads(self.store.get(f"scores/{version}.json"))["scores"]]


# The seed is an argument, so a test can try other populations.
def population(count: int, active: float, seed: int = 7) -> tuple[list[Customer], list[Customer]]:
    """Return customers at night and in the morning; a share `active` did something between."""
    # A private generator, because the shared one could be used by other code.
    random = Random(seed)
    # At night nobody has done anything today.
    night = [Customer(random.random(), 0.0) for _ in range(count)]
    # In the morning some have, and the table cannot know.
    morning = [Customer(who.habit, random.random() if random.random() < active else 0.0) for who in night]
    # The same people, some hours apart.
    return night, morning


# Experiment 1: how many decisions would be different with fresh data?
def stale_decisions(active: float, count: int = 10_000) -> int:
    """Count decisions that the night table gets wrong when a share of customers is active."""
    # The same customers at two moments.
    night, morning = population(count, active)
    # Compare the decision, not the score: a small change of score often changes nothing.
    return sum(
        # True counts as one.
        (CHAMPION.score(then) >= CUTOFF) != (CHAMPION.score(now) >= CUTOFF)
        # Each customer is compared with the same customer, later.
        for then, now in zip(night, morning, strict=True)
    )


# Experiment 2: the scoring machines are down from 02:00 to 08:00, when the night job should run.
def outage(reads_per_hour: int = 1000) -> dict[str, int]:
    """Return the answered reads and the oldest answer for a table and for an endpoint."""
    # The hours without scoring; the job of 02:00 is retried when they end.
    down = range(2, 8)
    # The table in use at midnight was made at 02:00 of the day before.
    made_at, oldest, endpoint = 2 - 24, 0, 0
    # One day, hour by hour.
    for hour in range(24):
        # The retry of the night job works as soon as the machines are back.
        if hour == down.stop:
            # From now on the answers are fresh again.
            made_at = hour
        # Age at the end of the hour, which is the worst moment.
        oldest = max(oldest, hour + 1 - made_at)
        # The endpoint answers only while its machines run.
        endpoint += 0 if hour in down else reads_per_hour
    # The table lives in the storage, so it answered all day.
    return {
        # The number that both designs should reach.
        "reads": 24 * reads_per_hour,
        # Reading a file does not need the scoring machines.
        "table_answered": 24 * reads_per_hour,
        # Six hours of errors.
        "endpoint_answered": endpoint,
        # The price of the table: nobody gets an error, and nobody notices the age either.
        "table_oldest_hours": oldest,
    }


# Experiment 3: a wrong model reaches the gate, and then somebody walks around the gate.
def bad_model(store: ObjectStore, count: int = 10_000) -> dict[str, int | bool]:
    """Return what each check sees, and whether the way back works."""
    # Everybody is active, so that both weights matter.
    _, customers = population(count, active=1.0)
    # What really happened later; here the champion is right by construction.
    truth = [CHAMPION.score(customer) >= CUTOFF for customer in customers]
    # The gate compares decisions with outcomes, never with the opinion of the author.
    wrong = sum((SWAPPED.score(who) >= CUTOFF) != fact for who, fact in zip(customers, truth, strict=True))
    # One table with a good version.
    table = ScoreTable(store)
    # Version 1 comes from the champion.
    table.write(1, CHAMPION, customers)
    # It is complete, so it goes live.
    table.publish(1, count)
    # What the applications read before the incident.
    good = table.read()
    # Version 2 comes from the wrong model.
    table.write(2, SWAPPED, customers)
    # It is complete too: a count finds missing rows, not wrong ones.
    accepted_by_count = table.publish(2, count)
    # The way back: the old version still exists, so only the pointer moves.
    table.publish(1, count)
    # Three facts for the decision about the gate.
    return {
        # The check for completeness is satisfied by a wrong model.
        "count_check_accepts": accepted_by_count,
        # The check against outcomes is not.
        "wrong_decisions": wrong,
        # Proof that the old answers are back after one small write.
        "rollback_restores_scores": table.read() == good,
    }
