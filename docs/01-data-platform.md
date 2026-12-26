**English** | [Português](pt-BR/01-data-platform.md)

# Data platform

**Decision:** one lakehouse on ADLS Gen2 with Delta tables and Unity Catalog, in three layers with three promises. Bronze can be replayed. Silver has one row per real thing. Gold has one definition per metric.

**When this is wrong:** the data fits in one PostgreSQL database and has one consumer. Use the database.

![A crash after two of four files stays invisible](img/01-data-platform.svg)

## Break it

The value of a lakehouse is one small file: the table log. A data file counts only when the log names it, and two writers can never create the same log entry. The lab ([`lab_data.py`](../src/archlab/lab_data.py)) kills a job, lets eight writers collide, and deletes a customer.

| Failure | Folder without a log | Table with a log |
|---|---|---|
| Job dies after 2 of 4 files | readers see 1,500 rows, half a day | readers see 1,000 rows, yesterday |
| Job runs again | 2,500 rows, some counted twice | 2,000 rows, the right number |
| 8 commits at the same moment | 1 is left if the store cannot say "only if absent" | 8 are left |

**The deletion trap.** A customer asks to be deleted. The delete commits, the reports show 0 rows, and the storage still holds all 20, in the files of the old version. `VACUUM` removes them, and it keeps the last 7 days unless you change that. Your promise to the customer must include this time. With deletion vectors, run `REORG TABLE ... APPLY (PURGE)` before it.

**What the lab cannot show:** Parquet, statistics, the size of a real log with its checkpoints, permissions of Unity Catalog, and what each request costs.

## On the other clouds

The same rule needs the same conditional write. Azure Blob Storage and Amazon S3 accept `If-None-Match: *`; S3 has offered it since August 2024. Cloud Storage uses the precondition "generation 0". The Delta Lake paper of 2020 still describes a separate service for S3, because S3 could not do this then.

## Refused, and why

| Option | Why not, here |
|---|---|
| Streaming for everything | Someone must act within seconds to justify it. Most reports are read once a day |
| A copy of the data for each team | Numbers diverge and deletion requests cannot be met |
| Logic inside the ingestion tool | Hard to test and to move |
| A folder of Parquet files without a table format | See the first row of the table above |

## Questions for mentoring

1. What is the promise of each layer, in one sentence?
2. A customer asks to be deleted. Walk through the layers.
3. When is Microsoft Fabric a better choice than Databricks here?

What a good answer contains: [mentoring guide](mentoring.md). Decision record: [0003](adr/0003-table-log-with-conditional-write.md). Sources: [references](references.md).
