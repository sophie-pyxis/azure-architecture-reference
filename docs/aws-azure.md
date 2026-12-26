**English** | [Português](pt-BR/aws-azure.md)

# The same need on Azure, AWS and Google Cloud

A starting point for conversation. Equivalent does not mean equal: check limits and behaviour before moving a workload. Names were checked in the official documentation of the three providers on 25 and 26 December 2026.

| Need | Azure | AWS | Google Cloud | Watch out for |
|---|---|---|---|---|
| Object storage | Blob Storage, ADLS Gen2 | S3 | Cloud Storage | ADLS Gen2 and Cloud Storage can have real folders. In S3 the slash is part of the name |
| Create a file only if it is absent | `If-None-Match: *` | `If-None-Match: *` | precondition "generation 0" | The base of every table format. S3 has had it only since 2024 |
| Relational database | Azure SQL, Database for PostgreSQL | RDS, Aurora | Cloud SQL, AlloyDB | Failover with a standby: 60 to 120 seconds on Azure and RDS, about 60 on Cloud SQL |
| Key-value database | Cosmos DB | DynamoDB | Firestore, Bigtable | Cosmos DB has five consistency levels |
| Queue | Service Bus | SQS | Pub/Sub | The dead-letter queue is built into Service Bus. On SQS and Pub/Sub you create a second one and link it. The count is exact on Service Bus and approximate on Pub/Sub |
| Lock on a message | 1 minute, 5 at most, can be renewed | 30 seconds, 12 hours at most | 10 seconds, 10 minutes at most, can be extended | Shorter than the work means that two workers do it |
| Event routing | Event Grid | EventBridge | Eventarc | Filters and targets differ |
| Event stream | Event Hubs | Kinesis, MSK | Pub/Sub, Managed Service for Apache Kafka | Event Hubs accepts Kafka clients |
| Functions | Functions | Lambda | Cloud Run functions | Plans differ in cold start and network access |
| Containers without Kubernetes | Container Apps | ECS on Fargate | Cloud Run | Zones: a choice at creation on Azure, a choice of subnets on AWS, automatic on Google Cloud |
| Kubernetes | AKS | EKS | GKE | Who upgrades depends on the mode. AKS Automatic and GKE Autopilot upgrade cluster and nodes. EKS Auto Mode replaces the nodes after you start the upgrade of the control plane. In the classic modes the work is yours unless you switch automatic upgrades on |
| Data integration | Data Factory | Glue | Cloud Data Fusion, Managed Service for Apache Airflow | Glue runs Spark. Data Factory mainly coordinates |
| Table catalogue and grants | Unity Catalog | Glue Data Catalog, Lake Formation | Knowledge Catalog | Unity Catalog also exists on the other two, with Databricks |
| Model registry and scoring | Azure Machine Learning | SageMaker AI | Gemini platform, formerly Vertex AI | All three separate batch from online scoring |
| Metric definitions | Power BI semantic model | Quick Sight dataset | LookML model | They are the least portable part of a platform |
| Identity for workloads | Managed identity | IAM role | Service account | None of them needs a stored secret; a downloaded key of a service account is one |
| Secrets | Key Vault | Secrets Manager, KMS | Secret Manager, Cloud KMS | Key Vault holds secrets, keys and certificates |
| Private access | Private Link | PrivateLink | Private Service Connect | Plan the DNS first: see the [baseline](00-baseline.md) |
| Policy | Azure Policy | Config, SCP | Organization Policy | Azure Policy, SCP and Organization Policy can block an action. Config reports it afterwards |
| Observability | Azure Monitor | CloudWatch, X-Ray | Cloud Observability | Cost follows the volume of logs. Write new code with OpenTelemetry: the X-Ray SDK has been in maintenance mode since February 2026 |

The interactive page and the simulator use the shorter list in [`maps.json`](../src/archlab/maps.json).

**What runs here:** the queue and object storage rules run over the AWS and Azure protocols. Google Cloud is documentation only; [record 0008](adr/0008-google-cloud-in-the-maps-only.md) says why. Sources: [references](references.md).
