# Baseline for every scenario

**Decision:** identities instead of secrets, private paths to data, everything as code, and one owner per cost.

**When this is wrong:** a prototype with fake data and an end date. Keep only the tags and the budget alert.

![No secret, no open door and no change by hand](img/00-baseline.svg)

## Refused, and why

| Option | Why not, here |
|---|---|
| Connection strings in settings | They leak and nobody rotates them. A managed identity has no secret |
| Changes in the portal | The next apply removes them or fails |
| One subscription for all environments | A mistake in development reaches production |

## Questions for mentoring

1. A supplier only supports an API key. Where does it live and who rotates it?
2. Which three alerts would you create on the first day?
3. How do you give access to production at 3 a.m. and prove what was done?

## Sources

- Microsoft. *Azure Well-Architected Framework*. [Link](https://learn.microsoft.com/azure/well-architected/)
- The Open Group (2022). *The TOGAF Standard, 10th Edition*. [Link](https://www.opengroup.org/togaf)
