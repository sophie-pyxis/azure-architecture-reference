**English** | [Português](../pt-BR/adr/0007-one-definition-and-a-dated-copy.md)

# 0007. One definition and a copy with its age

**Status:** accepted, 26 December 2026.

## Context

Three honest reports show three revenues for the same region. Direct queries send every click to the warehouse and fail together with it.

## Decision

The metric is defined once in a semantic model. Reports read a copy that is refreshed on a schedule and shows the time of its number. A failed refresh keeps the old copy and raises an alert.

## Options refused

| Option | Why not |
|---|---|
| A model per report | The definitions separate again |
| DirectQuery everywhere | 3,000 queries instead of 24 on the day of the lab, and 1,000 clicks with an error |
| A copy without its time | The reader cannot tell an old number from a new one |
| A shared cache without the role in its key | 750 of 1,000 answers belong to somebody else |

## Consequences

Answers can be three hours old in the lab. One wrong definition is wrong everywhere at once, so a change of the model needs a review and a slow release.

## Sign that it is time to change

A decision depends on a number of the last few minutes. Then only this report uses a direct query.
