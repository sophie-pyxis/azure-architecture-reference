"""Run every experiment and write the numbers that the README and the page show.

What it does: runs the four labs in memory, then the storage and queue experiments again over the AWS protocol.
Who calls it: `python tasks.py demo`; the tests call collect() and compare it with the saved file.
What it returns: docs/results.json; the same bytes on every run and every system.

    labs in memory --------------------------+-> results -> docs/results.json -> README, page, simulator
    moto on 127.0.0.1 <- S3Store, SqsQueue --+
"""

# Keeps the type hints as text, so they cost nothing when the program starts.
from __future__ import annotations

# The results are read by the page and by people.
import json

# The emulator writes a line per request unless it is told not to.
import logging

# The port of the emulator can be changed.
import os

# Paths work the same on all systems.
from pathlib import Path

# One value type for every experiment.
from typing import Any

# The four labs and the map.
from archlab import lab_bi, lab_data, lab_ml, lab_web, private_access, topology, zones

# Isolation comes before the emulator, so no real key is in sight at any time.
from archlab.isolation import isolate

# The default of every experiment.
from archlab.standins import MemoryStore

# The repository is two folders above this package.
RESULTS = Path(__file__).resolve().parents[2] / "docs" / "results.json"


# The same experiments over a real protocol show that the port was not made to fit the stand-in.
def over_aws() -> dict[str, Any]:
    """Run the table and the poison experiment on S3 and SQS as moto emulates them."""
    # Hide real profiles before any AWS library is imported.
    isolate()
    # Imported here, because the labs must work without these packages.
    from moto.server import ThreadedMotoServer

    # The adapters under test.
    from archlab.aws import S3Store, SqsQueue

    # A port next to the one of the web lab.
    port = int(os.environ.get("ARCHLAB_MOTO_PORT", "8131"))
    # Two hundred lines of requests would hide the results.
    logging.getLogger("werkzeug").setLevel(logging.ERROR)
    # The emulator runs in a thread of this process.
    server = ThreadedMotoServer(ip_address="127.0.0.1", port=port, verbose=False)
    # Ready when start() returns.
    server.start()
    # The emulator must stop, whatever happens.
    try:
        # Only this computer.
        endpoint = f"http://127.0.0.1:{port}"
        # A low limit keeps the experiment short.
        queue = SqsQueue(endpoint, "orders", max_deliveries=3)
        # The provider that will refuse one order.
        payments = lab_web.Payments()
        # The same shop as in memory, with another queue.
        shop = lab_web.Shop(queue, payments)
        # Twenty orders are enough here.
        for number in range(20):
            # Each customer has a key.
            shop.place(f"key-{number}", 1000)
        # Order 5 is the poison.
        payments.broken.add("5")
        # All messages go to the emulated queue.
        shop.relay()
        # Until the queue has nothing more to give.
        while shop.work() is not None:
            # The work happens in the condition above.
            continue
        # Same names as in the first part.
        return {
            # The table on S3.
            "crash_and_retry": lab_data.crash_and_retry(S3Store(endpoint, "crash")),
            # Eight writers on S3.
            "commits_kept_of_8": lab_data.writers(S3Store(endpoint, "writers")),
            # The poison order on SQS.
            "poison": {"orders": 20, "paid": shop.paid(), "dead_letters": len(queue.dead_letters())},
        }
    # Also after an error.
    finally:
        # The port is free again.
        server.stop()


