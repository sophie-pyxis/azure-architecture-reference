"""Prove that the simulator in the page follows the same rules as the Python map.

What it does: checks the rules in Python, then runs simulator.js in Node on every combination and compares.
Who calls it: pytest; the comparison is skipped when Node is not installed.
What it returns: nothing; a failed assertion shows the first combination that differs.

    every set of broken parts -> topology.py  --+-> equal?
                              -> simulator.js --+
"""

# All sets of broken parts.
import itertools

# Python and Node exchange JSON.
import json

# Finds Node on every system.
import shutil

# Node is a program of its own.
import subprocess

# Paths work the same on all systems.
from pathlib import Path

# The test runner.
import pytest

# The rules in Python.
from archlab import topology

# The file under test.
SCRIPT = Path(__file__).resolve().parents[1] / "docs" / "site" / "simulator.js"
# Runs all cases in one start of Node, because each start costs time.
PROGRAM = """
const { reach, recoveryOrder, replay } = require(process.argv[1]);
const { maps, cases } = JSON.parse(require("fs").readFileSync(0, "utf8"));
console.log(JSON.stringify(cases.map(([name, off, zone, wrong]) => {
  const state = reach(maps[name], new Set(off), zone, wrong);
  const order = recoveryOrder(maps[name], state);
  return [Object.values(state), order, replay(maps[name], state, [...order].reverse())];
})));
"""


# A map with a mistake would make every other number wrong.
def test_every_part_comes_after_the_parts_it_needs() -> None:
    """The files names only known parts, needs first, and one publisher per architecture."""
    # All four architectures.
    for name, parts in topology.MAPS.items():
        # The parts seen so far.
        seen: set[str] = set()
        # In the order of the file.
        for part in parts:
            # One pass over the file is enough only under this rule.
            assert set(part.needs + part.uses) <= seen, part.name
            # From now on others may need it.
            seen.add(part.name)
        # The publisher is one of the parts.
        assert topology.PUBLISHER[name] in seen


# The finding of the simulator, as a rule and not as an example.
def test_a_mistake_reaches_parts_that_zones_cannot_protect() -> None:
    """In each architecture a wrong release reaches at least half of the parts, and none of them stops."""
    # One row per architecture.
    for name, parts in topology.MAPS.items():
        # Only the publisher is wrong; no zone is lost and no part is off.
        states = list(topology.reach(name, wrong=True).values())
        # Nothing is down, so a monitor of availability is green.
        assert "down" not in states
        # The damage is wide.
        assert states.count("wrong") * 2 >= len(parts)


# The order from the needs up is right for every failure, not only for the ones in the table.
def test_the_recovery_order_never_wastes_a_start() -> None:
    """Zero wasted starts for every single part that fails."""
    # All architectures and all parts.
    for name, parts in topology.MAPS.items():
        # One part fails at a time.
        for part in parts:
            # What the failure reaches.
            state = topology.reach(name, off={part.name})
            # The advice of the page.
            assert topology.replay(name, state, topology.recovery_order(name, state)) == 0


# Two implementations of one rule are safe only while a test compares them.
@pytest.mark.skipif(
    shutil.which("node") is None, reason="Node is not installed; it is needed only to compare the page."
)
# The test itself, for readers who have Node.
def test_the_page_and_python_agree_on_every_combination() -> None:
    """Same states, same order and same count for every set of broken parts."""
    # The combinations, as Node will get them.
    cases = [
        # Name, broken parts, lost zone, wrong release.
        (name, list(off), zone, wrong)
        # All four architectures.
        for name, parts in topology.MAPS.items()
        # From no broken part to all of them.
        for size in range(len(parts) + 1)
        # Every choice of that size.
        for off in itertools.combinations([part.name for part in parts], size)
        # Both switches in both positions.
        for zone, wrong in itertools.product((False, True), repeat=2)
    ]
    # The answers of Python.
    expected = []
    # The same order as in the list.
    for name, off, zone, wrong in cases:
        # One word per part.
        state = topology.reach(name, set(off), zone=zone, wrong=wrong)
        # The parts to bring back.
        order = topology.recovery_order(name, state)
        # The worst order is the interesting one to count.
        expected.append([list(state.values()), order, topology.replay(name, state, order[::-1])])
    # The question for Node.
    question = json.dumps({"maps": topology.load(), "cases": cases})
    # The program text and the file name are arguments; the cases go through the input.
    command = [str(shutil.which("node")), "-e", PROGRAM, str(SCRIPT)]
    # A failure of Node stops the test with its message.
    answer = subprocess.run(command, input=question, capture_output=True, text=True, encoding="utf-8", check=True)
    # Not one difference in about five thousand combinations.
    assert json.loads(answer.stdout) == expected
