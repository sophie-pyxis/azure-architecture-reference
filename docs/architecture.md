**English** | [Português](pt-BR/architecture.md)

# Architecture of this repository

**In one sentence:** the rules of four cloud architectures live in plain Python behind two ports, so the same failure can be injected and measured in memory, over the AWS protocols and over the Azure protocols.

## Views, by reader

ISO/IEC/IEEE 42010 asks that each view answers the concerns of a named reader. These are the readers here:

| Reader | Concern | View |
|---|---|---|
| Everybody | What do I need, and is my account safe? | Context, below |
| Engineer | Where is the rule and how do I test it? | Containers, below |
| Data engineer | When does a file count? | [Sequence of the commit](01-data-platform.md) |
| Backend engineer | Where can money be lost or taken twice? | [Data flow, data model and states](03-web-application.md) |
| Operations | What stops, and what comes back first? | Repair, below, and the [simulator](https://sophie-pyxis.github.io/azure-architecture-reference/#simulator) |
| Architect | Which architecture, and when is it wrong? | [Decision](../README.md#the-four-architectures) and the first lines of each document |

![Context](img/context.svg)

![Containers](img/containers.svg)

![Order of repair](img/repair.svg)

The level of the figures follows the C4 model. Deployment figures often stop at "two regions, both green". The article [C4 de implantação](https://dev.to/sophie-pyxis/c4-de-implantacao-desenhe-o-alcance-de-uma-falha-e-a-ordem-da-recuperacao-3k5d) (in Portuguese) explains the step that is usually missing, the reach of a failure and the order of recovery:

![Two healthy regions with one shared publisher](img/dev/deployment.png)

*Two regions receive their configuration from one publisher ("publicador"). The publisher can send a mistake to both, and both stay green.*

## Quality attributes, with evidence

| Attribute | How it is reached | Evidence |
|---|---|---|
| Correctness under failure | Conditional write, outbox, key, limit of deliveries | `tests/test_lab_data.py`, `tests/test_lab_web.py` |
| Portability | Two ports, three adapters, one contract | `tests/test_adapters.py` |
| Safety for the reader | Only local addresses, real profiles hidden | `tests/test_isolation.py` |
| Repeatability | No clock and no outside randomness in the experiments | `test_the_results_can_be_measured_again` |
| Honesty of the documents | Tables, figures and pages are built from the results | `tests/test_docs.py` |
| Security of the local server | Listens on 127.0.0.1, checks Host, type and size | `tests/test_server.py` |

## How the simulator thinks

[`maps.json`](../src/archlab/maps.json) lists the parts of each architecture. `needs` are hard: without them the part stops. `uses` are soft: without them the part answers late, with old data, or without new copies. `pinned` marks a part that the usual first design runs in one zone. Four states are enough:

`stopped` > `healthy but wrong` > `old or limited` > `works`

Python and the page have their own copy of these rules. A test compares them on all 5,120 combinations.

The state "healthy but wrong" exists because of evidence. A study of 597 outages of 32 popular services names upgrades as the largest known cause (16%), and finds that redundancy alone does not help when detection, failover or the backup itself fails.

## Relation to the TOGAF method

| Phase | What this repository gives |
|---|---|
| A. Vision | The question behind each architecture, and when it is wrong |
| B. Business | The promise to the customer: one charge, a dated number, a real deletion |
| C. Information systems | Data and application rules, as code |
| D. Technology | Service names on three clouds |
| E. Opportunities and solutions | Options refused, with reasons |
| F. Migration planning | Not covered |
| G. Implementation governance | Tests that stop a change which breaks a promise |
| H. Change management | The sign, in each record, that it is time to change the decision |

BIAN is a map for banks, so it has no place here.

## What the emulation does not reproduce

| Lab | Not reproduced |
|---|---|
| Data platform | Parquet, checkpoints, grants of the catalogue, cost of requests |
| Private access | Routes, firewalls, on-premises DNS, DNS caches |
| Machine learning | Training, drift, loading time of a model |
| Web application | Real failover, connection pools, throttling, the emulator of Service Bus |
| Business intelligence | Memory of a semantic model, capacity limits, Direct Lake |
| All | Permissions, quotas, latency, price |

Moto and Azurite are good at protocols and poor at limits. A green test here means that the rule is right. It does not mean that your account is configured well.

## The way to a real cloud

There is no infrastructure code here, on purpose: nobody has applied it, so it would be a claim without evidence. If you take a lab to an account, do it in this order: identities and private names first, then the database with its standby, then the queue with its dead letters, then the application. It is the order of repair, and it is also the order of construction. Then repeat the failure of the lab and compare the numbers.
