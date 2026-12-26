**English** | [Português](../pt-BR/adr/0006-standby-before-more-zones.md)

# 0006. The standby comes before more zones for the application

**Status:** accepted, 26 December 2026.

## Context

Diagrams show three zones, and money goes to the application first, because it is easy to copy. The lab loses zone 1 for five minutes at ten requests per second.

## Decision

The database gets a synchronous standby in another zone before the application gets a third copy. The client repeats with the same key.

## Options refused

| Option | Why not |
|---|---|
| Three zones for the application only | 3,000 failed requests, exactly as with one zone |
| Everything in one zone, with a good backup | Right for an internal tool. The outage lasts as long as the zone is away |
| A second region first | Expensive, and it does not repair a database in one zone |

## Consequences

900 failed requests instead of 3,000, or none with 90 seconds of waiting. The wide design also loses 100 requests when a zone without the primary is lost. The standby roughly doubles the cost of the database.

## Sign that it is time to change

The promise to the customer is shorter than the time of the failover. Then reads from a cache or a second active region must carry the first minutes.
