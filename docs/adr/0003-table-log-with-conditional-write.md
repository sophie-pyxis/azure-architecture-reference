**English** | [Português](../pt-BR/adr/0003-table-log-with-conditional-write.md)

# 0003. A table log with a conditional write

**Status:** accepted, 26 December 2026.

## Context

Object stores write one file atomically and several files not at all. A job that dies in the middle leaves half a day for the readers, and its retry counts rows twice: 2,500 instead of 2,000 in the lab.

## Decision

A data file counts only when an entry in the table log names it. The entry gets the next number and is written "only if absent". This is the idea of Delta Lake. The name of the job is in the entry, so the same job twice counts once.

## Options refused

| Option | Why not |
|---|---|
| A folder without a log | Readers see half of a job |
| A lock service beside the store | One more service that can fail; needed for S3 only before August 2024 |
| A database for the metadata | A good choice for many tables, but it hides the idea in a lab |

## Consequences

Appends repeat a lost race without writing files again. A deletion must start again from the new version. Old files stay until a clean-up, which matters for requests to delete a person.

## Sign that it is time to change

Many writers lose races all day. Then join small writes, or use a catalogue that coordinates the commits.
