"""Keep every lab on this computer, even when the reader has real cloud profiles.

What it does: hides real AWS credentials from the libraries and refuses any address that is not local.
Who calls it: aws.py and azure.py before they build a client, and tests/conftest.py before any test.
What it returns: `local()` gives the address back when it is safe; `isolate()` returns nothing.

    endpoint -> local() -> 127.0.0.1? -> yes: use it
                               +-------> no: ValueError, and no request leaves
"""

# Keeps the type hints as text, so they cost nothing when the program starts.
from __future__ import annotations

# The AWS library reads its settings from the environment of the process.
import os

# The host must be taken apart properly: "127.0.0.1.example.com" is not local.
from urllib.parse import urlsplit

# Port 9 answers nothing, so a forgotten address fails at once instead of reaching AWS.
NOWHERE = "http://127.0.0.1:9"
# Values that no real account accepts.
FAKE = {
    # The library needs a value to sign with, and this one is worthless.
    "AWS_ACCESS_KEY_ID": "testing",
    # The partner of the key above, just as worthless.
    "AWS_SECRET_ACCESS_KEY": "testing",
    # A missing file hides the real profiles of the reader.
    "AWS_CONFIG_FILE": os.path.join(os.path.dirname(__file__), "no-such-config"),
    # The same for the file with the real keys.
    "AWS_SHARED_CREDENTIALS_FILE": os.path.join(os.path.dirname(__file__), "no-such-credentials"),
    # On a cloud machine the library would ask this service for real keys.
    "AWS_EC2_METADATA_DISABLED": "true",
    # The default address of every client that forgets to name one.
    "AWS_ENDPOINT_URL": NOWHERE,
}


# Called before each client, because the environment may have changed in between.
def isolate() -> None:
    """Hide real AWS credentials from this process and from the programs it starts."""
    # A profile or a session would win over the fake keys, so they go first.
    for name in ("AWS_SESSION_TOKEN", "AWS_PROFILE", "AWS_DEFAULT_PROFILE"):
        # The default avoids an error when the reader has none.
        os.environ.pop(name, None)
    # Only this process changes; the shell of the reader keeps its own values.
    os.environ.update(FAKE)


# The last gate: a wrong variable must not turn a lesson into a bill.
def local(endpoint: str) -> str:
    """Return the address when it points to this computer, or raise ValueError."""
    # Names and numbers of the loopback interface, which never leaves the machine.
    if urlsplit(endpoint).hostname not in ("127.0.0.1", "localhost"):
        # The address goes into the message, so the wrong setting is easy to find.
        raise ValueError(f"only an emulator on this computer is allowed: {endpoint}")
    # Safe to use as it is.
    return endpoint
