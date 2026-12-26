**English** | [Português](pt-BR/00-baseline.md)

# Baseline for every architecture

**Decision:** identities instead of secrets, private paths to data, everything as code, and one owner per cost.

**When this is wrong:** a prototype with fake data and an end date. Keep only the tags and the budget alert.

![One missing link locks the application out](img/00-baseline.svg)

## Break it

The usual incident with private access is not in the network. It is in the name system. The endpoint shows "approved", public access is off, and the application gets a **403** that looks like a permission problem. The private DNS zone is not linked to the network, so the name still leads to the public address.

| Design | Application | Stranger with a stolen key |
|---|---|---|
| Public access on | reads | reads |
| Private endpoint, zone not linked | 403 | 403 |
| Private endpoint, zone linked | reads | 403 |

Code: [`private_access.py`](../src/archlab/private_access.py). On AWS the same trap is the switch "private DNS names" of an interface endpoint, together with DNS support and DNS hostnames in the network. On Google Cloud it is the Cloud DNS zone for the Private Service Connect address.

**What the lab cannot show:** routes, firewalls between networks, DNS servers in your own data centre, and how long an old answer stays in a cache.

## Refused, and why

| Option | Why not, here |
|---|---|
| Connection strings in settings | They leak and nobody rotates them. A managed identity has no secret |
| Changes in the portal | The next apply removes them or fails |
| One subscription for all environments | A mistake in development reaches production |
| Public access with a list of allowed addresses | Addresses change, and every service of the provider in the region may share them |

## Questions for mentoring

1. A supplier only supports an API key. Where does it live and who rotates it?
2. Which three alerts would you create on the first day?
3. How do you give access to production at 3 a.m. and prove what was done?

What a good answer contains: [mentoring guide](mentoring.md). Sources: [references](references.md).