# No clock, no random seed from outside and no file: the result is always the same.
def collect() -> dict[str, Any]:
    """Run every experiment and return the numbers."""
    # One entry per lab, in the order of the documents.
    return {
        # Architecture 1, the data platform.
        "data": {
            # Half a day and double rows.
            "crash_and_retry": lab_data.crash_and_retry(MemoryStore()),
            # The conditional write keeps all commits.
            "commits_kept_of_8": lab_data.writers(MemoryStore()),
            # The blind write loses them without an error.
            "commits_kept_of_8_blind": lab_data.writers(lab_data.BlindStore(MemoryStore())),
            # What stays behind after a deletion request.
            "deletion": lab_data.deletion(MemoryStore()),
            # The trap of the private endpoint.
            "private_access": private_access.compare(),
        },
        # Architecture 2, the machine learning.
        "ml": {
            # Wrong decisions of 10,000, by the share of customers who did something today.
            "stale_decisions_of_10000": {f"{share}%": lab_ml.stale_decisions(share / 100) for share in (0, 1, 10, 50)},
            # Six hours without scoring.
            "outage": lab_ml.outage(),
            # What each check can see.
            "bad_model": lab_ml.bad_model(MemoryStore()),
        },
        # Architecture 3, the web application.
        "web": {
            # A new key per attempt.
            "crash_new_key": lab_web.crash_after_charge(stable_key=False),
            # One key per purchase.
            "crash_same_key": lab_web.crash_after_charge(stable_key=True),
            # One poison order blocks the others.
            "poison_no_limit": lab_web.poison(None),
            # The limit frees them.
            "poison_limit_10": lab_web.poison(10),
            # Order first, message later, nothing in between.
            "queue_down_direct": lab_web.queue_down(outbox=False),
            # Order and message in one transaction.
            "queue_down_outbox": lab_web.queue_down(outbox=True),
            # Three designs against the loss of a zone.
            "zones": zones.compare(),
        },
        # Architecture 4, the business intelligence.
        "bi": {
            # Three definitions of the same word.
            "definitions": lab_bi.definitions(),
            # Direct report against copy.
            "working_day": lab_bi.working_day(),
            # A shared cache that ignores the role.
            "leaks_of_1000_shared_key": lab_bi.leaks(role_in_key=False),
            # The same cache with the role in its key.
            "leaks_of_1000_role_in_key": lab_bi.leaks(role_in_key=True),
        },
        # The map behind the simulator.
        "reach": topology.compare(),
        # The same rules over a real protocol.
        "aws_emulator": over_aws(),
    }


# A function, so that importing this file runs nothing.
def main() -> None:
    """Write the results and show the most important ones."""
    # Everything is calculated before the old file is touched.
    results = collect()
    # newline keeps the bytes equal on Windows.
    RESULTS.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8", newline="\n")
    # Short names for the lines below.
    data, ml, web, bi = (results[name] for name in ("data", "ml", "web", "bi"))
    # The first lab has one more level.
    crash = data["crash_and_retry"]
    # One line per architecture: the question, the refused design, the chosen design.
    lines = [
        # 2,000 is right.
        ("rows after a crash and a retry", crash["folder_rows_after_retry"], crash["table_rows_after_retry"]),
        # The endpoint is refused only for work that can wait.
        ("reads answered in an outage", ml["outage"]["endpoint_answered"], ml["outage"]["table_answered"]),
        # The number that a customer would complain about.
        ("charges for 200 orders", web["crash_new_key"]["charges"], web["crash_same_key"]["charges"]),
        # The trap: the first design has three zones as well.
        ("failed requests, zone lost", web["zones"][1]["failed_zone_1"], web["zones"][2]["failed_zone_1"]),
        # The gain; the price is the age of the copy.
        ("warehouse queries in a day", bi["working_day"]["direct_queries"], bi["working_day"]["copy_queries"]),
    ]
    # A header, so that nobody has to guess the order.
    print(f"{'':32}{'refused':>10}{'chosen':>10}")
    # Fixed columns are easy to compare.
    for question, refused, chosen in lines:
        # One question per line.
        print(f"{question:32}{refused:>10}{chosen:>10}")
    # Where to find the rest.
    print(f"All numbers: {RESULTS}")


# Runs only as a program, never on import.
if __name__ == "__main__":
    # The only statement with an effect.
    main()
