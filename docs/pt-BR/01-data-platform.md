[English](../01-data-platform.md) | **Português**

# Plataforma de dados

**Decisão:** um lakehouse em ADLS Gen2 com tabelas Delta e Unity Catalog, em três camadas com três promessas. A bronze pode ser reprocessada. A silver tem uma linha por coisa real. A gold tem uma definição por métrica.

**Quando isto está errado:** os dados cabem em um PostgreSQL e têm um só consumidor. Use o banco.

![Uma queda após dois de quatro arquivos fica invisível](../img/pt/01-data-platform.svg)

## Quebre

O valor de um lakehouse está em um arquivo pequeno: o log da tabela. Um arquivo de dados só vale quando o log o cita, e dois escritores nunca criam a mesma entrada. O laboratório ([`lab_data.py`](../../src/archlab/lab_data.py)) derruba um job, faz oito escritores colidirem e apaga um cliente.

| Falha | Pasta sem log | Tabela com log |
|---|---|---|
| O job cai após 2 de 4 arquivos | leitores veem 1.500 linhas, meio dia de dados | leitores veem 1.000 linhas, o dia anterior |
| O job roda de novo | 2.500 linhas, algumas contadas duas vezes | 2.000 linhas, o número certo |
| 8 commits ao mesmo tempo | resta 1, se o storage não souber dizer "só se não existir" | restam os 8 |

**A armadilha do apagamento.** Um cliente pede para ser apagado. O delete é confirmado, os relatórios mostram 0 linhas, e o storage ainda guarda as 20, nos arquivos da versão antiga. O `VACUUM` os remove, e mantém os últimos 7 dias, salvo se você mudar isso. O prazo prometido ao cliente precisa incluir esse tempo. Com deletion vectors, rode antes `REORG TABLE ... APPLY (PURGE)`.

**O que o laboratório não mostra:** Parquet, estatísticas, o tamanho de um log real com checkpoints, permissões do Unity Catalog e o custo de cada requisição.

## Nas outras nuvens

A mesma regra exige a mesma gravação condicional. Azure Blob Storage e Amazon S3 aceitam `If-None-Match: *`; o S3 oferece isso desde agosto de 2024. O Cloud Storage usa a precondição "generation 0". O artigo do Delta Lake, de 2020, ainda descreve um serviço separado para o S3, que na época não sabia fazer isso.

## Recusado, e por quê

| Opção | Por que não, aqui |
|---|---|
| Streaming para tudo | Só se justifica se alguém precisa agir em segundos. A maioria dos relatórios é lida uma vez por dia |
| Uma cópia dos dados por time | Os números divergem e pedidos de apagamento não podem ser cumpridos |
| Lógica dentro da ferramenta de ingestão | Difícil de testar e de mover |
| Uma pasta de arquivos Parquet sem formato de tabela | Veja a primeira linha da tabela acima |

## Perguntas para mentoria

1. Qual é a promessa de cada camada, em uma frase?
2. Um cliente pede para ser apagado. Percorra as camadas.
3. Quando o Microsoft Fabric é uma escolha melhor que o Databricks aqui?

O que uma boa resposta contém: [guia de mentoria](mentoring.md). Registro da decisão: [0003](adr/0003-table-log-with-conditional-write.md). Fontes: [referências](references.md).
