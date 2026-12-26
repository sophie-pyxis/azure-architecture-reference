![Four clouds, each above the building it holds](docs/img/hero.svg)

# Azure reference architectures

Four architectures on Azure, each with the decision that matters, the option refused and the AWS equivalent.

> **Mentoring material** by Sophie Pyxis for engineers and architects who move between clouds. I have 12+ years in data, including research, and have led and hired data teams.

![Start from the question, not from the service](docs/img/choose.svg)

| # | Scenario | The decision | Read |
|---|---|---|---|
| 0 | Baseline | Rules that hold for the four | [docs/00-baseline.md](docs/00-baseline.md) |
| 1 | Data platform | One governed copy of the data, open format | [docs/01-data-platform.md](docs/01-data-platform.md) |
| 2 | Machine learning | Batch first, endpoint only when latency needs it | [docs/02-machine-learning.md](docs/02-machine-learning.md) |
| 3 | Web application | Managed containers before Kubernetes | [docs/03-web-application.md](docs/03-web-application.md) |
| 4 | Business intelligence | One definition per metric, capacity sized by measurement | [docs/04-business-intelligence.md](docs/04-business-intelligence.md) |

Service names on both clouds are in [docs/aws-azure.md](docs/aws-azure.md), and the papers and standards in [docs/references.md](docs/references.md).

## Services that changed

Checked against Microsoft Learn on 25 December 2026:

| Before | Now | Source |
|---|---|---|
| Azure Cache for Redis (Basic, Standard, Premium) | Retires on 30 September 2028. Use Azure Managed Redis | [Microsoft Learn](https://learn.microsoft.com/azure/azure-cache-for-redis/cache-whats-new) |
| Power BI Premium per capacity (P SKUs) | No longer sold. Use Fabric capacity (F SKUs) | [Microsoft Learn](https://learn.microsoft.com/power-bi/support/premium-migration-overview) |

## Limits

- Reference designs. None of them was deployed from this repository.
- No prices: they change by region and month. Use the [Azure pricing calculator](https://azure.microsoft.com/pricing/calculator/) with your own volume.

## Licence

[MIT](LICENSE). Written by Sophie Pyxis.
