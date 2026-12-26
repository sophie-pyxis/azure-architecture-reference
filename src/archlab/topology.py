"""The map of the four architectures: what a failure reaches, and what must come back first.

What it does: reads the parts and their needs from maps.json, spreads a failure along them, orders the repair.
Who calls it: demo.py, the tests, and tools/build_docs.py, which gives the same map to the simulator.
What it returns: a state per part, a list of parts in repair order, and the cost of a bad order.

    broken parts + lost zone + wrong release -> reach() -> {part: ok | degraded | wrong | down}
                                                   |
                                                   +-> recovery_order() -> replay(): wasted starts
"""

# Keeps the type hints as text, so they cost nothing when the program starts.
from __future__ import annotations

# The map is a JSON file that the page can read as well.
import json

# A failure may be given as a set or as a frozen set.
from collections.abc import Set

# The parts are facts, so nothing may change them while the program runs.
from dataclasses import dataclass

# Finds the map inside the installed package.
from importlib.resources import files

# JSON values have no fixed type until they become parts.
from typing import Any

# One word per part: ok, degraded, wrong or down.
type State = dict[str, str]


# The three clouds stand side by side, so a reader can find the service that they know.
@dataclass(frozen=True)
class Part:
    """One box of a deployment diagram."""

    # The word used in the code, in the page and in the tests.
    name: str
    # What it does, for a reader who knows none of the clouds.
    role: str
    # The service on Azure.
    azure: str
    # The closest service on AWS.
    aws: str
    # The closest service on Google Cloud.
    gcp: str
    # Without any one of these the part does not answer.
    needs: tuple[str, ...] = ()
    # Without these the part still answers, but late, with old data, or without new copies.
    uses: tuple[str, ...] = ()
    # True when the usual first design runs it in one zone only.
    pinned: bool = False


# The page needs the same file, so the map is data and not code.
def load() -> dict[str, Any]:
    """Read maps.json; parts are written after the parts they need."""
    # Read from the package, so it works from any folder.
    return dict(json.loads(files("archlab").joinpath("maps.json").read_text(encoding="utf-8")))


# Read once, because the file does not change while the program runs.
_RAW = load()
# Four architectures, each a list with needs first.
MAPS: dict[str, tuple[Part, ...]] = {
    # JSON has lists; tuples keep the parts unchangeable.
    name: tuple(Part(**{**part, "needs": tuple(part["needs"]), "uses": tuple(part["uses"])}) for part in one["parts"])
    # The order of the file is the order of the documents.
    for name, one in _RAW.items()
}
# The part of each architecture whose mistake is healthy, green and everywhere.
PUBLISHER: dict[str, str] = {name: one["publisher"] for name, one in _RAW.items()}


# One pass is enough, because every part comes after the parts it needs.
def reach(name: str, off: Set[str] = frozenset(), *, zone: bool = False, wrong: bool = False) -> State:
    """Return the state of each part after switching some off, losing a zone or releasing a mistake."""
    # Filled from the roots to the readers.
    state: State = {}
    # The order of the map is the order of the needs.
    for part in MAPS[name]:
        # The states that arrive from below.
        needed, used = [state[one] for one in part.needs], [state[one] for one in part.uses]
        # Off by itself, or standing in the zone that was lost.
        lost = part.name in off or (zone and part.pinned)
        # A part without one of its needs cannot answer.
        if lost or "down" in needed:
            # The strongest state wins over all others.
            state[part.name] = "down"
        # A wrong answer looks healthy, which makes it worse than an old one.
        elif (wrong and part.name == PUBLISHER[name]) or "wrong" in needed + used:
            # No monitor of availability will show this.
            state[part.name] = "wrong"
        # Old data below, or a helper missing.
        elif "degraded" in needed or set(used) - {"ok"}:
            # Still useful, if the reader is told.
            state[part.name] = "degraded"
        # Nothing arrived here.
        else:
            # The part works as on a good day.
            state[part.name] = "ok"
    # One word per part.
    return state


# Needs first: a part that starts before its needs fails and must be started again.
def recovery_order(name: str, state: State) -> list[str]:
    """Return the parts that are not ok, in the order in which to bring them back."""
    # The map is already written with needs first.
    return [part.name for part in MAPS[name] if state[part.name] != "ok"]


# People under pressure start what the customer complains about, which is the last part.
def replay(name: str, state: State, order: list[str]) -> int:
    """Return how many starts fail when the parts that are down are started in this order, again and again."""
    # Parts that run already can carry others.
    running = {part.name for part in MAPS[name] if state[part.name] != "down"}
    # Quick access to the needs.
    needs = {part.name: part.needs for part in MAPS[name]}
    # Only parts that are down have to start.
    waiting = [one for one in order if one not in running]
    # Failed starts cost minutes, and each one looks like a new incident.
    wasted = 0
    # Every round starts at least one part, because a part without missing needs always exists.
    while waiting:
        # Those that failed are tried again in the next round.
        again: list[str] = []
        # One start after the other.
        for one in waiting:
            # All needs must be running at this moment.
            if set(needs[one]) <= running:
                # From now on it can carry others.
                running.add(one)
            # Something below is still missing.
            else:
                # The start failed.
                wasted += 1
                # It stays on the list.
                again.append(one)
        # The next round is shorter.
        waiting = again
    # Zero for the right order.
    return wasted


# The table of the README and of the page.
def compare() -> list[dict[str, str | int]]:
    """Return one row per architecture with the reach of two failures and the cost of a bad repair order."""
    # Filled row by row.
    rows: list[dict[str, str | int]] = []
    # The order of the map is the order of the documents.
    for name, parts in MAPS.items():
        # A lost zone with the usual first design; with every part in three zones this would be empty.
        zone = reach(name, zone=True)
        # A mistake in the publisher; the zones do not appear here, because all of them get it.
        wrong = reach(name, wrong=True)
        # The worst case for the order of repair: names and identity are gone, and all that stands on them.
        dark = reach(name, off={"identity", "private names"})
        # From the needs up.
        order = recovery_order(name, dark)
        # One row for this architecture.
        row: dict[str, str | int] = {
            # The label of the row.
            "architecture": name,
            # The size of the map.
            "parts": len(parts),
            # Parts that run in one zone only: this is what more zones would repair.
            "pinned_to_one_zone": sum(part.pinned for part in parts),
            # Parts that stop or grow old when the zone is lost.
            "reached_by_zone": sum(value != "ok" for value in zone.values()),
            # Parts that show a wrong result, whatever the number of zones.
            "reached_by_wrong_release": sum(value == "wrong" for value in wrong.values()),
            # From the customer down, as people do under pressure.
            "wasted_starts_from_the_top": replay(name, dark, order[::-1]),
            # The same parts in the right order.
            "wasted_starts_in_order": replay(name, dark, order),
        }
        # Ready for the table.
        rows.append(row)
    # Four rows, one per architecture.
    return rows
