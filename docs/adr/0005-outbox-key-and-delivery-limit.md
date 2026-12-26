**English** | [Português](../pt-BR/adr/0005-outbox-key-and-delivery-limit.md)

# 0005. Outbox, key and limit of deliveries

**Status:** accepted, 26 December 2026.

## Context

An order touches a database, a queue and a payment provider. No transaction covers all three, and each may fail between two steps.

## Decision

Three small rules. The order and its message are saved in one transaction (outbox). Every purchase has a key that travels to the provider. A message that fails ten times leaves the queue and waits for a person.

## Options refused

| Option | Why not |
|---|---|
| Sending the message after the commit | 60 of 200 orders are never paid when the queue is down |
| A new key per attempt | 20 extra charges when 20 workers die |
| Trusting "exactly once" of the queue | It covers the queue, not the card. It is also limited in time or to one region |
| A distributed transaction | The payment provider does not take part in it |

## Consequences

The relay can send a message twice, and this is harmless. The outbox needs a clean-up. Somebody must own the dead letters, or the limit only hides the loss.

## Sign that it is time to change

The number of orders per second is more than one relay can send in order. Then use the change stream of the database instead of a table that is polled.
