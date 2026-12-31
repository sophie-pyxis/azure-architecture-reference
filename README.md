**English** | [Português](README.pt-BR.md)

![Four floating islands, one per architecture; the harbour goes dark and comes back](docs/img/hero.svg)

# Azure reference architectures

Four architectures on Azure, each as a small lab that you can break on purpose. Every lab has the decision that matters, the option refused, the measured difference, and the equivalent services on AWS and Google Cloud.

<!-- portfolio:top -->
[![Interactive page](https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/interactive-page.svg)](https://sophie-pyxis.github.io/azure-architecture-reference/)
[![Em português](https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/em-portugues.svg)](https://sophie-pyxis.github.io/azure-architecture-reference/pt/)
[![Tests](https://img.shields.io/github/actions/workflow/status/sophie-pyxis/azure-architecture-reference/ci.yml?branch=main&style=for-the-badge&label=tests&labelColor=0b0a09)](https://github.com/sophie-pyxis/azure-architecture-reference/actions/workflows/ci.yml)
[![MIT licence](https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/mit-licence.svg)](LICENSE)

<img src="https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/divider.svg" width="100%" alt="">
<!-- /portfolio:top -->

> **Mentoring material** by Sophie Pyxis for engineers and architects who move between clouds. I have 12+ years in data, including research, and have led and hired data teams.

> **Why this repository was rebuilt.** It replaces an earlier version of mine. In 2026 I rebuilt the architecture, code, tests and documentation with the standards I learned in practice and now teach as a mentor. The result is a case to study, present and discuss.

**[Open the interactive page](https://sophie-pyxis.github.io/azure-architecture-reference/)**: switch a zone, a queue or a database off, see how far the failure reaches, and bring the parts back in the right order. No installation.

## The problem in one minute

A diagram says where the boxes are. It does not say what stops when one goes dark, or what must come back first. Three findings from the labs:

- Running the application in three zones saves **0** requests while the database stays in one. The standby database saves 2,100 of 3,000.
- **200** charges for 200 orders, although 20 workers die just after charging. With a new key for each attempt there are 220.
- A wrong release reaches **half of the parts or more** in all four architectures, in every zone, with green monitors. More zones do not help.

## Run it

You need Python 3.12 or newer. You do not need Docker, a cloud account or a key.

```sh
python3 tasks.py up      # the web lab at http://127.0.0.1:8130 (Windows: python tasks.py up)
python3 tasks.py demo    # all experiments, about two seconds, writes docs/results.json
python3 tasks.py test    # all tests
```

With make: `make up`, `make demo`, `make test`, `make lint`, `make docs`, `make clean`. The first run downloads the locked packages. If port 8130 is taken, set `ARCHLAB_PORT`.

## The four architectures

![Four questions choose the architecture](docs/img/choose.svg)

| # | Architecture | The decision | Lab |
|---|---|---|---|
| 0 | [Baseline](docs/00-baseline.md) | Identities, private paths, code, one owner per cost | `private_access.py` |
| 1 | [Data platform](docs/01-data-platform.md) | One governed copy of the data; files count only when the log names them | `lab_data.py` |
| 2 | [Machine learning](docs/02-machine-learning.md) | Batch first; an endpoint when the answer depends on today | `lab_ml.py` |
| 3 | [Web application](docs/03-web-application.md) | Managed containers, one database with a standby, one queue | `lab_web.py`, `zones.py` |
| 4 | [Business intelligence](docs/04-business-intelligence.md) | One definition per metric; a copy that shows its age | `lab_bi.py` |

Service names on three clouds: [docs/aws-azure.md](docs/aws-azure.md).

## Results

Same load and same failure for both designs. Every number comes from `docs/results.json`; a test compares them.

| Lab | Question | Refused | Chosen |
|---|---|---|---|
| Data | Rows after a crash and a retry (right: 2,000) | 2,500 | 2,000 |
| Data | Commits kept, of 8 at the same moment | 1 | 8 |
| Data | Stored rows of a deleted customer | 20 | 0 |
| Models | Reads answered in a day with a 6 hour outage, of 24,000 | 18,000 | 24,000 |
| Web | Charges for 200 orders when 20 workers die | 220 | 200 |
| Web | Orders paid of 100, one of them poison | 9 | 99 |
| Web | Orders never paid after a queue outage | 60 | 0 |
| Web | Failed requests when a zone is lost, of 6,000 | 3,000 | 900 |
| Reports | Warehouse queries for 4,000 clicks | 3,000 | 24 |
| Reports | Answers of 1,000 that show another region | 750 | 0 |

How far a failure reaches, by the map in `src/archlab/maps.json`:

| Architecture | Parts | In one zone | Reached by a lost zone | Wrong after a bad release | Wasted starts from the top |
|---|---|---|---|---|---|
| data platform | 8 | 1 | 3 | 4 | 10 |
| machine learning | 9 | 2 | 5 | 6 | 12 |
| web application | 8 | 1 | 4 | 4 | 7 |
| business intelligence | 8 | 1 | 4 | 4 | 14 |

"Wasted starts" are attempts to start a part whose needs are still missing, when people start from the customer down. In the right order there are none.

The table, the eight writers and the poison order run a second time over the real S3 and SQS protocols, emulated by [moto](https://docs.getmoto.org/). With [Azurite](https://learn.microsoft.com/azure/storage/common/storage-use-azurite) installed (`npm install -g azurite`), the same tests also run over Blob Storage and Queue Storage; without it they are skipped with a message.

## Decisions

| Record | Choice | Refused |
|---|---|---|
| [0001](docs/adr/0001-labs-instead-of-diagrams.md) | Labs instead of diagrams | More documents; a deployment that costs money |
| [0002](docs/adr/0002-ports-and-local-emulators.md) | Two ports and local emulators | LocalStack, Docker Compose, a shared test account |
| [0003](docs/adr/0003-table-log-with-conditional-write.md) | Table log with a conditional write | Folders without a log; a lock service |
| [0004](docs/adr/0004-score-in-batch-first.md) | Score in batch first | An endpoint per model by default |
| [0005](docs/adr/0005-outbox-key-and-delivery-limit.md) | Outbox, key, limit of deliveries | Sending after the commit; "exactly once" as a promise |
| [0006](docs/adr/0006-standby-before-more-zones.md) | Standby database before more zones | Three zones for the application first |
| [0007](docs/adr/0007-one-definition-and-a-dated-copy.md) | One definition and a dated copy | DirectQuery everywhere; a model per report |
| [0008](docs/adr/0008-google-cloud-in-the-maps-only.md) | Google Cloud in the maps only | An emulator that accepts what the service refuses |

## Services that changed

Checked in the official documentation on 25 December 2026:

| Before | Now | Source |
|---|---|---|
| Azure Cache for Redis Enterprise and Enterprise Flash | Retire on 31 March 2027. New caches have been blocked since 1 April 2026 | [Microsoft Learn](https://learn.microsoft.com/azure/azure-cache-for-redis/cache-whats-new) |
| Azure Cache for Redis Basic, Standard and Premium | Retire on 30 September 2028. New customers have been blocked since 1 April 2026. Use Azure Managed Redis | [Microsoft Learn](https://learn.microsoft.com/azure/azure-cache-for-redis/cache-whats-new) |
| Power BI Premium per capacity (P SKUs) | Not sold to new customers. With an active Enterprise Agreement you can renew until it ends. Then use Fabric capacity (F SKUs) | [Microsoft Learn](https://learn.microsoft.com/power-bi/support/premium-migration-overview) |
| AWS App Runner | Closed to new customers since 30 April 2026 | [AWS](https://docs.aws.amazon.com/apprunner/latest/dg/apprunner-availability-change.html) |
| Dataplex Universal Catalog, on Google Cloud | Called Knowledge Catalog since 10 April 2026 | [Google Cloud](https://docs.cloud.google.com/knowledge-catalog/docs/introduction) |

## Limits

- Nothing here was deployed. The labs prove rules, not the behaviour of a cloud service.
- Emulators do not show permissions, quotas, latency, throttling or cost.
- The zone lab is a model with typical times from the documentation: 30 seconds to stop using a zone, 90 seconds to promote a standby. Measure your own service.
- The Service Bus emulator needs Docker, so its rules run on the in-memory queue, on SQS and on Queue Storage.
- No prices: they change by region and month. Use the [Azure pricing calculator](https://azure.microsoft.com/pricing/calculator/) with your own volume.

## Read the code in this order

1. [`ports.py`](src/archlab/ports.py): what the labs need from a cloud, in two short contracts.
2. [`lab_web.py`](src/archlab/lab_web.py): an order, its message and its charge.
3. [`lab_data.py`](src/archlab/lab_data.py): a table on plain files.
4. [`zones.py`](src/archlab/zones.py) and [`topology.py`](src/archlab/topology.py): the loss of a zone and the order of repair.
5. [`aws.py`](src/archlab/aws.py), [`azure.py`](src/archlab/azure.py) and [`isolation.py`](src/archlab/isolation.py): real protocols, and why no real account is in reach.

More: [architecture](docs/architecture.md), [mentoring guide](docs/mentoring.md) (with the same ideas in other repositories) for seniors, principal engineers and principal architects, and [sources](docs/references.md).

<!-- portfolio:bottom -->
<img src="https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/divider.svg" width="100%" alt="">

## More from this portfolio

<table><tr>
<td width="33%" valign="top"><a href="https://github.com/sophie-pyxis/case-beverage-sales-lakehouse"><img src="https://raw.githubusercontent.com/sophie-pyxis/case-beverage-sales-lakehouse/main/docs/img/hero.svg" width="100%" alt="Bottles pass a lit gate and leave on three lanes beside a lake"></a><br><b><a href="https://github.com/sophie-pyxis/case-beverage-sales-lakehouse">Beverage sales lakehouse</a></b></td>
<td width="33%" valign="top"><a href="https://github.com/sophie-pyxis/adr_hub"><img src="https://raw.githubusercontent.com/sophie-pyxis/adr_hub/main/docs/img/hero.svg" width="100%" alt="At night, an observatory lights the one card that is in force, above a wall of card drawers"></a><br><b><a href="https://github.com/sophie-pyxis/adr_hub">ADR Hub</a></b></td>
<td width="33%" valign="top"><a href="https://github.com/sophie-pyxis/case-ml-scoring-api"><img src="https://raw.githubusercontent.com/sophie-pyxis/case-ml-scoring-api/main/docs/img/hero.svg" width="100%" alt="Three identical letters fly into a glowing dial and a single seal comes out"></a><br><b><a href="https://github.com/sophie-pyxis/case-ml-scoring-api">Credit scoring API</a></b></td>
</tr></table>

[All projects](https://github.com/sophie-pyxis#featured-projects) · [Website](https://sophie-pyxis.github.io/) · [LinkedIn](https://www.linkedin.com/in/sophie-pyxis/) · [Articles](https://dev.to/sophie-pyxis)
<!-- /portfolio:bottom -->

## Licence

[MIT](LICENSE). Written by Sophie Pyxis.
