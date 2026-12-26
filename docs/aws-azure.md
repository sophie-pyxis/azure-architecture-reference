# AWS and Azure names

A starting point for conversation. Equivalent does not mean equal: check limits and behaviour before moving a workload.

| Need | Azure | AWS | Watch out for |
|---|---|---|---|
| Object storage | Blob Storage, ADLS Gen2 | S3 | ADLS Gen2 has real folders with their own permissions |
| Relational database | Azure SQL, Database for PostgreSQL | RDS, Aurora | Failover behaviour differs |
| Key-value database | Cosmos DB | DynamoDB | Cosmos DB has five consistency levels |
| Queue | Service Bus | SQS | Service Bus also has topics, sessions and transactions |
| Event routing | Event Grid | EventBridge | Filters and targets differ |
| Event stream | Event Hubs | Kinesis, MSK | Event Hubs accepts Kafka clients |
| Functions | Functions | Lambda | Plans differ in cold start and network access |
| Containers without Kubernetes | Container Apps | ECS on Fargate | Scaling rules differ |
| Kubernetes | AKS | EKS | Upgrades are still your work on both |
| Data integration | Data Factory | Glue | Glue runs Spark. Data Factory mainly coordinates |
| Identity for workloads | Managed identity | IAM role | Neither needs a stored secret |
| Secrets | Key Vault | Secrets Manager, KMS | Key Vault holds secrets, keys and certificates |
| Private access | Private Link | PrivateLink | Plan the DNS first |
| Policy | Azure Policy | Config, SCP | Azure Policy can block at creation |
| Observability | Azure Monitor | CloudWatch, X-Ray | Cost follows the volume of logs |
