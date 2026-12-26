# Business intelligence

**Decision:** define each metric once in a semantic model on gold tables, and buy capacity after measuring real use.

**When this is wrong:** five people read three reports. Per-user licences and import mode are enough.

![One definition ends the meeting about whose number is right](img/04-business-intelligence.svg)

## Refused, and why

| Option | Why not, here |
|---|---|
| A model per report | Two directors arrive with two revenues |
| DirectQuery everywhere | Each click becomes a query on the warehouse, and a bill |
| The largest capacity, to be safe | Start small, read the capacity metrics and resize |

## Questions for mentoring

1. Finance and sales define revenue in different ways. Who decides?
2. A report takes 40 seconds. What do you look at first?
3. How do you retire a report that somebody important opens twice a year?

## Sources

- Kimball, R. and Ross, M. (2013). *The data warehouse toolkit*, 3rd ed. Wiley.
- Microsoft. *Power BI Premium to Microsoft Fabric migration overview*. [Link](https://learn.microsoft.com/power-bi/support/premium-migration-overview)
