"""Lab 1, second half: private access fails in the name system, not in the network.

What it does: models how a name becomes an address, and who may use that address.
Who calls it: demo.py and tests/test_private_access.py.
What it returns: for each design, whether the application and a stranger can read the data.

    name -> resolve() -> private address -> private endpoint -> data
                   +---> public address  -> firewall -> open: data / closed: 403
"""

# Keeps the type hints as text, so they cost nothing when the program starts.
from __future__ import annotations

# A design is compared, never changed, so it is frozen.
from dataclasses import dataclass


# Three switches are enough to reproduce the usual incident.
@dataclass(frozen=True)
class Design:
    """The network settings around one storage account."""

    # Azure: "Public network access". AWS: a bucket policy that asks for the endpoint.
    public_open: bool
    # A network card with a private address inside our network.
    endpoint: bool
    # Azure: the private DNS zone is linked to the network. AWS: "private DNS names" is on.
    zone_linked: bool


# The name never changes; only the answer does, depending on where the question comes from.
def resolve(design: Design, inside: bool) -> str:
    """Return the kind of address that a caller gets for the name of the storage."""
    # The private answer needs all three: the place, the endpoint and the link.
    if inside and design.endpoint and design.zone_linked:
        # The traffic stays inside the network.
        return "private"
    # Without the link the public name system answers, and nobody gets a warning.
    return "public"


# The caller sees data, or an error that looks like a permission problem.
def can_read(design: Design, inside: bool) -> bool:
    """Say whether a caller who holds a valid permission reaches the data."""
    # The private road is open for whoever finds it; the public road needs the switch.
    return resolve(design, inside) == "private" or design.public_open


# The order tells the story: where teams start, where they get stuck, where they arrive.
DESIGNS = {
    # Works on the first day, for everybody on the internet who holds a key.
    "public": Design(public_open=True, endpoint=False, zone_linked=False),
    # The endpoint shows "approved" in the portal, and the application is down.
    "endpoint, zone not linked": Design(public_open=False, endpoint=True, zone_linked=False),
    # The application works and the stranger does not get in.
    "endpoint and linked zone": Design(public_open=False, endpoint=True, zone_linked=True),
}


# A table is the natural shape: one row per design.
def compare() -> list[dict[str, str | bool]]:
    """Return who can read in each design."""
    # Inside is the application; outside is a stranger with a stolen key.
    return [
        # The name of the design comes first, because it labels the row.
        {"design": name, "application": can_read(design, True), "stranger": can_read(design, False)}
        # The order of the dictionary is the order of the story.
        for name, design in DESIGNS.items()
    ]
