# Data platform

**Decision:** one lakehouse on ADLS Gen2 with Delta tables and Unity Catalog, in three layers, where each layer has a different promise.

**When this is wrong:** the data fits in one PostgreSQL database and has one consumer. Use the database.

![Three layers, three different promises](img/01-data-platform.svg)

## Refused, and why

| Option | Why not, here |
|---|---|
| Streaming for everything | Someone must act within seconds to justify it. Most reports are read once a day |
| A copy of the data for each team | Numbers diverge and deletion requests cannot be met |
| Logic inside the ingestion tool | Hard to test and to move |

## Questions for mentoring

1. What is the promise of each layer, in one sentence?
2. A customer asks to be deleted. Walk through the layers.
3. When is Microsoft Fabric a better choice than Databricks here?

## Sources

- Armbrust, M., Ghodsi, A., Xin, R. and Zaharia, M. (2021). Lakehouse: a new generation of open platforms that unify data warehousing and advanced analytics. *CIDR 2021*. [Link](https://www.cidrdb.org/cidr2021/papers/cidr2021_paper17.pdf)
- Armbrust, M. et al. (2020). Delta Lake: high-performance ACID table storage over cloud object stores. *Proceedings of the VLDB Endowment*, 13(12). [Link](https://doi.org/10.14778/3415478.3415560)
- Dehghani, Z. (2022). *Data mesh: delivering data-driven value at scale*. O'Reilly.
