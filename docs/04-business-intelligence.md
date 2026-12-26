**English** | [Português](pt-BR/04-business-intelligence.md)

# Business intelligence

**Decision:** define each metric once in a semantic model on gold tables, answer from a copy that shows its age, and buy capacity after measuring real use.

**When this is wrong:** five people read three reports. Per-user licences and import mode are enough.

![One definition, two ways to answer](img/04-business-intelligence.svg)

## Break it

The lab ([`lab_bi.py`](../src/archlab/lab_bi.py)) has 10,000 invented sales with refunds and cancellations.

**Three honest definitions of revenue** for the same region give 238,329, 237,485 and 228,328. Nobody is lying: one forgets refunds, one keeps cancelled sales, one does neither. The meeting ends when the rule exists in one place.

**A working day** with 4,000 clicks and the warehouse down for two of eight hours:

| | Direct query | Copy, refreshed every hour |
|---|---|---|
| Queries on the warehouse | 3,000 | 24 |
| Clicks with an error | 1,000 | 0 |
| Age of the oldest answer | 0 | 3 hours, and the report must say so |

Eight refreshes a day is the limit of import mode with a Pro licence; Premium and Fabric capacity allow 48.

**The cache trap.** A cache that forgets who asked shows a manager the revenue of another region in 750 of 1,000 answers. The query was right and row-level security worked. The key of the cache did not contain the role.

**What the lab cannot show:** the memory of a semantic model, throttling of a capacity, Direct Lake, and the price of either choice.

## Refused, and why

| Option | Why not, here |
|---|---|
| A model per report | Two directors arrive with two revenues |
| DirectQuery everywhere | Each click becomes a query on the warehouse, and a bill |
| The largest capacity, to be safe | Start small, read the capacity metrics and resize |
| A silent copy | An old number without a date is worse than an error |

## Questions for mentoring

1. Finance and sales define revenue in different ways. Who decides?
2. A report takes 40 seconds. What do you look at first?
3. How do you retire a report that somebody important opens twice a year?

What a good answer contains: [mentoring guide](mentoring.md). Decision record: [0007](adr/0007-one-definition-and-a-dated-copy.md). Sources: [references](references.md).
