**English** | [Português](../pt-BR/adr/0001-labs-instead-of-diagrams.md)

# 0001. Labs instead of diagrams

**Status:** accepted, 26 December 2026.

## Context

The first version of this repository had five documents and seven figures. It said "none of them was deployed". A reader could agree or disagree, but could not check anything.

## Decision

Each architecture gets a small program that shows the property which makes it worth having, breaks it, and measures the difference. The documents stay short and take their numbers from `docs/results.json`.

## Options refused

| Option | Why not |
|---|---|
| Better documents and more figures | Still nothing that a reader can break |
| A real deployment with infrastructure code | Costs money, needs an account, and readers would trust it without running it |
| One large example application | Four properties in one program are hard to see apart |

## Consequences

The numbers prove rules and not services. Every document says what its lab cannot show. Figures and tables are rebuilt by a test, so a change of the code must change the documents.

## Sign that it is time to change

A reader asks a question that only a real service can answer, and somebody is ready to pay for the answer every month.
