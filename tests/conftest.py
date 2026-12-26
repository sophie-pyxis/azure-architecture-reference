"""Prepare every test: no real account in reach, and emulators only when a test asks for one.

What it does: hides real credentials before any library is imported, then starts and stops the emulators.
Who calls it: pytest, once, before the first test.
What it returns: fixtures with the local address of moto and of Azurite.

    pytest -> isolate() -> import tests -> moto (always) / azurite (only when installed)
"""

# Keeps the type hints as text, so they cost nothing when the program starts.
from __future__ import annotations

# Azurite expects a key in base64.
import base64

# The programs that the reader may have.
import os

# A new key on each run, so that no key is ever written down.
import secrets

# Finds Azurite and Node on every system.
import shutil

# Tells whether an emulator listens already.
import socket

# Azurite is a program of its own.
import subprocess

# Short pauses while Azurite starts.
import time

# Fixtures that clean up are generators.
from collections.abc import Iterator

# The connection data of Azurite.
from dataclasses import dataclass

# Azurite writes its files into a folder of the test.
from pathlib import Path

# The test runner.
import pytest

# First of all our modules, because boto3 reads the environment when it is imported.
from archlab.isolation import isolate

# From here on real profiles are out of sight, also for the imports of the test files.
isolate()


# The system knows best which port is free.
def free_port() -> int:
    """Return a port that nobody uses now."""
    # Port 0 means: choose one for me.
    with socket.create_server(("127.0.0.1", 0)) as probe:
        # The port is free again when the probe closes.
        return int(probe.getsockname()[1])


# One emulator for all tests, because a start takes about a second.
@pytest.fixture(scope="session")
def moto_url() -> Iterator[str]:
    """Run moto on this computer and return its address."""
    # Imported late, after the isolation above.
    from moto.server import ThreadedMotoServer

    # Any free port, so that two test runs can live side by side.
    port = free_port()
    # Runs in a thread of this process.
    server = ThreadedMotoServer(ip_address="127.0.0.1", port=port, verbose=False)
    # Ready when start() returns.
    server.start()
    # The tests run here.
    yield f"http://127.0.0.1:{port}"
    # The port is free again.
    server.stop()


# Three values travel together.
@dataclass(frozen=True)
class Azurite:
    """Where Azurite listens and which key it accepts."""

    # The address for files.
    blob: str
    # The address for messages.
    queue: str
    # Invented for this run.
    key: str


# Optional: Azurite comes from npm, and the project promises to need only Python.
@pytest.fixture(scope="session")
def azurite(tmp_path_factory: pytest.TempPathFactory) -> Iterator[Azurite]:
    """Run Azurite on this computer, or skip the test with the reason."""
    # On Windows npm starts Azurite through a script, and stopping the script leaves the emulator running.
    if os.name == "nt":
        # The CI runs these tests on Linux.
        pytest.skip("Azurite is started only on macOS and Linux.")
    # A path from the reader wins over the search.
    program = os.environ.get("AZURITE_BIN") or shutil.which("azurite")
    # Most readers do not have it.
    if program is None:
        # The reason says how to get it.
        pytest.skip("Azurite is not installed. To run these tests: npm install -g azurite")
    # A place that pytest cleans up.
    folder: Path = tmp_path_factory.mktemp("azurite")
    # Any free ports, because another program may use the default ones.
    blob, queue, table = free_port(), free_port(), free_port()
    # 32 random bytes; valid only for this run.
    key = base64.b64encode(secrets.token_bytes(32)).decode()
    # The key goes through the environment, so it does not show in the list of processes.
    environment = {**os.environ, "AZURITE_ACCOUNTS": f"archlab:{key}"}
    # The options of the emulator.
    command = [
        # The program itself.
        program,
        # Files go to the folder of the test.
        *("--location", str(folder)),
        # The three services, all on this computer only.
        *("--blobHost", "127.0.0.1", "--blobPort", str(blob)),
        # The address for messages.
        *("--queueHost", "127.0.0.1", "--queuePort", str(queue)),
        # Tables are not used, but they need a free port as well.
        *("--tableHost", "127.0.0.1", "--tablePort", str(table)),
        # The libraries may be newer than the emulator.
        "--skipApiVersionCheck",
        # No messages between the lines of pytest.
        "--silent",
    ]
    # Started as our own child, so we stop exactly this one.
    with subprocess.Popen(command, env=environment, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) as process:
        # The end of the test must also be the end of the emulator.
        try:
            # Twenty seconds are plenty for Node.
            for _ in range(200):
                # Both ports must answer.
                try:
                    # The last port that opens is the queue.
                    for port in (blob, queue):
                        # Connect and close at once.
                        socket.create_connection(("127.0.0.1", port), 1).close()
                # Not ready yet.
                except OSError:
                    # Try again soon.
                    time.sleep(0.1)
                # Both ports answered.
                else:
                    # Ready for the tests.
                    break
            # The loop ended without an answer.
            else:
                # A broken emulator is a failure, not a reason to skip.
                pytest.fail("Azurite did not start in 20 seconds.")
            # The tests run here.
            yield Azurite(f"http://127.0.0.1:{blob}", f"http://127.0.0.1:{queue}", key)
        # Also after a failed test.
        finally:
            # Only the process that we started.
            process.terminate()
