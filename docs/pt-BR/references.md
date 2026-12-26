[English](../references.md) | **Português**

# Fontes

Todas as fontes foram abertas e conferidas em 25 ou 26 de dezembro de 2026. Cada uma está aqui porque sustenta uma escolha. Quando a editora não mostra o texto sem cadastro, a última coluna diz o que foi conferido.

## Pesquisa, normas e livros

| Fonte | Tipo | O que sustenta aqui |
|---|---|---|
| Armbrust, M. et al. (2020). Delta Lake: high-performance ACID table storage over cloud object stores. *Proceedings of the VLDB Endowment*, 13(12). [doi.org/10.14778/3415478.3415560](https://doi.org/10.14778/3415478.3415560) | Artigo científico | O log da tabela e a gravação "só se não existir" do laboratório 1. A seção 3.2.2 lista quais armazenamentos tinham isso em 2020 |
| Armbrust, M., Ghodsi, A., Xin, R. and Zaharia, M. (2021). Lakehouse: a new generation of open platforms that unify data warehousing and advanced analytics. *CIDR 2021*. [Artigo](https://www.cidrdb.org/cidr2021/papers/cidr2021_paper17.pdf) | Artigo científico | Uma só cópia dos dados para engenharia, ciência e relatórios |
| Gunawi, H. S. et al. (2016). Why does the cloud stop computing? Lessons from hundreds of service outages. *SoCC 2016*. [doi.org/10.1145/2987550.2987583](https://doi.org/10.1145/2987550.2987583) | Artigo científico | Redundância exige uma cadeia de recuperação completa; atualizações são a maior causa conhecida de 597 quedas |
| Helland, P. (2012). Idempotence is not a medical condition. *Communications of the ACM*, 55(5). [doi.org/10.1145/2160718.2160734](https://doi.org/10.1145/2160718.2160734) | Artigo científico | Mensagens que chegam duas vezes. Conferido: o registro bibliográfico |
| Sculley, D. et al. (2015). Hidden technical debt in machine learning systems. *NeurIPS 28*. [Artigo](https://proceedings.neurips.cc/paper/2015/hash/86df7dcfd896fcaf2674f757a2463eba-Abstract.html) | Artigo científico | O modelo é a parte pequena; entrega e dados são a grande |
| Breck, E. et al. (2017). The ML test score: a rubric for ML production readiness and technical debt reduction. *IEEE Big Data*. [doi.org/10.1109/BigData.2017.8258038](https://doi.org/10.1109/BigData.2017.8258038) | Artigo científico | A validação antes de publicar e o caminho de volta testado. Conferido: o registro bibliográfico |
| Mitchell, M. et al. (2019). Model cards for model reporting. *FAT\* 2019*. [doi.org/10.1145/3287560.3287596](https://doi.org/10.1145/3287560.3287596) | Artigo científico | O que publicar junto com um modelo. Conferido: o registro bibliográfico |
| Fielding, R. T. (2000). *Architectural styles and the design of network-based software architectures*. University of California, Irvine. [Tese](https://ics.uci.edu/~fielding/pubs/dissertation/top.htm) | Tese de doutorado | Seção 5.1.4: um cache pode reduzir a confiabilidade quando os dados estão velhos. Por isso a cópia do laboratório 4 mostra a idade |
| IETF (2022). RFC 9110, HTTP Semantics. [rfc-editor.org](https://www.rfc-editor.org/rfc/rfc9110.html) | Norma | `If-None-Match: *`, métodos idempotentes, status 409 e 503, `Retry-After` |
| ISO/IEC/IEEE 42010:2022. Software, systems and enterprise: architecture description. [doi.org/10.1109/IEEESTD.2022.9938446](https://doi.org/10.1109/IEEESTD.2022.9938446) | Norma | Uma visão por preocupação de um leitor. Conferido: o registro bibliográfico; o texto é pago |
| Jena, J., Dalal, S. and Tishkin, D. (2026). The Idempotency-Key HTTP header field, version 09. [datatracker.ietf.org](https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/) | Internet-Draft | O nome do cabeçalho no laboratório 3. É um trabalho em andamento, não um padrão, e expira em 25 de maio de 2027 |
| Kimball, R. and Ross, M. (2013). *The data warehouse toolkit*, 3rd ed. Wiley. [Página dos autores](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/books/data-warehouse-dw-toolkit/) | Livro | Tabelas gold e definições compartilhadas. Conferido: a página do livro |
| Nygard, M. T. (2018). *Release it!*, 2nd ed. Pragmatic Bookshelf. [Editora](https://pragprog.com/titles/mnee2/release-it-second-edition/) | Livro | Projetar para falhas em produção. Conferido: a página do livro |
| The Open Group. The TOGAF Standard. [opengroup.org](https://www.opengroup.org/togaf) | Framework | As fases no documento de arquitetura. Conferido: a página pública; o texto exige cadastro |

## Artigos técnicos assinados

| Fonte | Tipo | O que sustenta aqui |
|---|---|---|
| Brown, S. The C4 model for visualising software architecture. [c4model.com](https://c4model.com/) | Artigo assinado | Os níveis das figuras |
| Dehghani, Z. (2019). How to move beyond a monolithic data lake to a distributed data mesh. [martinfowler.com](https://martinfowler.com/articles/data-monolith-to-mesh.html) | Artigo assinado | Responsabilidade pelos dados por domínio |
| Richardson, C. Pattern: transactional outbox. [microservices.io](https://microservices.io/patterns/data/transactional-outbox.html) | Artigo assinado | O outbox do laboratório 3 |
| Amazon Web Services. Static stability using Availability Zones. [builder.aws.com](https://builder.aws.com/content/3K9SiqiJ369TGkkGzqPM95BuYWI/static-stability-using-availability-zones) | Artigo do time de engenharia | A capacidade precisa existir antes de a zona cair |

## Azure e Microsoft

| Fonte | Tipo | O que sustenta aqui |
|---|---|---|
| Azure Well-Architected Framework. [Abrir](https://learn.microsoft.com/azure/well-architected/) | Documentação oficial | A base comum |
| Reliability in Azure Container Apps. [Abrir](https://learn.microsoft.com/azure/reliability/reliability-container-apps) | Documentação oficial | Zonas são escolhidas na criação; cerca de 30 segundos de failover |
| Reliability in Azure Database for PostgreSQL. [Abrir](https://learn.microsoft.com/azure/reliability/reliability-database-postgresql) | Documentação oficial | 60 a 120 segundos de failover, sem perda de dados, não na camada Burstable |
| Service Bus dead-letter queues. [Abrir](https://learn.microsoft.com/azure/service-bus-messaging/service-bus-dead-letter-queues) | Documentação oficial | Já vem pronta, 10 entregas por padrão, sem limpeza automática |
| Service Bus duplicate detection. [Abrir](https://learn.microsoft.com/azure/service-bus-messaging/duplicate-detection) | Documentação oficial | Uma janela de 20 segundos a 7 dias, por identificador da mensagem |
| Storage queues and Service Bus queues compared. [Abrir](https://learn.microsoft.com/azure/service-bus-messaging/service-bus-azure-and-service-bus-queues-compared-contrasted) | Documentação oficial | O Queue Storage não tem dead letters; `azure.py` as constrói |
| Service Bus emulator. [Abrir](https://learn.microsoft.com/azure/service-bus-messaging/overview-emulator) | Documentação oficial | Exige um contêiner, então não é usado aqui |
| Azurite. [Abrir](https://learn.microsoft.com/azure/storage/common/storage-use-azurite) | Documentação oficial | O que o emulador faz e não faz |
| Conditional headers for Blob service operations. [Abrir](https://learn.microsoft.com/rest/api/storageservices/specifying-conditional-headers-for-blob-service-operations) | Documentação oficial | O commit atômico |
| Troubleshoot private endpoint DNS. [Abrir](https://learn.microsoft.com/troubleshoot/azure/private-link/troubleshoot-private-endpoint-dns-resolution) | Documentação oficial | O vínculo ausente e o 403 |
| VACUUM on Azure Databricks. [Abrir](https://learn.microsoft.com/azure/databricks/tables/operations/vacuum) | Documentação oficial | 7 dias de arquivos antigos |
| DirectQuery in Power BI. [Abrir](https://learn.microsoft.com/power-bi/connect-data/desktop-directquery-about) | Documentação oficial | Consultas por visual, limites de atualização |
| Power BI Premium to Fabric. [Abrir](https://learn.microsoft.com/power-bi/support/premium-migration-overview) | Documentação oficial | Fim dos SKUs P e a exceção |
| What's new in Azure Cache for Redis. [Abrir](https://learn.microsoft.com/azure/azure-cache-for-redis/cache-whats-new) | Documentação oficial | As duas datas de saída de linha |
| AKS Automatic. [Abrir](https://learn.microsoft.com/azure/aks/intro-aks-automatic) | Documentação oficial | Quem faz as atualizações |

## AWS, Google Cloud e moto

| Fonte | Tipo | O que sustenta aqui |
|---|---|---|
| Conditional writes in S3. [Abrir](https://docs.aws.amazon.com/AmazonS3/latest/userguide/conditional-writes.html), [anúncio de agosto de 2024](https://aws.amazon.com/about-aws/whats-new/2024/08/amazon-s3-conditional-writes/) | Documentação oficial | O mesmo commit no S3, sem serviço de lock |
| Dead-letter queues in SQS. [Abrir](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-dead-letter-queues.html) | Documentação oficial | Uma segunda fila e uma redrive policy |
| Failover of RDS Multi-AZ. [Abrir](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.MultiAZ.Failover.html) | Documentação oficial | 60 a 120 segundos |
| Interface endpoints and private DNS. [Abrir](https://docs.aws.amazon.com/vpc/latest/privatelink/interface-endpoints.html) | Documentação oficial | A mesma armadilha na AWS |
| Upgrades with EKS Auto Mode. [Abrir](https://docs.aws.amazon.com/eks/latest/userguide/auto-upgrade.html) | Documentação oficial | Quem faz as atualizações |
| Support timeline of the X-Ray SDK. [Abrir](https://docs.aws.amazon.com/xray/latest/devguide/xray-sdk-daemon-timeline.html) | Documentação oficial | Modo de manutenção desde fevereiro de 2026 |
| Request preconditions in Cloud Storage. [Abrir](https://docs.cloud.google.com/storage/docs/request-preconditions) | Documentação oficial | Generation 0 significa "só se não existir" |
| Dead-letter topics in Pub/Sub. [Abrir](https://docs.cloud.google.com/pubsub/docs/dead-letter-topics) | Documentação oficial | A contagem de tentativas é aproximada |
| Pub/Sub emulator. [Abrir](https://docs.cloud.google.com/pubsub/docs/emulator) | Documentação oficial | Exige o Google Cloud CLI e um JDK, ou um contêiner |
| High availability of Cloud SQL. [Abrir](https://docs.cloud.google.com/sql/docs/postgres/high-availability) | Documentação oficial | Cerca de 60 segundos |
| Zonal redundancy of Cloud Run. [Abrir](https://docs.cloud.google.com/run/docs/zonal-redundancy) | Documentação oficial | Automático, sem configuração |
| Autopilot upgrades. [Abrir](https://docs.cloud.google.com/kubernetes-engine/docs/concepts/cluster-upgrades-autopilot) | Documentação oficial | Quem faz as atualizações |
| Moto, server mode. [Abrir](https://docs.getmoto.org/en/latest/docs/server_mode.html) | Documentação oficial | O emulador de S3 e SQS |

## Artigo da autora

Pyxis, S. C4 de implantação: desenhe o alcance de uma falha e a ordem da recuperação. [dev.to](https://dev.to/sophie-pyxis/c4-de-implantacao-desenhe-o-alcance-de-uma-falha-e-a-ordem-da-recuperacao-3k5d). Explica a visão de implantação que o simulador torna interativa.
