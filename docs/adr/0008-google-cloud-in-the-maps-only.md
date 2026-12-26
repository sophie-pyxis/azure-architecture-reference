**English** | [Português](../pt-BR/adr/0008-google-cloud-in-the-maps-only.md)

# 0008. Google Cloud in the maps, not in the tests

**Status:** accepted, 26 December 2026.

## Context

Readers also move to Google Cloud. An executable third side would be good, if an emulator installs without Docker and adds evidence.

## Decision

The service tables and the simulator have a Google Cloud column, checked in the official documentation. No adapter is executed.

## Options refused

| Option | Why not |
|---|---|
| The Pub/Sub emulator of Google | Needs the Google Cloud CLI and a JDK, or a container |
| `gcp-storage-emulator` 2026.7.19 from PyPI | Installs with pip and is maintained. On 26 December 2026 it accepted a second upload with `if_generation_match=0`, which means "only if absent". The real service refuses it by its documentation. The most important test of lab 1 would show lost commits that do not exist, or force us to weaken it |
| An adapter without any test | A claim without evidence |

## Consequences

Two clouds are executed and three are explained. The tables say which is which.

## Sign that it is time to change

An emulator that needs only pip honours the precondition. The test in `tests/test_adapters.py` then gets a fourth parameter.
