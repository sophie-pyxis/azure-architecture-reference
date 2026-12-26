**English** | [Português](pt-BR/references.md)

# Sources

Every source was opened and checked on 25 or 26 December 2026. Each one is here because it supports a choice. If the publisher does not show the text without an account, the last column says what was checked.

## Research, standards and books

| Source | Type | What it supports here |
|---|---|---|
| Armbrust, M. et al. (2020). Delta Lake: high-performance ACID table storage over cloud object stores. *Proceedings of the VLDB Endowment*, 13(12). [doi.org/10.14778/3415478.3415560](https://doi.org/10.14778/3415478.3415560) | Paper | The table log and the write "only if absent" in lab 1. Section 3.2.2 lists which stores had it in 2020 |
| Armbrust, M., Ghodsi, A., Xin, R. and Zaharia, M. (2021). Lakehouse: a new generation of open platforms that unify data warehousing and advanced analytics. *CIDR 2021*. [Paper](https://www.cidrdb.org/cidr2021/papers/cidr2021_paper17.pdf) | Paper | One copy of the data for engineering, science and reports |
| Gunawi, H. S. et al. (2016). Why does the cloud stop computing? Lessons from hundreds of service outages. *SoCC 2016*. [doi.org/10.1145/2987550.2987583](https://doi.org/10.1145/2987550.2987583) | Paper | Redundancy needs a complete chain of recovery; upgrades are the largest known cause of 597 outages |
| Helland, P. (2012). Idempotence is not a medical condition. *Communications of the ACM*, 55(5). [doi.org/10.1145/2160718.2160734](https://doi.org/10.1145/2160718.2160734) | Paper | Messages that arrive twice. Checked: the bibliographic record |
| Sculley, D. et al. (2015). Hidden technical debt in machine learning systems. *NeurIPS 28*. [Paper](https://proceedings.neurips.cc/paper/2015/hash/86df7dcfd896fcaf2674f757a2463eba-Abstract.html) | Paper | The model is the small part; delivery and data are the large one |
| Breck, E. et al. (2017). The ML test score: a rubric for ML production readiness and technical debt reduction. *IEEE Big Data*. [doi.org/10.1109/BigData.2017.8258038](https://doi.org/10.1109/BigData.2017.8258038) | Paper | The gate before publishing and the tested way back. Checked: the bibliographic record |
| Mitchell, M. et al. (2019). Model cards for model reporting. *FAT\* 2019*. [doi.org/10.1145/3287560.3287596](https://doi.org/10.1145/3287560.3287596) | Paper | What to publish with a model. Checked: the bibliographic record |
| Fielding, R. T. (2000). *Architectural styles and the design of network-based software architectures*. University of California, Irvine. [Thesis](https://ics.uci.edu/~fielding/pubs/dissertation/top.htm) | PhD thesis | Section 5.1.4: a cache can reduce reliability when its data is old. This is why the copy in lab 4 shows its age |
| IETF (2022). RFC 9110, HTTP Semantics. [rfc-editor.org](https://www.rfc-editor.org/rfc/rfc9110.html) | Standard | `If-None-Match: *`, idempotent methods, status 409 and 503, `Retry-After` |
| ISO/IEC/IEEE 42010:2022. Software, systems and enterprise: architecture description. [doi.org/10.1109/IEEESTD.2022.9938446](https://doi.org/10.1109/IEEESTD.2022.9938446) | Standard | One view per concern of a reader. Checked: the bibliographic record; the text is sold |
| Jena, J., Dalal, S. and Tishkin, D. (2026). The Idempotency-Key HTTP header field, version 09. [datatracker.ietf.org](https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/) | Internet-Draft | The name of the header in lab 3. It is work in progress, not a standard, and expires on 25 May 2027 |
| Kimball, R. and Ross, M. (2013). *The data warehouse toolkit*, 3rd ed. Wiley. [Page of the authors](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/books/data-warehouse-dw-toolkit/) | Book | Gold tables and shared definitions. Checked: the page of the book |
| Nygard, M. T. (2018). *Release it!*, 2nd ed. Pragmatic Bookshelf. [Publisher](https://pragprog.com/titles/mnee2/release-it-second-edition/) | Book | Designing for failure in production. Checked: the page of the book |
| The Open Group. The TOGAF Standard. [opengroup.org](https://www.opengroup.org/togaf) | Framework | The phases in the architecture document. Checked: the public page; the text needs an account |

## Signed technical articles

| Source | Type | What it supports here |
|---|---|---|
| Brown, S. The C4 model for visualising software architecture. [c4model.com](https://c4model.com/) | Article by its author | The levels of the figures |
| Dehghani, Z. (2019). How to move beyond a monolithic data lake to a distributed data mesh. [martinfowler.com](https://martinfowler.com/articles/data-monolith-to-mesh.html) | Article by its author | Ownership of data by domain |
| Richardson, C. Pattern: transactional outbox. [microservices.io](https://microservices.io/patterns/data/transactional-outbox.html) | Article by its author | The outbox in lab 3 |
| Amazon Web Services. Static stability using Availability Zones. [builder.aws.com](https://builder.aws.com/content/3K9SiqiJ369TGkkGzqPM95BuYWI/static-stability-using-availability-zones) | Article by the engineering team | Capacity must be there before the zone is lost |

## Azure and Microsoft

| Source | Type | What it supports here |
|---|---|---|
| Azure Well-Architected Framework. [Link](https://learn.microsoft.com/azure/well-architected/) | Official documentation | The baseline |
| Reliability in Azure Container Apps. [Link](https://learn.microsoft.com/azure/reliability/reliability-container-apps) | Official documentation | Zones are chosen at creation; about 30 seconds of failover |
| Reliability in Azure Database for PostgreSQL. [Link](https://learn.microsoft.com/azure/reliability/reliability-database-postgresql) | Official documentation | 60 to 120 seconds of failover, no loss of data, not in the Burstable tier |
| Service Bus dead-letter queues. [Link](https://learn.microsoft.com/azure/service-bus-messaging/service-bus-dead-letter-queues) | Official documentation | Built in, 10 deliveries by default, no automatic clean-up |
| Service Bus duplicate detection. [Link](https://learn.microsoft.com/azure/service-bus-messaging/duplicate-detection) | Official documentation | A window of 20 seconds to 7 days, by message identifier |
| Storage queues and Service Bus queues compared. [Link](https://learn.microsoft.com/azure/service-bus-messaging/service-bus-azure-and-service-bus-queues-compared-contrasted) | Official documentation | Queue Storage has no dead letters, so `azure.py` builds them |
| Service Bus emulator. [Link](https://learn.microsoft.com/azure/service-bus-messaging/overview-emulator) | Official documentation | It needs a container, so it is not used here |
| Azurite. [Link](https://learn.microsoft.com/azure/storage/common/storage-use-azurite) | Official documentation | What the emulator does and does not do |
| Conditional headers for Blob service operations. [Link](https://learn.microsoft.com/rest/api/storageservices/specifying-conditional-headers-for-blob-service-operations) | Official documentation | The atomic commit |
| Troubleshoot private endpoint DNS. [Link](https://learn.microsoft.com/troubleshoot/azure/private-link/troubleshoot-private-endpoint-dns-resolution) | Official documentation | The missing link and the 403 |
| VACUUM on Azure Databricks. [Link](https://learn.microsoft.com/azure/databricks/tables/operations/vacuum) | Official documentation | 7 days of old files |
| DirectQuery in Power BI. [Link](https://learn.microsoft.com/power-bi/connect-data/desktop-directquery-about) | Official documentation | Queries per visual, limits of refreshes |
| Power BI Premium to Fabric. [Link](https://learn.microsoft.com/power-bi/support/premium-migration-overview) | Official documentation | End of the P SKUs and the exception |
| What's new in Azure Cache for Redis. [Link](https://learn.microsoft.com/azure/azure-cache-for-redis/cache-whats-new) | Official documentation | Both retirement dates |
| AKS Automatic. [Link](https://learn.microsoft.com/azure/aks/intro-aks-automatic) | Official documentation | Who does the upgrades |

## AWS, Google Cloud and moto

| Source | Type | What it supports here |
|---|---|---|
| Conditional writes in S3. [Link](https://docs.aws.amazon.com/AmazonS3/latest/userguide/conditional-writes.html), [announcement of August 2024](https://aws.amazon.com/about-aws/whats-new/2024/08/amazon-s3-conditional-writes/) | Official documentation | The same commit on S3, without a lock service |
| Dead-letter queues in SQS. [Link](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-dead-letter-queues.html) | Official documentation | A second queue and a redrive policy |
| Failover of RDS Multi-AZ. [Link](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.MultiAZ.Failover.html) | Official documentation | 60 to 120 seconds |
| Interface endpoints and private DNS. [Link](https://docs.aws.amazon.com/vpc/latest/privatelink/interface-endpoints.html) | Official documentation | The same trap on AWS |
| Upgrades with EKS Auto Mode. [Link](https://docs.aws.amazon.com/eks/latest/userguide/auto-upgrade.html) | Official documentation | Who does the upgrades |
| Support timeline of the X-Ray SDK. [Link](https://docs.aws.amazon.com/xray/latest/devguide/xray-sdk-daemon-timeline.html) | Official documentation | Maintenance mode since February 2026 |
| Request preconditions in Cloud Storage. [Link](https://docs.cloud.google.com/storage/docs/request-preconditions) | Official documentation | Generation 0 means "only if absent" |
| Dead-letter topics in Pub/Sub. [Link](https://docs.cloud.google.com/pubsub/docs/dead-letter-topics) | Official documentation | The count of attempts is approximate |
| Pub/Sub emulator. [Link](https://docs.cloud.google.com/pubsub/docs/emulator) | Official documentation | It needs the Google Cloud CLI and a JDK, or a container |
| High availability of Cloud SQL. [Link](https://docs.cloud.google.com/sql/docs/postgres/high-availability) | Official documentation | About 60 seconds |
| Zonal redundancy of Cloud Run. [Link](https://docs.cloud.google.com/run/docs/zonal-redundancy) | Official documentation | Automatic, without a setting |
| Autopilot upgrades. [Link](https://docs.cloud.google.com/kubernetes-engine/docs/concepts/cluster-upgrades-autopilot) | Official documentation | Who does the upgrades |
| Moto, server mode. [Link](https://docs.getmoto.org/en/latest/docs/server_mode.html) | Official documentation | The emulator of S3 and SQS |

## Article of the author

Pyxis, S. C4 de implantação: desenhe o alcance de uma falha e a ordem da recuperação (in Portuguese). [dev.to](https://dev.to/sophie-pyxis/c4-de-implantacao-desenhe-o-alcance-de-uma-falha-e-a-ordem-da-recuperacao-3k5d). It explains the deployment view that the simulator makes interactive.
