**English** | [Português](../pt-BR/adr/0004-score-in-batch-first.md)

# 0004. Score in batch first

**Status:** accepted, 26 December 2026.

## Context

An endpoint is the first idea of many teams. It adds machines that wait, an on-call rota, and a new way to fail. In the lab it loses 6,000 of 24,000 reads in an outage of six hours.

## Decision

Scores are written as a new version of a table, checked, and published by moving one pointer. An endpoint is added when fresh facts change enough decisions. The lab counts them: 34 of 10,000 at 1% of active customers, 1,652 at 50%.

## Options refused

| Option | Why not |
|---|---|
| An endpoint per model by default | Pays for readiness that nobody measured |
| Overwriting the table | A bad run destroys the last good answer |
| Checking only the number of rows | A wrong model passes this check |

## Consequences

Answers can be 30 hours old after an outage, and readers must see the age. Rollback is one small write.

## Sign that it is time to change

The count of changed decisions, multiplied by the cost of one, is higher than the monthly cost of the endpoint and its rota.
