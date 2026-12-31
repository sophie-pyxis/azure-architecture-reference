[English](README.md) | **Português**

![Quatro ilhas flutuantes, uma por arquitetura; o porto se apaga e volta](docs/img/pt/hero.svg)

# Arquiteturas de referência na Azure

Quatro arquiteturas na Azure, cada uma em um pequeno laboratório que você pode quebrar de propósito. Cada laboratório traz a decisão que importa, a opção recusada, a diferença medida e os serviços equivalentes na AWS e no Google Cloud.

<!-- portfolio:top -->
[![Página interativa](https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/pagina-interativa.svg)](https://sophie-pyxis.github.io/azure-architecture-reference/pt/)
[![In English](https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/in-english.svg)](https://sophie-pyxis.github.io/azure-architecture-reference/)
[![Testes](https://img.shields.io/github/actions/workflow/status/sophie-pyxis/azure-architecture-reference/ci.yml?branch=main&style=for-the-badge&label=testes&labelColor=0b0a09)](https://github.com/sophie-pyxis/azure-architecture-reference/actions/workflows/ci.yml)
[![Licença MIT](https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/licenca-mit.svg)](LICENSE)

<img src="https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/divider.svg" width="100%" alt="">
<!-- /portfolio:top -->

> **Material de mentoria** de Sophie Pyxis para pessoas de engenharia e arquitetura que transitam entre nuvens. Tenho mais de 12 anos na área de dados, incluindo pesquisa, e já liderei e contratei times de dados.

> **Por que este repositório foi refeito.** Ele substitui uma versão anterior minha. Em 2026, refiz a arquitetura, o código, os testes e a documentação com os padrões que aprendi na prática e que hoje ensino em mentorias. O resultado é um case para estudar, apresentar e discutir.

**[Abra a página interativa](https://sophie-pyxis.github.io/azure-architecture-reference/pt/)**: desligue uma zona, uma fila ou um banco, veja até onde a falha chega e traga as partes de volta na ordem certa. Sem instalar nada.

## O problema em um minuto

Um diagrama diz onde estão as caixas. Não diz o que para quando uma se apaga, nem o que precisa voltar primeiro. Três achados dos laboratórios:

- Rodar a aplicação em três zonas salva **0** requisições enquanto o banco fica em uma só. A réplica do banco salva 2.100 de 3.000.
- **200** cobranças para 200 pedidos, embora 20 workers caiam logo após cobrar. Com uma chave nova por tentativa, são 220.
- Uma publicação errada alcança **metade das partes ou mais** nas quatro arquiteturas, em todas as zonas, com os monitores verdes. Mais zonas não ajudam.

## Como rodar

Você precisa de Python 3.12 ou mais novo. Não precisa de Docker, conta de nuvem nem chave.

```sh
python3 tasks.py up      # o laboratório web em http://127.0.0.1:8130 (Windows: python tasks.py up)
python3 tasks.py demo    # todos os experimentos, cerca de dois segundos, grava docs/results.json
python3 tasks.py test    # todos os testes
```

Com make: `make up`, `make demo`, `make test`, `make lint`, `make docs`, `make clean`. A primeira execução baixa os pacotes travados. Se a porta 8130 estiver ocupada, defina `ARCHLAB_PORT`.

## As quatro arquiteturas

![Quatro perguntas escolhem a arquitetura](docs/img/pt/choose.svg)

| # | Arquitetura | A decisão | Laboratório |
|---|---|---|---|
| 0 | [Base comum](docs/pt-BR/00-baseline.md) | Identidades, caminhos privados, código, um dono por custo | `private_access.py` |
| 1 | [Plataforma de dados](docs/pt-BR/01-data-platform.md) | Uma cópia governada dos dados; um arquivo só vale quando o log o cita | `lab_data.py` |
| 2 | [Machine learning](docs/pt-BR/02-machine-learning.md) | Lote primeiro; endpoint quando a resposta depende do dia de hoje | `lab_ml.py` |
| 3 | [Aplicação web](docs/pt-BR/03-web-application.md) | Contêineres gerenciados, um banco com réplica, uma fila | `lab_web.py`, `zones.py` |
| 4 | [Business intelligence](docs/pt-BR/04-business-intelligence.md) | Uma definição por métrica; uma cópia que mostra a idade | `lab_bi.py` |

Nomes dos serviços nas três nuvens: [docs/pt-BR/aws-azure.md](docs/pt-BR/aws-azure.md).

## Resultados

Mesma carga e mesma falha para os dois desenhos. Todo número vem de `docs/results.json`; um teste compara os dois.

| Laboratório | Pergunta | Recusado | Escolhido |
|---|---|---|---|
| Dados | Linhas após queda e nova execução (certo: 2.000) | 2.500 | 2.000 |
| Dados | Commits mantidos, de 8 simultâneos | 1 | 8 |
| Dados | Linhas guardadas de um cliente apagado | 20 | 0 |
| Modelos | Leituras respondidas em um dia com 6 horas de queda, de 24.000 | 18.000 | 24.000 |
| Web | Cobranças para 200 pedidos quando 20 workers caem | 220 | 200 |
| Web | Pedidos pagos de 100, um deles impossível de pagar | 9 | 99 |
| Web | Pedidos nunca pagos após a queda da fila | 60 | 0 |
| Web | Requisições com falha quando uma zona cai, de 6.000 | 3.000 | 900 |
| Relatórios | Consultas ao warehouse para 4.000 cliques | 3.000 | 24 |
| Relatórios | Respostas de 1.000 que mostram outra região | 750 | 0 |

Até onde uma falha chega, segundo o mapa em `src/archlab/maps.json`:

| Arquitetura | Partes | Em uma zona | Alcançadas pela zona perdida | Erradas após publicação ruim | Partidas perdidas a partir do topo |
|---|---|---|---|---|---|
| plataforma de dados | 8 | 1 | 3 | 4 | 10 |
| machine learning | 9 | 2 | 5 | 6 | 12 |
| aplicação web | 8 | 1 | 4 | 4 | 7 |
| business intelligence | 8 | 1 | 4 | 4 | 14 |

"Partidas perdidas" são tentativas de ligar uma parte antes das suas dependências, quando se começa pelo cliente. Na ordem certa, nenhuma se perde.

A tabela, os oito escritores e o pedido impossível de pagar rodam uma segunda vez pelos protocolos reais de S3 e SQS, emulados pelo [moto](https://docs.getmoto.org/). Com o [Azurite](https://learn.microsoft.com/azure/storage/common/storage-use-azurite) instalado (`npm install -g azurite`), os mesmos testes também rodam em Blob Storage e Queue Storage; sem ele, são pulados com um aviso.

## Decisões

| Registro | Escolha | Recusado |
|---|---|---|
| [0001](docs/pt-BR/adr/0001-labs-instead-of-diagrams.md) | Laboratórios em vez de diagramas | Mais documentos; uma implantação que custa dinheiro |
| [0002](docs/pt-BR/adr/0002-ports-and-local-emulators.md) | Duas portas e emuladores locais | LocalStack, Docker Compose, conta de teste compartilhada |
| [0003](docs/pt-BR/adr/0003-table-log-with-conditional-write.md) | Log de tabela com gravação condicional | Pastas sem log; um serviço de lock |
| [0004](docs/pt-BR/adr/0004-score-in-batch-first.md) | Primeiro, escores em lote | Um endpoint por modelo como padrão |
| [0005](docs/pt-BR/adr/0005-outbox-key-and-delivery-limit.md) | Outbox, chave, limite de entregas | Enviar após o commit; "exatamente uma vez" como promessa |
| [0006](docs/pt-BR/adr/0006-standby-before-more-zones.md) | Réplica do banco antes de mais zonas | Três zonas para a aplicação primeiro |
| [0007](docs/pt-BR/adr/0007-one-definition-and-a-dated-copy.md) | Uma definição e uma cópia datada | DirectQuery em tudo; um modelo por relatório |
| [0008](docs/pt-BR/adr/0008-google-cloud-in-the-maps-only.md) | Google Cloud só nos mapas | Um emulador que aceita o que o serviço recusa |

## Serviços que mudaram

Conferido na documentação oficial em 25 de dezembro de 2026:

| Antes | Agora | Fonte |
|---|---|---|
| Azure Cache for Redis Enterprise e Enterprise Flash | Saem de linha em 31 de março de 2027. Novos caches bloqueados desde 1º de abril de 2026 | [Microsoft Learn](https://learn.microsoft.com/azure/azure-cache-for-redis/cache-whats-new) |
| Azure Cache for Redis Basic, Standard e Premium | Saem de linha em 30 de setembro de 2028. Novos clientes bloqueados desde 1º de abril de 2026. Use Azure Managed Redis | [Microsoft Learn](https://learn.microsoft.com/azure/azure-cache-for-redis/cache-whats-new) |
| Power BI Premium por capacidade (SKUs P) | Não é vendido a novos clientes. Com um Enterprise Agreement ativo, dá para renovar até o fim do contrato. Depois, capacidade Fabric (SKUs F) | [Microsoft Learn](https://learn.microsoft.com/power-bi/support/premium-migration-overview) |
| AWS App Runner | Fechado a novos clientes desde 30 de abril de 2026 | [AWS](https://docs.aws.amazon.com/apprunner/latest/dg/apprunner-availability-change.html) |
| Dataplex Universal Catalog, no Google Cloud | Chama-se Knowledge Catalog desde 10 de abril de 2026 | [Google Cloud](https://docs.cloud.google.com/knowledge-catalog/docs/introduction) |

## Limites

- Nada aqui foi implantado. Os laboratórios provam regras, não o comportamento de um serviço de nuvem.
- Emuladores não mostram permissões, cotas, latência, throttling nem custo.
- O laboratório de zonas é um modelo com tempos típicos da documentação: 30 segundos para deixar de usar uma zona, 90 segundos para promover a réplica. Meça o seu serviço.
- O emulador do Service Bus exige Docker; por isso, as regras rodam na fila em memória, no SQS e no Queue Storage.
- Sem preços: eles mudam por região e por mês. Use a [calculadora de preços da Azure](https://azure.microsoft.com/pricing/calculator/) com o seu volume.

## Leia o código nesta ordem

1. [`ports.py`](src/archlab/ports.py): o que os laboratórios precisam de uma nuvem, em dois contratos curtos.
2. [`lab_web.py`](src/archlab/lab_web.py): um pedido, sua mensagem e sua cobrança.
3. [`lab_data.py`](src/archlab/lab_data.py): uma tabela sobre arquivos simples.
4. [`zones.py`](src/archlab/zones.py) e [`topology.py`](src/archlab/topology.py): a perda de uma zona e a ordem do reparo.
5. [`aws.py`](src/archlab/aws.py), [`azure.py`](src/archlab/azure.py) e [`isolation.py`](src/archlab/isolation.py): protocolos reais, e por que nenhuma conta real fica ao alcance.

Mais: [arquitetura](docs/pt-BR/architecture.md), [guia de mentoria](docs/pt-BR/mentoring.md) (com as mesmas ideias em outros repositórios) para seniores, principal engineers e principal architects, e [fontes](docs/pt-BR/references.md).

<!-- portfolio:bottom -->
<img src="https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/divider.svg" width="100%" alt="">

## Mais deste portfólio

<table><tr>
<td width="33%" valign="top"><a href="https://github.com/sophie-pyxis/case-beverage-sales-lakehouse/blob/main/README.pt-BR.md"><img src="https://raw.githubusercontent.com/sophie-pyxis/case-beverage-sales-lakehouse/main/docs/img/pt/hero.svg" width="100%" alt="Garrafas passam por um portal iluminado e saem por três faixas ao lado de um lago"></a><br><b><a href="https://github.com/sophie-pyxis/case-beverage-sales-lakehouse/blob/main/README.pt-BR.md">Lakehouse de vendas de bebidas</a></b></td>
<td width="33%" valign="top"><a href="https://github.com/sophie-pyxis/adr_hub/blob/main/README.pt-BR.md"><img src="https://raw.githubusercontent.com/sophie-pyxis/adr_hub/main/docs/img/pt/hero.svg" width="100%" alt="À noite, um observatório ilumina a única ficha em vigor, acima de uma parede de gavetas"></a><br><b><a href="https://github.com/sophie-pyxis/adr_hub/blob/main/README.pt-BR.md">ADR Hub</a></b></td>
<td width="33%" valign="top"><a href="https://github.com/sophie-pyxis/case-ml-scoring-api/blob/main/README.pt-BR.md"><img src="https://raw.githubusercontent.com/sophie-pyxis/case-ml-scoring-api/main/docs/img/pt/hero.svg" width="100%" alt="Três cartas iguais voam até um mostrador aceso e sai um único selo"></a><br><b><a href="https://github.com/sophie-pyxis/case-ml-scoring-api/blob/main/README.pt-BR.md">API de escore de crédito</a></b></td>
</tr></table>

[Todos os projetos](https://github.com/sophie-pyxis/sophie-pyxis/blob/main/README.pt-BR.md#projetos-em-destaque) · [Site](https://sophie-pyxis.github.io/?lang=pt) · [LinkedIn](https://www.linkedin.com/in/sophie-pyxis/) · [Artigos](https://dev.to/sophie-pyxis)
<!-- /portfolio:bottom -->

## Licença

[MIT](LICENSE). Escrito por Sophie Pyxis.
