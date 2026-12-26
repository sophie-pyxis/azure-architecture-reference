"""Prove that nothing here can reach a real cloud account.

What it does: plants false "real" credentials, builds clients, and looks for them; then tries foreign addresses.
Who calls it: pytest, on every push.
What it returns: nothing; a failed assertion means that a reader could get a bill.

    planted profile -> isolate() -> client -> which key? which address?
"""

# The planted values live in the environment.
import os

# Files for the planted profile.
from pathlib import Path

# The test runner.
import pytest

# The gate under test.
from archlab.isolation import NOWHERE, isolate, local


# A stranger's address in every form that looks local at first sight.
@pytest.mark.parametrize(
    # The name of the argument.
    "address",
    # Each one was written to deceive a careless check.
    [
        # The real service.
        "https://sqs.us-east-1.amazonaws.com",
        # A real storage account.
        "https://archlab.blob.core.windows.net",
        # Starts like the loopback address.
        "http://127.0.0.1.example.com:8131",
        # The local part is only a user name here.
        "http://localhost@example.com",
        # Nothing at all.
        "",
    ],
)
# The address comes from the list.
def test_a_foreign_address_is_refused(address: str) -> None:
    """Only this computer is accepted."""
    # The error must name the problem.
    with pytest.raises(ValueError, match="only an emulator on this computer"):
        # No client and no request: only the check.
        local(address)


# A reader with a work laptop has profiles like this one.
def test_a_real_profile_is_never_used(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A client gets the fake key although a profile is active."""
    # A file as the AWS command line writes it.
    planted = tmp_path / "credentials"
    # The value is invented and has another form than a real key.
    planted.write_text("[work]\naws_access_key_id = planted\naws_secret_access_key = planted\n", encoding="utf-8")
    # The usual ways to choose a profile.
    usual = {"AWS_SHARED_CREDENTIALS_FILE": str(planted), "AWS_PROFILE": "work", "AWS_SESSION_TOKEN": "planted"}
    # All three at once, which is the worst case.
    for name, value in usual.items():
        # Put back after the test.
        monkeypatch.setenv(name, value)
    # The import is late, as in the demo.
    from archlab.aws import client

    # Port 9 answers nothing, and no request is made here.
    sqs = client("sqs", NOWHERE)
    # The key that would sign a request.
    assert sqs._request_signer._credentials.access_key == "testing"
    # A token would mean that a real session was found.
    assert sqs._request_signer._credentials.token is None
    # The address that a request would use.
    assert sqs.meta.endpoint_url == NOWHERE
    # The profile is gone from the environment too.
    assert "AWS_PROFILE" not in os.environ


# Somebody may add a client later and forget the address.
def test_a_client_without_an_address_goes_nowhere() -> None:
    """The default address is a port that refuses every connection."""
    # The import is late, as in the demo.
    from boto3.session import Session

    # As at the start of each program here.
    isolate()
    # No address on purpose.
    forgotten = Session(region_name="us-east-1").client("s3")
    # It would knock at a closed door of this computer.
    assert forgotten.meta.endpoint_url == NOWHERE
