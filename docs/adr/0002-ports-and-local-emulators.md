**English** | [Português](../pt-BR/adr/0002-ports-and-local-emulators.md)

# 0002. Two ports and local emulators

**Status:** accepted, 26 December 2026.

## Context

Rules that run only on a stand-in may be true only there. A real account is not acceptable: it needs secrets, costs money, and a mistake can reach real data.

## Decision

The labs know two ports, object store and queue. Memory is the default. [Moto](https://docs.getmoto.org/) runs in the tests and in the demo and speaks S3 and SQS. Azurite is optional and speaks Blob and Queue Storage. `isolation.py` hides real AWS profiles and refuses every address outside this computer.

## Options refused

| Option | Why not |
|---|---|
| LocalStack or Docker Compose | Docker is not on every computer; the promise is "only Python" |
| The mock decorators of moto, without its server | They replace the library and not the protocol, so less is tested |
| The Service Bus emulator | Needs a container; Queue Storage shows what is missing without dead letters |
| A shared test account | A secret, a bill and a risk |

## Consequences

One contract test runs on three stores and three queues. The adapters are small. Limits and permissions of the clouds stay untested, and the documents say so.

## Sign that it is time to change

An emulator and the service disagree on something that a lab depends on. [Record 0008](0008-google-cloud-in-the-maps-only.md) is an example.
