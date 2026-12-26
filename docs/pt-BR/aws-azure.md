[English](../aws-azure.md) | **Português**

# A mesma necessidade na Azure, na AWS e no Google Cloud

Um ponto de partida para a conversa. Equivalente não quer dizer igual: confira limites e comportamento antes de mover uma carga. Os nomes foram conferidos na documentação oficial dos três provedores em 25 e 26 de dezembro de 2026.

| Necessidade | Azure | AWS | Google Cloud | Cuidado com |
|---|---|---|---|---|
| Armazenamento de objetos | Blob Storage, ADLS Gen2 | S3 | Cloud Storage | ADLS Gen2 e Cloud Storage podem ter pastas de verdade. No S3, a barra faz parte do nome |
| Criar um arquivo só se ele não existir | `If-None-Match: *` | `If-None-Match: *` | precondição "generation 0" | A base de todo formato de tabela. O S3 só tem isso desde 2024 |
| Banco relacional | Azure SQL, Database for PostgreSQL | RDS, Aurora | Cloud SQL, AlloyDB | Failover com réplica: 60 a 120 segundos na Azure e no RDS, cerca de 60 no Cloud SQL |
| Banco chave-valor | Cosmos DB | DynamoDB | Firestore, Bigtable | O Cosmos DB tem cinco níveis de consistência |
| Fila | Service Bus | SQS | Pub/Sub | A fila de dead letters já vem no Service Bus. No SQS e no Pub/Sub, você cria a segunda e faz o vínculo. A contagem é exata no Service Bus e aproximada no Pub/Sub |
| Lock de uma mensagem | 1 minuto, no máximo 5, renovável | 30 segundos, no máximo 12 horas | 10 segundos, no máximo 10 minutos, prorrogável | Se for menor que o trabalho, dois workers fazem a mesma coisa |
| Roteamento de eventos | Event Grid | EventBridge | Eventarc | Filtros e destinos diferem |
| Fluxo de eventos | Event Hubs | Kinesis, MSK | Pub/Sub, Managed Service for Apache Kafka | O Event Hubs aceita clientes Kafka |
| Funções | Functions | Lambda | Cloud Run functions | Os planos diferem em cold start e acesso à rede |
| Contêineres sem Kubernetes | Container Apps | ECS on Fargate | Cloud Run | Zonas: escolha na criação na Azure, escolha de sub-redes na AWS, automático no Google Cloud |
| Kubernetes | AKS | EKS | GKE | Quem atualiza depende do modo. AKS Automatic e GKE Autopilot atualizam cluster e nós. O EKS Auto Mode troca os nós depois que você inicia a atualização do control plane. Nos modos clássicos, o trabalho é seu, salvo se você ligar a atualização automática |
| Integração de dados | Data Factory | Glue | Cloud Data Fusion, Managed Service for Apache Airflow | O Glue roda Spark. O Data Factory principalmente coordena |
| Catálogo de tabelas e permissões | Unity Catalog | Glue Data Catalog, Lake Formation | Knowledge Catalog | O Unity Catalog também existe nas outras duas, com Databricks |
| Registro de modelos e escores | Azure Machine Learning | SageMaker AI | Gemini platform, antes Vertex AI | Os três separam escore em lote de escore online |
| Definição de métricas | Modelo semântico do Power BI | Dataset do Quick Sight | Modelo LookML | É a parte menos portável de uma plataforma |
| Identidade para cargas | Managed identity | IAM role | Service account | Nenhuma exige segredo guardado; uma chave baixada de uma service account é um segredo |
| Segredos | Key Vault | Secrets Manager, KMS | Secret Manager, Cloud KMS | O Key Vault guarda segredos, chaves e certificados |
| Acesso privado | Private Link | PrivateLink | Private Service Connect | Planeje o DNS primeiro: veja a [base comum](00-baseline.md) |
| Política | Azure Policy | Config, SCP | Organization Policy | Azure Policy, SCP e Organization Policy podem bloquear uma ação. O Config avisa depois |
| Observabilidade | Azure Monitor | CloudWatch, X-Ray | Cloud Observability | O custo segue o volume de logs. Escreva código novo com OpenTelemetry: o SDK do X-Ray está em modo de manutenção desde fevereiro de 2026 |

A página interativa e o simulador usam a lista mais curta de [`maps.json`](../../src/archlab/maps.json).

**O que roda aqui:** as regras de fila e de armazenamento rodam pelos protocolos da AWS e da Azure. Google Cloud é só documentação; o [registro 0008](adr/0008-google-cloud-in-the-maps-only.md) explica. Fontes: [referências](references.md).
